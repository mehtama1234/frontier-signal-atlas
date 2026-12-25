# Regime-Aware Serving Routers: Auto-Switching Disaggregation, MTP Speculation & W4A8/NVFP4 by Live Batch & Prefix Load

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `incentive_or_proxy_gap`

**Hypothesis**: A regime-aware serving controller that dynamically enables MTP/EAGLE-3 speculation only in low-concurrency memory-bound windows, routes shared-prefix agent loops to warm KV nodes, and disaggregates prefill only above the KV-transfer crossover improves SLO-compliant goodput per dollar by >35% over static vLLM/SGLang configurations.

**Why this is white space**: Teams treat draft-and-check word generation, PD disaggregation, and 4-bit low-bit rounding as static deploy-time flags, even though speculation degrades to 0.5x-0.6x at concurrency >= 32 and PD splitting adds pure overhead below high RPS—colliding the roofline memory wall with static throughput proxy tuning.

**Course mechanisms bounding the bet**:
- `mit-65940-efficient-ai-concepts-research` — **Roofline arithmetic intensity ridge point & PagedAttention saved-context capacity bound**: Speculation wins strictly below the compute-bound batch ridge point; above it, rejected draft word pieces waste scarce Number-Grid Core FLOPs.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — **Repeated sampling & multi-turn agent prefix fan-out**: Agentic test-time search creates highly skewed prefix-sharing and bursty prefill/decode mixes that break static co-located schedulers.

**2-Week Falsifiable Prototype**: Instrument a 2-node SGLang/vLLM harness on mixed chat + coding-agent traces (concurrency 1 to 64, 4k-32k prompts) comparing (A) static co-located FP8, (B) static PD + EAGLE-3/MTP, and (C) regime-aware auto-toggling controller; measure P99 TTFT, P99 TPOT, and goodput/GPU-hour.

**Kill Criteria (Disproof Test)**: Kill the bet if live regime switching adds >15 ms scheduling/KV-migration overhead or fails to beat the best static serving profile by at least 20% goodput across diurnal traffic swings.
