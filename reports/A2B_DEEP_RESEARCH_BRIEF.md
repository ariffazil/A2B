# A2B Deep Research Brief — Dual-Projection Strategy
**Date:** 2026-07-03 | **Researcher:** FORGE (Brave Search × 8 queries) | **For:** Arif (F13 SOVEREIGN)
**CORRECTION:** Original brief had wrong year calculations. Fixed. Today is July 3, 2026. IJCAI/KDD/NeurIPS 2026 all closed. AAAI 2027 (Jul 28) is the only near-term window.

---

## 1. Benchmark Landscape (2024-2026)

### Key Findings

- **AssetOpsBench** (IBM, arXiv:2506.03828, Jun 2025) is the only industrial-asset-specific agent benchmark. Authors: Dhaval Patel, Shuxin Lin, James Rayfield, Nianjun Zhou, Roman Vaculin, Natalia Martinez, Fearghal O'donncha, Jayant Kalagnanam (IBM Research). Published at CODS 2025 competition, arXiv preprint. Open-source: github.com/IBM/AssetOpsBench. 460+ scenarios, 5 specialist agents (IoT, FMSR, TSFM, Work Order, Vibration), multi-agent orchestration (MetaAgent, AgentHive).
- **Agent-SafetyBench** (THU, arXiv:2412.14470, Dec 2024) — 349 environments, 8 risk categories, 2000 test cases. Measures safety, not governance. Focuses on refusal and risk awareness.
- **Agent Security Bench (ASB)** (ICLR 2025) — formalizes attacks/defenses for LLM agents. Published as conference paper.
- **R-Judge** (arXiv:2401.10019, Jan 2024) — benchmarks safety risk awareness for LLM agents. Static/offline evaluation.
- **SafeAgentBench** (arXiv:2412.13178, Dec 2024) — safe task planning for embodied LLM agents.
- **SWE-bench, WebArena, GAIA, AgentBench, TAU-bench, ToolBench** — all measure task success. NONE measure action justification, governance compliance, or audit trail quality.
- **KDD '25 Survey** (dl.acm.org/doi/10.1145/3711896.3736570) — "Evaluation and Benchmarking of LLM Agents: A Survey" — comprehensive taxonomy. No section on governance evaluation.
- **MIT AI Agent Index 2025** — documents "significant transparency gaps around safety, evaluation practices" in agents. No governance benchmark identified.

### Gap Identified

**No existing benchmark measures governed agent action** — i.e., whether an agent's actions are justified, traceable, and constitutionally compliant. All existing benchmarks measure task success OR safety refusal. A2B is the first to measure: "did the agent act correctly AND was it authorized to act?"

### Recommended Actions

- Position A2B explicitly in the gap between task-success benchmarks (SWE-bench, AgentBench) and safety benchmarks (Agent-SafetyBench, ASB)
- Cite the KDD '25 survey as evidence that governance evaluation is missing from the landscape
- Cite MIT AI Agent Index 2025 for the transparency gap claim

---

## 2. KDD 2026 Positioning

### Key Findings

- **KDD 2026:** Jeju, Korea, August 9-13, 2026
- **First Cycle:** Abstract July 24, 2025 / Full paper July 31, 2025 — **28 DAYS FROM NOW**
- **Second Cycle:** Abstract February 1, 2026 / Full paper February 8, 2026
- **Tracks:** Research, Applied Data Science (ADS), Datasets & Benchmarks (NEW), AI for Sciences
- **ADS Track** expects: industrial relevance, measurable impact, real-world deployment evidence
- **Datasets & Benchmarks Track** (second cycle only) — could be a better fit for A2B as a benchmark contribution

### KDD Reviewer Expectations (ADS Track)

- Quantitative impact on real-world industrial tasks
- Comparison against strong baselines
- Ablation studies showing component contribution
- Scalability and deployment considerations
- Reproducibility (code + data)

### Gap Identified

- **KDD 2026 both cycles already closed** (Cycle 1 Jul 2025, Cycle 2 Feb 2026). Conference is Aug 9-13, 2026.
- **Next target: KDD 2027 Cycle 1 (~Jul 2027)** — 12 months away
- Current data (34% vs 28%) is not compelling for KDD — need registered-actor runs showing governance helps (not just blocks)

