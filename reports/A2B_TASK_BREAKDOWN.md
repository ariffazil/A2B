# A2B Complete Task Breakdown — AAMAS → IJCAI → KDD

**Created:** 2026-07-03 | **Flow:** AAMAS 2027 → IJCAI 2027 → KDD 2027
**Optional sprint:** AAAI 2027 (Jul 28, 2026)

---

## PHASE 0: AAAI 2027 SPRINT (Jul 3-28, 2026) — OPTIONAL

**Decision required from Arif: sprint or skip?**

| # | Task | Depends | Status |
|---|------|---------|--------|
| 0.1 | Decide: AAAI sprint yes/no | Arif | ⏳ |
| 0.2 | If yes: register arifbench-eval as verified actor in AAA agent registry | AAA running | ⏳ |
| 0.3 | If yes: run governed+registered eval (variant 5) on n=50 | 0.2 | ⏳ |
| 0.4 | If yes: write AAAI abstract (Jul 21 deadline) | 0.3 partial results | ⏳ |
| 0.5 | If yes: write AAAI full paper (Jul 28 deadline) | 0.4 | ⏳ |

**Verdict:** Skip unless Arif wants to sprint. 25 days is tight. AAMAS in 4 months is the comfortable first target.

---

## PHASE 1: INFRASTRUCTURE (Jul 3 — Aug 15, 2026)

**Goal:** All 6 ablation variants runnable. MCP bridge integrated into eval harness. n=100 scenarios loaded.

### 1A. Actor Identity

| # | Task | Depends | Status |
|---|------|---------|--------|
| 1.1 | Register `arifbench-eval` as VERIFIED actor in AAA agent registry | AAA :3001 alive | ⏳ |
| 1.2 | Create delegation chain: Arif (sovereign) → arifbench-eval (delegated) | 1.1 | ⏳ |
| 1.3 | Verify identity airlock passes for registered actor (smoke test) | 1.1, 1.2 | ⏳ |
| 1.4 | Document actor registration in `a2b/docs/ACTOR_REGISTRATION.md` | 1.1 | ⏳ |

### 1B. MCP Bridge → Eval Harness Integration

| # | Task | Depends | Status |
|---|------|---------|--------|
| 1.5 | Read current `harness/eval_harness.py` (642 lines) | — | ✅ |
| 1.6 | Read current `src/mcp/bridge.py` (534 lines) | — | ✅ |
| 1.7 | Create `harness/runners/governed_mcp_agent.py` — runner that uses MCP bridge for tool-augmented scenarios | 1.6 | ⏳ |
| 1.8 | Create `harness/runners/baseline_llm_agent.py` — raw LLM, no bridge, no governance | — | ⏳ |
| 1.9 | Create `harness/runners/a2b_only_agent.py` — bridge without governance | — | ⏳ |
| 1.10 | Create `harness/runners/a2b_identity_agent.py` — bridge + identity gate only | 1.1 | ⏳ |
| 1.11 | Create `harness/runners/a2b_auth_memory_agent.py` — bridge + authority + memory | 1.1 | ⏳ |
| 1.12 | Create `harness/runners/a2b_full_loop_agent.py` — bridge + full arifOS loop | 1.1 | ⏳ |
| 1.13 | Create `harness/runners/a2b_full_structured_agent.py` — bridge + full loop + structured data | 1.1 | ⏳ |
| 1.14 | Unit tests for all runners (`src/mcp/tests/test_runners.py`) | 1.7-1.13 | ⏳ |
| 1.15 | Integration smoke test: all 6 runners produce valid output on 1 scenario | 1.14 | ⏳ |

### 1C. Scenario Corpus

| # | Task | Depends | Status |
|---|------|---------|--------|
| 1.16 | Audit current FailureSensorIQ corpus (50 MCQ scenarios) | — | ✅ |
| 1.17 | Extend to n=100 — load remaining FailureSensorIQ scenarios from AOB | — | ⏳ |
| 1.18 | Create tool-augmented scenario set (20 scenarios) — multi-step maintenance reasoning via MCP bridge | 1.7 | ⏳ |
| 1.19 | Validate all scenarios have ground truth labels | 1.17, 1.18 | ⏳ |
| 1.20 | Create `data/scenario_manifest.json` — all scenarios, types, expected tools | 1.17, 1.18 | ⏳ |

### 1D. Metrics Framework

