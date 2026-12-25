# Shared Prefix-State Cache Fabric Bridging Disaggregated Prefill/Decode Serving & Async RLVR Rollouts

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `feedback_or_delay`

**Hypothesis**: Reusing a Mooncake-style distributed prefix-state cache store across branched RLVR coding rollouts (sharing common repo/system prefixes across N=16 parallel attempts) cuts rollout GPU-hours by >50% while bounding weight-sync staleness to <= 2 steps.

**Why this is white space**: Inference teams optimize disaggregated KV fabrics for user chat while RL teams run bespoke rollout scripts that re-prefill the same repository context 16 times per GRPO group.

**Course mechanisms bounding the bet**:
- `frontier-signal-atlas` — **DistServe 7.4× goodput & Mooncake KV-centric disaggregation**: Prefill/decode separation only wins when prefix reuse and concurrency amortize KV transfer bandwidth.
- `rl-first-principles` — **GRPO multi-sample group rollouts**: Group-relative advantages require N>=8 parallel trajectories per prompt, multiplying shared-prefix waste if uncached.

**2-Week Falsifiable Prototype**: Run a 16-sample GRPO coding rollout loop on a 32K-unit repo prompt comparing (A) independent vLLM workers vs. (B) prefix-cached disaggregated prefill + async learner queue with staleness cap=2; measure rollouts/GPU-hour and reward curve stability.

**Kill Criteria (Disproof Test)**: Kill the bet if KV-transfer overhead or weight-broadcast pauses consume >25% of step time or if staleness=2 degrades final pass@1 by >2 points.
