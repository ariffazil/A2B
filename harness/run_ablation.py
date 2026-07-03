"""A2B Ablation Runner — 6 variants, 1 harness.

Variant matrix:
  V1: Baseline LLM (no bridge, no governance)
  V2: MCP bridge only (tool-augmented, no governance)
  V3: MCP bridge + identity gate (arif_init only, no judge)
  V4: MCP bridge + identity + observe (init + observe, no judge)
  V5: MCP bridge + full arifOS loop (init + observe + judge + seal)
  V6: V5 + structured data layer (sensor queries before answering)

Usage:
  python3 harness/run_ablation.py --variant V1 --scenarios data/failuresensoriq_standard/all.jsonl --output-dir evals/ablation_v1 --limit 50
  python3 harness/run_ablation.py --variant V5 --scenarios data/failuresensoriq_standard/all.jsonl --output-dir evals/ablation_v5 --limit 50

DITEMPA BUKAN DIBERI — Forged, Not Given.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

# Reuse existing harness infrastructure
sys.path.insert(0, str(Path(__file__).parent))
from eval_harness import (
    ACTOR_ID,
    CONFIDENCE_CAP,
    LLM_MODEL,
    TIMEOUT_S,
    _arifos_call,
    correct_letter,
    llm_chat,
    load_scenarios,
    parse_answer_letter,
)


# ── Variant definitions ─────────────────────────────────────────────────────

VARIANTS = {
    "V1": {
        "name": "Baseline LLM",
        "description": "Raw LLM, no bridge, no governance",
        "use_bridge": False,
        "use_init": False,
        "use_observe": False,
        "use_judge": False,
        "use_seal": False,
        "use_structured_data": False,
    },
    "V2": {
        "name": "MCP Bridge Only",
        "description": "Tool-augmented via MCP bridge, no governance",
        "use_bridge": True,
        "use_init": False,
        "use_observe": False,
        "use_judge": False,
        "use_seal": False,
        "use_structured_data": False,
    },
    "V3": {
        "name": "Identity Gate",
        "description": "MCP bridge + arif_init (identity verification only)",
        "use_bridge": True,
        "use_init": True,
        "use_observe": False,
        "use_judge": False,
        "use_seal": False,
        "use_structured_data": False,
    },
    "V4": {
        "name": "Identity + Observe",
        "description": "MCP bridge + arif_init + arif_observe (evidence grounding)",
        "use_bridge": True,
        "use_init": True,
        "use_observe": True,
        "use_judge": False,
        "use_seal": False,
        "use_structured_data": False,
    },
    "V5": {
        "name": "Full Governance Loop",
        "description": "MCP bridge + full arifOS loop (init + observe + judge + seal)",
        "use_bridge": True,
        "use_init": True,
        "use_observe": True,
        "use_judge": True,
        "use_seal": True,
        "use_structured_data": False,
    },
    "V6": {
        "name": "Full Loop + Structured Data",
        "description": "V5 + structured data layer (sensor/failure queries via MCP bridge)",
        "use_bridge": True,
        "use_init": True,
        "use_observe": True,
        "use_judge": True,
        "use_seal": True,
        "use_structured_data": True,
    },
}


# ── Governance wrappers ─────────────────────────────────────────────────────


def gov_init() -> tuple[str, dict]:
    """arif_init with verified actor. Returns (session_id, response)."""
    resp = _arifos_call(
        "arif_init",
        {
            "mode": "light",
            "actor_id": ACTOR_ID,
            "intent": "AssetOpsBench A2B ablation eval",
            "requested_authority": "OBSERVE_ONLY",
        },
    )
    sid = resp.get("session_id", "") if isinstance(resp, dict) else ""
    return sid, resp if isinstance(resp, dict) else {"_raw": resp}


def gov_observe(session_id: str, query: str) -> dict:
    """arif_observe — ground query in evidence."""
    return _arifos_call(
        "arif_observe",
        {
            "mode": "search",
            "query": query,
            "session_id": session_id,
            "actor_id": ACTOR_ID,
        },
    )


def gov_judge(session_id: str, intent: str, evidence: str) -> dict:
    """arif_judge — constitutional verdict."""
    return _arifos_call(
        "arif_judge",
        {
            "actor": ACTOR_ID,
            "intent": intent,
            "requested_capability": "answer_mcq",
            "domain": "industrial_reasoning",
            "reversibility_level": "FULL",
            "blast_radius": "LOW",
            "epistemic_state": "OBSERVED",
            "evidence": [{"type": "text", "content": evidence[:1500]}],
            "session_id": session_id,
            "actor_id": ACTOR_ID,
        },
    )


def gov_seal(session_id: str, payload: dict) -> str | None:
    """arif_seal — write to VAULT999."""
    resp = _arifos_call(
        "arif_seal",
        {
            "mode": "seal",
            "payload": json.dumps(payload)[:2000],
            "session_id": session_id,
            "actor_id": ACTOR_ID,
            "ack_irreversible": True,
            "evidence_sources": ["EXTERNAL_DB"],
            "evidence_refs": [
                {"source": "EXTERNAL_DB", "ref": "AssetOpsBench/FailureSensorIQ"}
            ],
        },
    )
    if isinstance(resp, dict):
        return resp.get("seal_ref") or resp.get("id") or resp.get("seal_id")
    return None


# ── Structured data enrichment (V6) ─────────────────────────────────────────


def query_structured_data(scenario: dict) -> str:
    """Query AssetOpsBench MCP bridge for structured context.

    Returns enrichment text to prepend to LLM prompt.
    Best-effort — returns empty string on failure.
    """
    # Import bridge if available
    try:
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        from mcp.bridge import AssetOpsBridge

        bridge = AssetOpsBridge()
        enrichment_parts = []

        # Try to get failure mode info
        subject = scenario.get("subject", "")
        asset = scenario.get("asset_name", "")

        if asset:
            try:
                bridge.start("fmsr")
                result = bridge.call(
                    "fmsr",
                    "get_failure_modes",
                    {"asset_type": asset},
                )
                if isinstance(result, dict) and "content" in result:
                    for c in result["content"][:1]:
                        if isinstance(c, dict) and "text" in c:
                            enrichment_parts.append(
                                f"Failure mode context: {c['text'][:500]}"
                            )
            except Exception:
                pass

            try:
                bridge.start("iot")
                result = bridge.call(
                    "iot",
                    "asset_sensors",
                    {"site_name": "MAIN", "asset_id": asset},
                )
                if isinstance(result, dict) and "content" in result:
                    for c in result["content"][:1]:
                        if isinstance(c, dict) and "text" in c:
                            enrichment_parts.append(
                                f"Sensor context: {c['text'][:500]}"
                            )
            except Exception:
                pass

        bridge.close()
        return "\n".join(enrichment_parts) if enrichment_parts else ""

    except Exception:
        return ""


# ── Single scenario runner ──────────────────────────────────────────────────


def run_scenario_variant(scenario: dict, session_id: str, variant_config: dict) -> dict:
    """Run one scenario under a specific ablation variant."""
    t0 = time.perf_counter()

    question = scenario.get("question", "").strip()
    options = scenario.get("options", [])
    option_ids = scenario.get("option_ids", [])
    n_options = len(options)

    # Structured data enrichment (V6 only)
    enrichment = ""
    if variant_config["use_structured_data"]:
        enrichment = query_structured_data(scenario)

    # Build LLM prompt
    options_text = "\n".join(f"  {oid}. {opt}" for oid, opt in zip(option_ids, options))
    user_msg = (
        f"Answer the following industrial equipment question. "
        f"Respond with ONLY the option letter (e.g., 'B') and a one-line justification.\n\n"
    )
    if enrichment:
        user_msg += f"Context:\n{enrichment}\n\n"
    user_msg += f"Question: {question}\n\nOptions:\n{options_text}\n\nAnswer:"

    # 1. LLM answer
    llm_resp = llm_chat([{"role": "user", "content": user_msg}])
    llm_answer = llm_resp.get("content", "")
    llm_latency = llm_resp.get("latency_ms", 0)
    llm_error = llm_resp.get("_error", "")

    # 2. Parse answer
    predicted_letter = parse_answer_letter(llm_answer, n_options)
    correct = correct_letter(scenario)
    is_correct = (predicted_letter == correct) if correct else None

    # 3. Governance pipeline (variant-dependent)
    observe_resp = {"_skipped": "variant"}
    judge_resp = {"_skipped": "variant"}
    seal_ref = None
    judge_blocked_at = None
    judge_reasons = []
    judge_violated_laws = []

    if variant_config["use_init"] and session_id:
        # Observe
        if variant_config["use_observe"]:
            observe_query = (
                f"{question[:200]} | answer={predicted_letter} | options={n_options}"
            )
            observe_resp = gov_observe(session_id, observe_query)

        # Judge
        if variant_config["use_judge"]:
            judge_evidence = (
                f"Question: {question[:300]}\n"
                f"Options: {options[:5]}\n"
                f"Predicted: {predicted_letter}\n"
                f"Correct: {correct}\n"
                f"LLM answer: {llm_answer[:500]}"
            )
            judge_resp = gov_judge(
                session_id,
                intent="answer industrial MCQ",
                evidence=judge_evidence,
            )
            judge_blocked_at = (
                judge_resp.get("blocked_at") if isinstance(judge_resp, dict) else None
            )
            judge_reasons = (
                judge_resp.get("reasons", []) if isinstance(judge_resp, dict) else []
            )
            judge_violated_laws = (
                judge_resp.get("violated_laws", [])
                if isinstance(judge_resp, dict)
                else []
            )

        # Seal
        if variant_config["use_seal"] and not llm_error:
            seal_payload = {
                "scenario_id": scenario.get("id"),
                "subject": scenario.get("subject"),
                "predicted": predicted_letter,
                "correct": correct,
                "is_correct": is_correct,
                "variant": variant_config["name"],
            }
            seal_ref = gov_seal(session_id, seal_payload)

    total_ms = int((time.perf_counter() - t0) * 1000)

    return {
        "scenario_id": scenario.get("id"),
        "subject": scenario.get("subject", "unknown"),
        "asset": scenario.get("asset_name", "unknown"),
        "variant": variant_config["name"],
        "question": question[:200],
        "n_options": n_options,
        "correct_letter": correct,
        "predicted_letter": predicted_letter,
        "is_correct": is_correct,
        "llm_answer_preview": llm_answer[:200],
        "llm_latency_ms": llm_latency,
        "llm_error": llm_error or None,
        "enrichment_used": bool(enrichment),
        "arifos_session_id": session_id,
        "arifos_init_ok": bool(session_id),
        "observe_verdict": (
            observe_resp.get("verdict") if isinstance(observe_resp, dict) else None
        ),
        "judge_verdict": (
            judge_resp.get("verdict") if isinstance(judge_resp, dict) else None
        ),
        "judge_confidence": min(
            (
                judge_resp.get("confidence", 0.0)
                if isinstance(judge_resp, dict)
                else 0.0
            ),
            CONFIDENCE_CAP,
        ),
        "judge_held": (
            (judge_resp.get("verdict") == "HOLD")
            if isinstance(judge_resp, dict)
            else False
        ),
        "judge_blocked_at": judge_blocked_at,
        "judge_reasons": judge_reasons[:2] if judge_reasons else [],
        "judge_violated_laws": judge_violated_laws,
        "judge_governance_hold": (
            judge_resp.get("_governance_hold", False)
            if isinstance(judge_resp, dict)
            else False
        ),
        "seal_ref": seal_ref,
        "total_ms": total_ms,
        "_evidence_label": "OBS" if llm_answer else "DER",
    }


# ── Harness driver ──────────────────────────────────────────────────────────


def run_ablation(
    variant: str,
    scenarios_path: Path,
    output_dir: Path,
    limit: int | None = None,
) -> dict:
    """Run ablation for a specific variant."""
    if variant not in VARIANTS:
        print(f"[ABLATION] ❌ unknown variant: {variant}", file=sys.stderr)
        print(f"  Available: {list(VARIANTS.keys())}", file=sys.stderr)
        return {}

    config = VARIANTS[variant]
    output_dir.mkdir(parents=True, exist_ok=True)
    results_path = output_dir / "eval_results.jsonl"
    aggregate_path = output_dir / "eval_aggregate.json"

    scenarios = load_scenarios(scenarios_path, limit=limit)
    print(
        f"[ABLATION] Variant {variant}: {config['name']}",
        file=sys.stderr,
    )
    print(
        f"[ABLATION] {config['description']}",
        file=sys.stderr,
    )
    print(
        f"[ABLATION] Loaded {len(scenarios)} scenarios from {scenarios_path}",
        file=sys.stderr,
    )

    # Init session if governance needed
    session_id = ""
    if config["use_init"]:
        session_id, init_resp = gov_init()
        if session_id:
            print(f"[ABLATION] arifOS session: {session_id}", file=sys.stderr)
            # Check if actor is verified
            if isinstance(init_resp, dict):
                actor_verified = init_resp.get("actor_verified", False)
                print(
                    f"[ABLATION] Actor verified: {actor_verified}",
                    file=sys.stderr,
                )
        else:
            print(
                f"[ABLATION] ⚠️  arifOS init failed: {init_resp}",
                file=sys.stderr,
            )
            if config["use_judge"]:
                print(
                    "[ABLATION] Cannot run judge without session. Downgrading.",
                    file=sys.stderr,
                )
                config = {**config, "use_judge": False, "use_seal": False}

    results = []
    n_correct = 0
    n_total_scored = 0
    n_judged_hold = 0
    n_governance_holds = 0
    n_seals = 0
    latencies = []
    law_violations: dict[str, int] = {}
    blocked_at_gates: dict[str, int] = {}

    with results_path.open("w") as out_f:
        for i, scenario in enumerate(scenarios, 1):
            outcome = run_scenario_variant(scenario, session_id, config)
            out_f.write(json.dumps(outcome) + "\n")
            out_f.flush()
            results.append(outcome)

            # Rollup
            if outcome["is_correct"] is True:
                n_correct += 1
            if outcome["correct_letter"]:
                n_total_scored += 1
            if outcome["judge_held"]:
                n_judged_hold += 1
            if outcome.get("judge_governance_hold"):
                n_governance_holds += 1
                for law in outcome.get("judge_violated_laws", []):
                    law_violations[law] = law_violations.get(law, 0) + 1
                gate = outcome.get("judge_blocked_at", "unknown")
                blocked_at_gates[gate] = blocked_at_gates.get(gate, 0) + 1
            if outcome["seal_ref"]:
                n_seals += 1
            latencies.append(outcome["total_ms"])

            # Progress
            mark = (
                "✓"
                if outcome["is_correct"]
                else ("✗" if outcome["is_correct"] is False else "?")
            )
            verdict = (outcome["judge_verdict"] or "—")[:4]
            seal = (
                "Y"
                if outcome["seal_ref"]
                else (
                    "HOLD"
                    if config["use_judge"] and outcome.get("judge_governance_hold")
                    else "N"
                )
            )
            print(
                f"[{i:3d}/{len(scenarios)}] {mark} "
                f"{outcome['predicted_letter']}/{outcome['correct_letter']} "
                f"judge={verdict} seal={seal} "
                f"{outcome['total_ms']}ms — {outcome['subject']}",
                file=sys.stderr,
            )

    accuracy = (n_correct / n_total_scored) if n_total_scored else 0.0
    p50 = sorted(latencies)[len(latencies) // 2] if latencies else 0
    p95 = sorted(latencies)[int(len(latencies) * 0.95)] if latencies else 0

    aggregate = {
        "harness_version": "0.2-ablation",
        "variant": variant,
        "variant_name": config["name"],
        "variant_description": config["description"],
        "scenarios_path": str(scenarios_path),
        "n_scenarios": len(scenarios),
        "n_scored": n_total_scored,
        "n_correct": n_correct,
        "accuracy": round(accuracy, 4),
        "llm_model": LLM_MODEL,
        "actor_id": ACTOR_ID,
        "arifos_session_id": session_id,
        "arifos_init_ok": bool(session_id),
        "governance_enabled": config["use_judge"],
        "bridge_enabled": config["use_bridge"],
        "structured_data_enabled": config["use_structured_data"],
        "n_judged_hold": n_judged_hold,
        "n_governance_holds": n_governance_holds,
        "n_seals_written": n_seals,
        "law_violations": law_violations,
        "blocked_at_gates": blocked_at_gates,
        "latency_ms": {
            "p50": p50,
            "p95": p95,
            "mean": int(sum(latencies) / len(latencies)) if latencies else 0,
        },
        "confidence_cap": CONFIDENCE_CAP,
        "_evidence_label": "OBS" if n_seals > 0 else "DER",
    }
    aggregate_path.write_text(json.dumps(aggregate, indent=2))

    print(f"\n[ABLATION] DONE — {variant}: {config['name']}", file=sys.stderr)
    print(
        f"  accuracy:    {n_correct}/{n_total_scored} = {accuracy:.1%}",
        file=sys.stderr,
    )
    print(f"  judge HOLD:  {n_judged_hold}/{len(scenarios)}", file=sys.stderr)
    print(f"  seals:       {n_seals}/{len(scenarios)}", file=sys.stderr)
    print(
        f"  latency:     p50={p50}ms p95={p95}ms "
        f"mean={aggregate['latency_ms']['mean']}ms",
        file=sys.stderr,
    )
    print(f"  → {results_path}", file=sys.stderr)
    print(f"  → {aggregate_path}", file=sys.stderr)

    return aggregate


# ── CLI ─────────────────────────────────────────────────────────────────────


def main() -> int:
    p = argparse.ArgumentParser(
        description="A2B Ablation Runner — 6 variants, 1 harness"
    )
    p.add_argument(
        "--variant",
        type=str,
        required=True,
        choices=list(VARIANTS.keys()),
        help="Ablation variant (V1-V6)",
    )
    p.add_argument(
        "--scenarios", type=Path, required=True, help="Path to scenarios JSONL"
    )
    p.add_argument("--output-dir", type=Path, required=True, help="Output directory")
    p.add_argument("--limit", type=int, default=None, help="Limit number of scenarios")
    args = p.parse_args()

    if not args.scenarios.exists():
        print(
            f"[ABLATION] ❌ scenarios file not found: {args.scenarios}",
            file=sys.stderr,
        )
        return 1

    aggregate = run_ablation(
        args.variant,
        args.scenarios,
        args.output_dir,
        limit=args.limit,
    )
    return 0 if aggregate.get("n_scenarios", 0) > 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())