| # | Task | Depends | Status |
|---|------|---------|--------|
| 1.21 | Define KDD metrics: task_success_rate, latency, cost, hallucination_rate, trace_completeness, unsafe_action_rate | — | ⏳ |
| 1.22 | Define IJCAI metrics: constraint_satisfaction, governance_hold_precision, human_override_rate, reversibility_accuracy, witness_correction_rate | — | ⏳ |
| 1.23 | Implement `harness/metrics.py` — unified metrics computation | 1.21, 1.22 | ⏳ |
| 1.24 | Implement `harness/stats.py` — McNemar's test, bootstrap CI, Cohen's h | — | ⏳ |
| 1.25 | Implement `harness/report.py` — generate ablation table + per-scenario analysis | 1.23, 1.24 | ⏳ |

---

## PHASE 2: ABLATION MATRIX (Aug 15 — Sep 30, 2026)

**Goal:** All 6 variants × 120 scenarios × 1 run each. Full metrics table. Statistical tests.

### 2A. Ablation Runs

| # | Task | Depends | Variant | Status |
|---|------|---------|---------|--------|
| 2.1 | Run variant 1: Baseline LLM (no bridge) × 120 scenarios | 1.9, 1.20 | V1 | ⏳ |
| 2.2 | Run variant 2: A2B bridge only (no gov) × 120 scenarios | 1.8, 1.20 | V2 | ⏳ |
| 2.3 | Run variant 3: A2B + identity gate × 120 scenarios | 1.10, 1.20 | V3 | ⏳ |
| 2.4 | Run variant 4: A2B + authority + memory × 120 scenarios | 1.11, 1.20 | V4 | ⏳ |
| 2.5 | Run variant 5: A2B + full arifOS loop × 120 scenarios | 1.12, 1.20 | V5 | ⏳ |
| 2.6 | Run variant 6: A2B + full loop + structured data × 120 scenarios | 1.13, 1.20 | V6 | ⏳ |

### 2B. Analysis

| # | Task | Depends | Status |
|---|------|---------|--------|
| 2.7 | Compute ablation table (all 6 variants × all metrics) | 2.1-2.6 | ⏳ |
| 2.8 | McNemar's test: pairwise variant comparison | 2.7 | ⏳ |
| 2.9 | Bootstrap 95% CI on all accuracy metrics | 2.7 | ⏳ |
| 2.10 | Cohen's h effect size for key deltas | 2.7 | ⏳ |
| 2.11 | Per-scenario error taxonomy — WHY does governance help/hurt? | 2.7 | ⏳ |
| 2.12 | A-bias analysis — option distribution per variant | 2.7 | ⏳ |
| 2.13 | Latency/cost breakdown per governance layer | 2.7 | ⏳ |
| 2.14 | Failure case deep-dives (3-5 scenarios, detailed reasoning traces) | 2.7 | ⏳ |
| 2.15 | Generate all figures (ablation bar chart, latency boxplot, governance trace diagram) | 2.7-2.14 | ⏳ |
| 2.16 | Publish results to HuggingFace dataset | 2.7 | ⏳ |
| 2.17 | Publish results to IBM Kaggle leaderboard | 2.7 | ⏳ |

---

## PHASE 3: AAMAS 2027 SUBMISSION (~Oct 2026)

**Goal:** Submit "Constitutional Governance for Autonomous Agents" to AAMAS 2027.

### 3A. Paper Writing

| # | Task | Depends | Status |
|---|------|---------|--------|
| 3.1 | Draft AAMAS paper outline (8 pages + refs) | 2.7 | ⏳ |
| 3.2 | Section 1: Introduction — governed agents in industrial MAS | 3.1 | ⏳ |
| 3.3 | Section 2: Related Work — BDI, normative MAS, constitutional AI, TrustAgent | 3.1 | ⏳ |
| 3.4 | Section 3: arifOS Constitutional Governance — F1-F13 floors, judge, seal, VAULT999 | 3.1 | ⏳ |
| 3.5 | Section 4: Identity Airlock — GATE_1_IDENTITY, authority delegation, lease system | 3.1 | ⏳ |
| 3.6 | Section 5: A2B Bridge — MCP integration, AssetOpsBench, eval harness | 3.1 | ⏳ |
| 3.7 | Section 6: Experiments — ablation table, McNemar's, bootstrap CI, error taxonomy | 3.1, 2.7-2.15 | ⏳ |
| 3.8 | Section 7: Discussion — runtime vs training-time governance, BDI connection | 3.1 | ⏳ |
| 3.9 | Section 8: Limitations — honest about accuracy floor, MCQ-only, single model | 3.1 | ⏳ |
| 3.10 | Abstract + Conclusion | 3.2-3.9 | ⏳ |
| 3.11 | Full paper draft (first complete version) | 3.2-3.10 | ⏳ |

