# Harness-to-Weights Flywheel: Verified Trace Logging Into Bounded-Staleness Async RL

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `feedback_or_delay`

**Hypothesis**: Instrumenting a thin production agent harness to log exact input-output ID (TITO) trajectories with terminal-exclusion macro-MCC verifiers and feeding recurring failure clusters into bounded-staleness async GRPO cuts per-task generation cost by >40% while eliminating brittle prompt workarounds within one training cycle.

**Why this is white space**: Production teams build harnesses without TITO logging or calibrated verifiers, while RL teams train on synthetic benchmarks disconnected from real production failure modes—leaving a wide gap where waiting_or_movement (GPU stragglers + quadratic context) collides with feedback_or_delay (manual prompt patching).

**Course mechanisms bounding the bet**:
- `cmu-11768-ai-agents-concepts-research` — **Harness-first migration + TITO sequence extension + async GRPO staleness bounds (L1, L12, A3)**: Without TITO parity and bounded staleness (<=4 with importance weighting), async RL collapses; without sequence extension, multi-turn prefix recomputation inflates compute >5x.
- `cmu-11768-ai-agents-concepts-research` — **Terminal-exclusion macro-MCC & verifier false-positive ceiling (A2, L20)**: Any uncalibrated verifier with high false-positive rate caps both best-of-N selection and RL reward fidelity regardless of compute spent.

**2-Week Falsifiable Prototype**: Wrap a 4B–8B open coding/tool agent in a TITO-logging harness over 200 executable FAIL_TO_PASS tasks; run (A) prompt/skill patches only vs. (B) one async GRPO cycle (staleness<=4, importance weighting on, sequence extension preserved) on the failure cluster; measure solve rate, output steps/task, and GPU utilization.

**Kill Criteria (Disproof Test)**: Kill the bet if TITO + async GRPO fails to beat the patched harness on held-out tasks by at least 10 percentage points or fails to cut per-task generation cost by 25% after accounting for sandbox and training compute.
