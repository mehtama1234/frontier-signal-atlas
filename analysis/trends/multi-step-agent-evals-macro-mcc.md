# Multi-Step Agent Evals, Macro-MCC & Trajectory Teacher-to-student compression

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `incentive_or_proxy_gap`

## Provenance

- **Trend ID**: `trend:multi-step-agent-evals-macro-mcc`
- **Theme**: `end_to_end_ai_agents_systems_safety_and_trust`
- **Primary Anchor Source**: `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json` (`sha256: 6456b7d7d55889fe...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: CMU 11-768 Assignment 2 and Lecture 20 expose two hard evaluation walls: raw accuracy hides rubber-stamp judges on imbalanced errors (requiring terminal-exclusion macro-MCC), and imperfect verifiers impose a strict Bayes ceiling on repeated-sampling Pass@k.
- **Industrial Lab Signal**: Labs build executable sandboxed gyms (SWE-Gym, tau^2-bench, OSWorld) and move beyond naive best-of-N toward Parallel-Distill-Refine (PDR) and Recursive Tournament Voting (RTV) to extract signal from near-miss trajectories.
- **Industry Deployment Signal**: Most production teams still rely on vibe-checks, raw accuracy, or uncalibrated LLM-as-judge prompts; observability tools (Laminar, MLflow) capture traces without controlled observation A/B experiments or error-family rubrics.
- **Gap Diagnosis**: Industry buys tracing dashboards thinking logs equal evaluation; A2's macro-MCC lab (80.7% accuracy vs. 0.000 MCC for a rubber-stamp judge) and L20's verifier ceiling (0.600 cap vs. 1.000 oracle Pass@64) prove that uncalibrated judges silently destroy both evals and test-time scaling.

## 5-Rung Why-Ladder

1. **What changed**: Agent evaluation shifted from aggregate pass-rate accuracy and static final-answer grading to error-family macro-MCC scoring over full trajectories, controlled observation A/B experiments, and verifier-calibrated teacher-to-student compression (PDR/RTV).
2. **Why it helps**: Balanced correlation metrics immediately expose majority-class collapse (constant 'pass' judges score 0.0), terminal exclusion prevents double-counting crashes, and trajectory inspection catches silent wrong-data errors that final screenshots hide.
3. **Why that matters** (`incentive_or_proxy_gap`): It directly tightens the incentive_or_proxy_gap limit: every RL run, harness tweak, and test-time search loop is only as trustworthy as the verifier scoring it.
4. **Simple picture**: Grading a building inspector by how well they spot rare gas leaks rather than giving them 95% accuracy for stamping 'safe' on every door.
5. **Disproof test**: If raw accuracy cleanly separated rubber-stamp LLM judges from real error detectors under class imbalance, or if scaling N in best-of-N overcame a 15% verifier false-positive rate, macro-MCC and verifier calibration would be unnecessary.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `rare`, `blind`, `judge`, `ceiling`, `proof`

**Question & purpose**: How can an automated agent judge score eighty percent accuracy while catching zero real bugs, and why does trying more times still get stuck?

**Plain answer**: When bugs are rare, a blind judge that stamps 'good' on every run earns high accuracy while missing every failure. A balanced score exposes that trick right away. Worse, if a noisy judge accepts wrong runs, trying sixty-four times hits a hard ceiling unless you tighten the proof check.

**What flips the answer**: When an exact executable test suite never accepts a broken patch, extra tries keep paying off without hitting a false-accept ceiling.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Auditing a spam filter when only 5% of emails are phishing—marking everything safe gives 95% accuracy yet fails 100% of the security job.

**What the analogy does not preserve**: Email spam is a single binary label, whereas multi-step agent evaluation must separate fatal execution crashes from silent data-processing bugs and visual defects across long code traces.

**Transfer puzzle**: A team uses an LLM judge (18% false-positive rate) to pick the best of 64 SQL-agent rollouts and reports 92% judge accuracy on a suite where 90% of queries are valid. Production error rates do not budge. Why?

- **Strong**: Identifies both failure modes: raw 92% accuracy hides weak rare-bug detection (needs MCC per error family) and the 18% false-positive rate caps best-of-64 precision regardless of N; recommends executable/schema checks and calibrated error-family rubrics.
- **Partial**: Notes the judge is noisy and suggests better judge prompts without explaining the class-imbalance metric flaw or best-of-N false-positive ceiling.
- **Misconception**: Assumes increasing rollouts from 64 to 256 will average out the judge's 18% false positives.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Terminal-Exclusion Macro-MCC` | Balanced hit-and-miss score across error families that excludes fatal crashes from downstream quality buckets | CMU 11-768 Assignment 2 scoring rule that scores constant rubber-stamp judges at 0.000. |
| `Verifier False-Positive Ceiling & PDR/RTV` | Upper limit on picking winners when a noisy judge accepts wrong tries, mitigated by distilling candidate summaries | CMU 11-768 Lecture 20 analysis of repeated sampling limits and tournament teacher-to-student compression. |

**Course-Repo Anchors**:
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json`: Pins Assignment 2 4-family macro-MCC rubric and deterministic Lab 3.
- `cmu-11768-ai-agents-concepts-research` — `analysis/why-ladder/pass_at_k_verifier_ceiling_and_harness_opt.json`: Pins Lecture 20 Pass@k verifier ceiling, PDR, and RTV.

**Scope limits**: Grounded in CMU 11-768 Assignment 2, Lecture 20, and deterministic Labs 3 and 5; MCC still requires separate auditing of explanation evidence quality.