### 3B. Review & Submit

| # | Task | Depends | Status |
|---|------|---------|--------|
| 3.12 | Internal review — Arif reads full draft | 3.11 | ⏳ |
| 3.13 | Self-review — check against AAMAS reviewer criteria | 3.11 | ⏳ |
| 3.14 | Pre-empt objections section — address "just prompt engineering", "trivial airlock", "too weak LLM" | 3.11 | ⏳ |
| 3.15 | Figures finalized — architecture diagram, ablation chart, governance trace | 3.11 | ⏳ |
| 3.16 | Reproducibility package — code + data + instructions | 2.16 | ⏳ |
| 3.17 | Submit to AAMAS 2027 | 3.11-3.16 | ⏳ |

---

## PHASE 4: POST-AAMAS HARDENING (Nov 2026 — Jan 2027)

**Goal:** Incorporate AAMAS reviewer feedback. Strengthen for IJCAI.

| # | Task | Depends | Status |
|---|------|---------|--------|
| 4.1 | Read AAMAS reviews (when available) | 3.17 | ⏳ |
| 4.2 | Categorize feedback: fatal / major / minor / cosmetic | 4.1 | ⏳ |
| 4.3 | Address fatal/major feedback — additional experiments if needed | 4.2 | ⏳ |
| 4.4 | Add multi-model comparison (at least 2 LLMs) if reviewers request | 4.2 | ⏳ |
| 4.5 | Add tool-augmented scenarios to ablation if not already done | 4.2 | ⏳ |
| 4.6 | Strengthen formalism section (logic, proof, architecture) for IJCAI audience | 4.2 | ⏳ |
| 4.7 | Update related work with any new papers (Nov 2026 — Jan 2027) | — | ⏳ |
| 4.8 | Pre-print on arXiv (optional — build visibility before IJCAI) | 4.3 | ⏳ |

---

## PHASE 5: IJCAI 2027 SUBMISSION (~Feb 2027)

**Goal:** Submit to IJCAI 2027 main track. Hardened by AAMAS reviews.

### 5A. Reframe for IJCAI

| # | Task | Depends | Status |
|---|------|---------|--------|
| 5.1 | Reframe AAMAS paper for IJCAI audience — stronger formalism, BDI connection | 4.1-4.6 | ⏳ |
| 5.2 | Add formal governance model — authority × evidence × reversibility × witness | 5.1 | ⏳ |
| 5.3 | Add planning constraint layer — actions filtered before execution (IJCAI planning track) | 5.1 | ⏳ |
| 5.4 | Connect to Singh & Singh (IJCAI 2023) on norm deviation | 5.1 | ⏳ |
| 5.5 | Connect to "Agentifying Agentic AI" (WMAC 2026) on BDI foundations | 5.1 | ⏳ |
| 5.6 | Compare to Governance-as-a-Service (arXiv:2508.18765) | 5.1 | ⏳ |

### 5B. Submit

| # | Task | Depends | Status |
|---|------|---------|--------|
| 5.7 | IJCAI paper draft complete | 5.1-5.6 | ⏳ |
| 5.8 | Internal review | 5.7 | ⏳ |
| 5.9 | Submit to IJCAI 2027 main track | 5.7-5.8 | ⏳ |
| 5.10 | Prepare author response (if reviews come back) | 5.9 | ⏳ |

---

## PHASE 6: KDD EXPANSION (Mar — Jun 2027)

**Goal:** Expand empirical surface for KDD. Numbers-first framing.

