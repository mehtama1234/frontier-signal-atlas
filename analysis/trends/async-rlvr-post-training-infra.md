# Asynchronous & Disaggregated RLVR Post-Training Infrastructure

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `feedback_or_delay`

## Provenance

- **Trend ID**: `trend:async-rlvr-post-training-infra`
- **Theme**: `ai_infrastructure_training_and_serving`
- **Primary Anchor Source**: `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256: f16ae7a8c4d860ee...`, `selected_sections_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Systems research on human-rating and verifier training post-training shows synchronous on-policy step-by-step trials leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
- **Industrial Lab Signal**: 2025–2026 frontier reports (DeepSeek-R1/V3, GigaChat 4 Nov 2026) adopt asynchronous post-training separating inference step-by-step trial fleets, sandboxed code/math verifiers, and gradient-update workers with periodic weight sync.
- **Industry Deployment Signal**: Teams running GRPO/RLVR over tool-using coding agents hit a dual bottleneck: long-tail sandbox execution latency stalls GPU utilization, while excessive staleness between step-by-step trial weights and learner weights destabilizes RL updates.
- **Gap Diagnosis**: Synchronous RL wastes 40–70% of cluster hours on straggler step-by-step trials, yet naive asynchronous pipelines introduce off-policy policy-lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.

## 5-Rung Why-Ladder

1. **What changed**: RLVR training stacks decoupled step-by-step trial generation (running on serving-tuned engines + external verifiers) from policy gradient updates (running on training GPUs) via asynchronous queues and fast weight-broadcast channels.
2. **Why it helps**: Learner GPUs consume verified trajectories continuously instead of sitting idle while one slow 32K-word-piece coding step-by-step trial finishes running unit tests in a sandbox.
3. **Why that matters** (`feedback_or_delay`): It breaks the feedback_or_delay straggler bottleneck of synchronous multi-turn RL without sacrificing cluster utilization, provided weight staleness stays bounded.
4. **Simple picture**: A relay coach stops forcing 20 runners to wait for the slowest sprinter before starting the next drill, letting runners feed times into a rolling scoreboard while updating technique every few minutes.
5. **Disproof test**: If all RLVR step-by-step trials had identical short lengths with zero external verifier latency, or if bounded-staleness async updates diverged on GRPO even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `slowest`, `idle`, `queue`, `stale`, `drift`

**Question & purpose**: Why do training chips sit mostly idle during reasoning-model practice, and what goes wrong if you update too loosely?

**Plain answer**: In lockstep practice, every chip sits idle waiting for the single slowest coding test to finish. Splitting practice workers from learning workers with a rolling queue removes that idle wait. Yet if the queue gets too stale, the learner trains on outdated habits and starts to drift.

**What flips the answer**: If every practice step-by-step trial finishes in nearly the same short time, lockstep training stays simple and avoids stale-update drift.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A newsroom stops holding the printing press for one late reporter, instead publishing rolling editions—while enforcing a strict deadline so yesterday's outdated quotes do not contradict today's facts.

**What the analogy does not preserve**: Outdated news quotes are easy for an editor to spot, whereas off-policy staleness in RL subtly shifts gradient variance until training reward suddenly collapses.

**Transfer puzzle**: A lab trains a coding agent with synchronous GRPO; 10% of trajectories run slow Docker test suites taking 5 minutes while 90% finish in 15 seconds, dropping GPU utilization to 22%. How should they redesign the loop and guard stability?

- **Strong**: Proposes asynchronous/disaggregated rollout-vs-learner pools with fast weight sync to remove the 5-minute straggler idle barrier, and enforces a strict staleness bound (max version lag) plus off-policy clipping to prevent RL drift.
- **Partial**: Suggests asynchronous rollouts to fix idle GPUs, but omits bounding policy staleness.
- **Misconception**: Assumes simply truncating every rollout at 15 seconds fixes the bottleneck without losing the hardest multi-step coding traces.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Asynchronous RLVR / Disaggregated Rollouts` | Separating practice workers from learning workers with a rolling queue | Eliminates GPU straggler bubbles during long-horizon math and coding verification. |
| `Bounded Off-Policy Staleness` | Capping how old a practice trace can be before discarding it | Prevents policy-lag divergence when rollout weights lag behind learner weights. |

**Course-Repo Anchors**:
- `frontier-signal-atlas` — `data/frontier-sources-2026.md`: Pins GigaChat 4 (Nov 2026) and DeepSeek-V3/R1 asynchronous post-training systems.
- `rl-first-principles` — `source-passes/deepseek-r1.md`: Grounds GRPO and verifiable-reward RL optimization dynamics.

**Scope limits**: Straggler utilization losses depend on trajectory-length variance and sandbox execution speed; exact optimal staleness lag varies by RL algorithm.