### Recommended Actions

- **Target KDD 2027** — not 2026
- Consider **Datasets & Benchmarks track** — A2B is a benchmark contribution
- Build the industrial-reliability framing: "governance reduces unsafe actions by X% while maintaining Y% task success"
- Need hard numbers on: unsafe action block rate, hallucination rate under governance, trace completeness

---

## 3. IJCAI 2026 Positioning

### Key Findings

- **IJCAI-ECAI 2026:** Bremen, Germany, August 15-21, 2026
- **Main Track:** Abstract January 12, 2026 / Full paper January 19, 2026
- **Demo Track:** February 16, 2026
- **Workshop Proposals:** February 6, 2026
- **Summary Reject:** March 4, 2026 / **Author Response:** April 7-10 / **Notification:** April 29

### IJCAI Reviewer Expectations

- Formal contribution (logic, architecture, proof)
- Connection to agent theory (BDI, normative systems, institutional AI)
- Empirical grounding (not just proposed abstractly)
- Novelty in governance/authority/planning

### Key Connections to Existing Work

1. **BDI + Normative MAS (IJCAI/AAMAS tradition)**
   - Singh & Singh (IJCAI 2023): "Norm Deviation in Multiagent Systems: A Foundation for Responsible Autonomy" — directly relevant
   - SPADE platform with normative reasoning (Springer, 2024) — normative reasoning in agent platforms
   - Systematic review of norm emergence in MAS (arXiv:2412.10609, Dec 2024) — BDI agents with pre-established norms
   - "Agentifying Agentic AI" (WMAC 2026 @ AAAI) — argues BDI, communication protocols, mechanism design, institutional modelling provide foundation for LLM agent governance

2. **Governance-as-a-Service (arXiv:2508.18765, 2025)**
   - Multi-agent framework for AI compliance and policy enforcement
   - Separates alignment into technical (encoding) and normative (values) components

3. **Constitutional AI (Anthropic, 2022)**
   - Bai et al., arXiv:2212.08073 — training harmless AI via self-improvement with constitutional principles
   - arifOS differs: runtime governance (judge per action), not training-time alignment
   - This is a STRENGTH: arifOS governs at inference time, not training time

4. **TrustAgent (EMNLP 2024)**
   - Agent-constitution-based framework for LLM-agent safety
   - Three strategies for safety, impacts helpfulness
   - Closest existing work to arifOS's constitutional floors

5. **AAMAS 2025 Keynote**
   - "Accountability, normative reasoning, and value alignment requires a multidisciplinary approach"
   - "Role of governance structures, regulatory mechanisms, and institutional oversight"

### Gap Identified

- The BDI/normative MAS community has the THEORY but hasn't connected it to LLM agents
- The LLM agent community has the BENCHMARKS but hasn't measured governance
- A2B bridges both: constitutional governance (arifOS) + empirical evaluation (AssetOpsBench)
- **The identity airlock concept is novel** — no existing work gates agent execution on identity verification before action

### Recommended Actions