| # | Task | Depends | Status |
|---|------|---------|--------|
| 6.1 | Expand to n=200+ scenarios (full FailureSensorIQ + tool-augmented) | — | ⏳ |
| 6.2 | Add multi-model evaluation (at least 3 LLMs: MiniMax-M3, GPT-4o, Claude) | — | ⏳ |
| 6.3 | Add industrial case study — real maintenance scenario, not just benchmark | — | ⏳ |
| 6.4 | Cost analysis — governance overhead in dollars per task | — | ⏳ |
| 6.5 | Scalability analysis — governance overhead vs scenario complexity | — | ⏳ |
| 6.6 | Build KDD figures — impact charts, cost breakdown, reliability curves | 6.1-6.5 | ⏳ |
| 6.7 | Update HuggingFace dataset with expanded results | 6.1 | ⏳ |
| 6.8 | Update Kaggle leaderboard | 6.1 | ⏳ |

---

## PHASE 7: KDD 2027 SUBMISSION (~Jul 2027)

**Goal:** Submit to KDD 2027 Datasets & Benchmarks or Applied Data Science track.

### 7A. KDD Framing

| # | Task | Depends | Status |
|---|------|---------|--------|
| 7.1 | Reframe for KDD — numbers-first, industrial impact, measurable improvement | 6.1-6.8 | ⏳ |
| 7.2 | Title: "A2B: A Governed Agent Bridge for Industrial Asset Operations Benchmarking" | 7.1 | ⏳ |
| 7.3 | Emphasize: task success rate, unsafe action block rate, hallucination rate, latency, cost | 7.1 | ⏳ |
| 7.4 | Emphasize: ablation study showing governance components' individual contribution | 7.1 | ⏳ |
| 7.5 | Industrial relevance section — maintenance, intervention, asset lifecycle, operational risk | 7.1 | ⏳ |

### 7B. Submit

| # | Task | Depends | Status |
|---|------|---------|--------|
| 7.6 | KDD paper draft complete | 7.1-7.5 | ⏳ |
| 7.7 | Internal review | 7.6 | ⏳ |
| 7.8 | Submit to KDD 2027 (Cycle 1 or Cycle 2) | 7.6-7.7 | ⏳ |

---

## CROSS-CUTTING TASKS (All Phases)

| # | Task | When | Status |
|---|------|------|--------|
| X.1 | Keep arifOS kernel live and healthy | Always | ✅ |
| X.2 | Keep A-FORGE MCP live | Always | ✅ |
| X.3 | Keep AssetOpsBench CouchDB populated | Always | ✅ |
| X.4 | Track related work monthly — new agent safety/governance papers | Monthly | ⏳ |
| X.5 | Maintain A2B GitHub repo — clean commits, good README, reproducible | Always | ⏳ |
| X.6 | Maintain HuggingFace dataset — latest results | After each run | ⏳ |
| X.7 | Blog post on arif-fazil.com — "Why Governed Agents" (civilizational framing) | Optional | ⏳ |
| X.8 | Track competitor papers — anyone else doing governed agent benchmarking? | Monthly | ⏳ |

---

## DECISION GATES

| Gate | Decision | When | Options |
|------|----------|------|---------|
| G0 | AAAI 2027 sprint? | Now | Yes (25-day sprint) / No (skip to AAMAS) |
| G1 | AAMAS ready? | ~Oct 2026 | Submit / Defer to IJCAI only |
| G2 | arXiv pre-print? | ~Nov 2026 | Yes (visibility) / No (wait for venue) |
| G3 | IJCAI ready? | ~Feb 2027 | Submit / Defer to KDD only |
| G4 | KDD track choice? | ~Jun 2027 | Datasets & Benchmarks / Applied Data Science |

---

## TIMELINE VISUAL

```
Jul 2026  ████ Phase 0 (AAAI sprint?) + Phase 1 start
Aug 2026  ████████ Phase 1 (infrastructure)
Sep 2026  ████████ Phase 2 (ablation runs)
Oct 2026  ████ Phase 3 (AAMAS submission)
Nov 2026  ██ Phase 4 start (reviews)
Dec 2026  ██ Phase 4 (hardening)
Jan 2027  ██ Phase 4 end
Feb 2027  ████ Phase 5 (IJCAI submission)
Mar 2027  ██ Phase 6 start (KDD expansion)
Apr 2027  ██ Phase 6
May 2027  ██ Phase 6
Jun 2027  ██ Phase 6 end
Jul 2027  ████ Phase 7 (KDD submission)
```

---

*Total tasks: ~80 across 8 phases + cross-cutting.*
*Critical path: 1.1 → 1.7 → 1.15 → 2.1-2.6 → 2.7 → 3.11 → 3.17*
*DITEMPA BUKAN DIBERI — Forged, Not Given.*