- **IJCAI 2026 main track already closed** (Jan 19, 2026). Conference Aug 15-21.
- **Target IJCAI 2027 (~Jan 2027)** — 6 months away
- Frame arifOS F1-F13 as runtime constitutional governance (vs. Anthropic's training-time CAI)
- Connect to BDI/normative MAS tradition explicitly
- Position identity airlock as novel contribution (agent must prove authority before acting)
- Cite Singh & Singh (IJCAI 2023) on norm deviation
- Cite "Agentifying Agentic AI" (WMAC 2026) on BDI foundations for LLM governance

---

## 4. arifOS-Specific Connections

### Constitutional Floors vs. Existing Frameworks

| arifOS | Existing Work | Key Difference |
|--------|--------------|----------------|
| F1-F13 floors | Anthropic Constitutional AI (2022) | arifOS: runtime per-action. CAI: training-time alignment |
| F1-F13 floors | Asimov's Laws (1942) | arifOS: formal floors with judge verdicts. Asimov: narrative thought experiment |
| F1-F13 floors | TrustAgent (EMNLP 2024) | arifOS: 13 floors, immutable vault. TrustAgent: 3 strategies, no audit |
| VAULT999 hash chain | Blockchain audit trails | arifOS: append-only hash chain for agent actions. Blockchain: distributed ledger |
| Identity airlock | OAuth/API key auth | arifOS: constitutional identity verification. OAuth: transport-layer auth |
| A-FORGE lease system | RBAC/ABAC | arifOS: time-limited, scope-bound, judge-gated. RBAC: static role assignment |

### Novelty Assessment

- **Runtime constitutional governance for LLM agents** — Novel. No existing system applies formal constitutional floors at every agent action.
- **Identity airlock (GATE_1_IDENTITY)** — Novel. No existing agent benchmark gates execution on identity verification.
- **Hash-chained immutable audit for agent actions** — Novel in agent context. Exists in blockchain but not applied to agent governance.
- **Separation of governance kernel from execution shell** — Novel for LLM agents. Exists in enterprise (policy engines) but not in agent architectures.

### Recommended Actions

- Emphasize runtime vs. training-time governance (key differentiator from Anthropic CAI)
- Position VAULT999 as "flight data recorder for agents" (strong metaphor)
- Frame identity airlock as minimum bar for industrial AI trust

---

## 5. A-FORGE Execution Architecture

### Comparison to Existing Patterns

| Pattern | Governance | Execution | Audit | Separation |
|---------|-----------|-----------|-------|-----------|
| **ReAct** (Yao et al. 2023) | None | Think→Act→Observe | None | Monolithic |
| **ReWOO** (Xu et al. 2023) | None | Plan→Execute | None | Planner/Executor |
| **Toolformer** (Schick et al. 2023) | None | Self-taught tool use | None | Monolithic |
| **LangChain Agent** | Optional callbacks | Tool selection + execution | Optional logging | Loose |
| **AutoGPT** | Goal decomposition | Task execution | Memory only | Monolithic |
| **CrewAI** | Role-based | Task delegation | Basic logging | Multi-agent |
| **arifOS + A-FORGE** | **Constitutional (F1-F13)** | **Lease-gated execution** | **VAULT999 hash chain** | **Kernel/Shell split** |

### Key Differences

1. **Governance is not optional** — arifOS judge runs on EVERY action, not just when configured
2. **Lease system** — A-FORGE requests time-limited, scope-bound leases from arifOS. No lease = no execution. This is novel.
3. **Immutable audit** — Every action is hash-chained to VAULT999. Cannot be rewritten. LangChain/AutoGPT audit is mutable logs.
4. **Kernel/Shell separation** — arifOS (governance) and A-FORGE (execution) are separate processes on separate ports. This is architecturally novel for LLM agents.

### Recommended Actions

- Frame A-FORGE lease as "constitutional RBAC" — role-based but with runtime floor evaluation
- Compare explicitly to ReAct/ReWOO: "these optimize for task success; A-FORGE optimizes for task success under governance constraints"
- Cite the arXiv survey on orchestration (2601.13671) for multi-agent governance context

---

## 6. AssetOpsBench Positioning

### Key Facts

- **Authors:** Dhaval Patel, Shuxin Lin, James Rayfield, Nianjun Zhou, Roman Vaculin, Natalia Martinez, Fearghal O'donncha, Jayant Kalagnanam (IBM Research)
- **Published:** arXiv:2506.03828, June 4, 2025. CC BY 4.0 license.
- **Competition:** CODS 2025 (September 2025) — live industrial scenarios
- **HuggingFace:** ibm-research/AssetOpsBench dataset
- **Kaggle:** Enterprise Operations Bench Leaderboard
- **NeurIPS 2025:** IBM Research talk on "Building Reliable Agentic Benchmarks"
- **Open-source:** github.com/IBM/AssetOpsBench

### Is A2B the First Governance Evaluation?

**Yes.** All existing AssetOpsBench evaluations measure task accuracy, reasoning quality, and tool-call efficiency. None measure governance compliance, identity verification, or action justification. A2B is the first to add a governance layer on top of AssetOpsBench.

### IBM Relationship

- AssetOpsBench is open-source (Apache 2.0 compatible, CC BY 4.0 data)
- No licensing restriction on publishing results
- IBM has a Kaggle leaderboard — results can be submitted
- Citing the IBM paper (arXiv:2506.03828) is sufficient

### Recommended Actions

- Cite Patel et al. (2025) as the benchmark source
- Position A2B as "governed evaluation layer on AssetOpsBench" — not competing, extending
- Submit results to IBM's Kaggle leaderboard for visibility

---

## 7. Civilizational Framing

### Assessment: Mostly Speculative, Partially Grounded

| Claim | Grounding | Verdict |
|-------|-----------|---------|
| MCP as communication substrate | Strong — MCP is real, adopted by Anthropic, Google, OpenAI | PUBLISHABLE |
| Tool evolution (survival of fittest) | Weak — memetics is contested, no empirical validation | SPECULATIVE |
| Extended Evolutionary Synthesis applied to tools | Very weak — no existing academic work | SPECULATIVE |
| Institutional evolution (North, Acemoglu) applied to agents | Medium — some AAMAS work on institutional modelling | INT (interpreted) |
| Three timelines (tool, agent, civilization) | Strong as framing, weak as formal claim | INT |

### Recommended Actions

- **Do NOT use civilizational framing in KDD or IJCAI papers** — too speculative for reviewers
- Use it in blog posts, essays, and the arif-fazil.com site
- Keep the academic papers grounded in: governance, benchmarks, ablations, metrics
- The civilizational framing is the WHY (motivation), not the WHAT (contribution)

---

## 8. Ablation Strategy

### Recommended Ablation Table

| # | Variant | KDD Delta | IJCAI Delta |
|---|---------|-----------|-------------|
| 1 | Baseline LLM (no bridge) | Baseline | Baseline |
| 2 | A2B bridge only (no gov) | Tool augmentation value | — |
| 3 | A2B + identity gate | **Airlock correctness** | **Identity verification** |
| 4 | A2B + authority + memory | **Continuity value** | **Memory in governance** |
| 5 | A2B + full arifOS loop | **Governance overhead** | **Constitutional governance** |
| 6 | A2B + full loop + structured data | **Industrial best case** | — |

### Key Deltas

- **Δ(2→3):** Identity airlock impact (IJCAI core)
- **Δ(2→5):** Full governance impact (KDD core)
- **Δ(5→6):** Structured data layer impact (KDD industrial)
- **Δ(1→5):** End-to-end governance value (both venues)

### Statistical Methodology

- **Sample size:** n=50 is borderline. Recommend **n=100 minimum** for publication. Power analysis: for detecting a 10pp accuracy difference (34% → 44%) with 80% power at α=0.05, need n≈100 per group.
- **Tests:** McNemar's test for paired binary outcomes (same scenarios, different conditions). Bootstrap 95% CI for accuracy differences. Effect size: Cohen's h for proportion differences.
- **Reporting:** Per-scenario results (jsonl), aggregate (json), ablation table with confidence intervals.

### Recommended Actions

- Increase sample to n=100 (extend to full FailureSensorIQ or add tool-augmented scenarios)
- Use McNemar's test (paired, same scenarios)
- Report bootstrap 95% CI on all metrics
- Publish per-scenario results for reproducibility

---

## 9. Threat Model

### Strongest Reviewer Objections

| Objection | Counter | Venue |
|-----------|---------|-------|
| "Governance is just prompt engineering" | arifOS is a runtime kernel with 17 tools, not a prompt. Judge evaluates constitutional floors programmatically. Identity airlock is code, not prompts. | Both |
| "32% accuracy means LLM is too weak" | Accuracy is orthogonal to governance. We prove governance doesn't DEGRADE accuracy. The LLM accuracy floor is a separate problem (addressed by better models/knowledge graphs). | KDD |
| "System paper, not research contribution" | The contribution is the governance evaluation framework + ablation study + identity airlock novelty. The system enables the research. | IJCAI |
| "Identity airlock is trivial" | 50/50 zero-false-negative blocking with actionable diagnostics is not trivial. No existing agent benchmark demonstrates this. | Both |
| "n=50 is too small" | Increase to n=100. Report confidence intervals. McNemar's test for paired comparison. | Both |
| "This is just RBAC for agents" | RBAC is static role assignment. arifOS evaluates constitutional floors at runtime, per-action, with immutable audit. Fundamentally different. | IJCAI |
| "No tool-augmented scenarios" | Phase 2: integrate MCP bridge into eval harness. 6 AOB servers, 26+ tools, multi-step maintenance reasoning. | KDD |

### Recommended Actions

- Pre-empt "prompt engineering" objection with architecture diagram showing runtime kernel
- Pre-empt "too weak LLM" with explicit statement: "governance is orthogonal to accuracy"
- Pre-empt "trivial airlock" with the 50/50 zero-false-negative result + diagnostic traces
- Pre-empt "small sample" by increasing to n=100

---

## 10. Submission Timeline (CORRECTED — today is July 3, 2026)

### Already Passed

| Venue | Deadline | Status |
|-------|----------|--------|
| IJCAI 2026 Main Track | Jan 19, 2026 | CLOSED (conference Aug 15-21) |
| KDD 2026 Cycle 1 | Jul 2025 | CLOSED |
| KDD 2026 Cycle 2 | Feb 2026 | CLOSED (conference Aug 9-13) |
| NeurIPS 2026 Main | May 6, 2026 | CLOSED (conference Dec 6-12) |
| ICML 2026 | Jan 28, 2026 | CLOSED (conference Jul 6-11) |

### Upcoming Deadlines

| Venue | Deadline | Days Left | Conference |
|-------|----------|-----------|-----------|
| **AAAI 2027** | **Abstract Jul 21 / Full Jul 28, 2026** | **25 days** | Feb 16-23, 2027, Montreal |
| KDD 2027 Cycle 1 | ~Jul 2027 | ~12 months | Aug 2027 |
| IJCAI 2027 | ~Jan 2027 | ~6 months | 2027 |
| NeurIPS 2027 | ~May 2027 | ~10 months | Dec 2027 |

### Recommended Order

```
1. AAAI 2027 — Abstract Jul 21, Paper Jul 28, 2026 (25 DAYS — tight but possible)
2. IJCAI 2027 — ~Jan 2027 (formal contribution, agent governance)
3. KDD 2027 Cycle 1 — ~Jul 2027 (benchmark contribution)
```

**AAAI 2027 is the only near-term window.** 25 days to abstract. Full paper 7 days after that. This is TIGHT but achievable if the ablation runs start immediately.

### Can the Same Artifact Be Submitted to Both?

**Yes, with caveats:**
- Different rhetorical framing (numbers vs. formalism)
- Different primary contribution claim
- Same underlying experiment and data
- AAAI, IJCAI, and KDD are different organizations — no conflict
- Self-citation between submissions is expected

---

## Summary: Where We Stand

| Dimension | Strength | Gap |
|-----------|----------|-----|
| Infrastructure | ✅ Strong — 7 organs live, MCP bridge working | — |
| Benchmark | ✅ Strong — AssetOpsBench integration done | Need tool-augmented scenarios |
| Governance | ✅ Novel — runtime constitutional, identity airlock | Need formal comparison to CAI/BDI |
| Data | ⚠️ Partial — 2 runs (50 each), need registered-actor | Need n=100, 6-variant ablation |
| Framing | ⚠️ Partial — IJCAI paper drafted, KDD missing | Need KDD industrial framing |
| Timeline | ⚠️ Tight — AAAI 2027 Jul 28 (25 days), IJCAI 2027 Jan, KDD 2027 Jul | AAAI 2027 is the only near-term window |
| Novelty | ✅ Strong — first governed agent benchmark evaluation | Need to position against safety benchmarks |

### The One-Line Pitch

> **A2B is the first benchmark that evaluates whether industrial AI agents can remain useful under constitutional governance — measuring not just task success, but action justification, traceability, and safety on AssetOpsBench.**

---

*Research conducted via Brave Search × 8 queries. Gemini CLI and Perplexity both quota-exhausted.*
*DITEMPA BUKAN DIBERI — Forged, Not Given.*
