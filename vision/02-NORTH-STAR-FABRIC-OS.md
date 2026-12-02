# North Star 2: `FabricOS` — Memory-First Inference, RL Rollout & Training Fabric

- **Target Fundamental Limits:** `waiting_or_movement` (HBM bandwidth wall in decode/RL rollouts, prefill-decode interference, un-fused kernels), `boundary_constraint` (HBM capacity, FP8 dynamic range), and `incentive_or_proxy_gap` (Goodhart reward over-optimization, chance-level ablation noise).
- **Grounded Evidence:** `DistServe` (`arXiv:2401.09670`), `EAGLE-3` (`arXiv:2503.01840`), `DeepSeek-V3` (`arXiv:2412.19437`, MLA + FP8 + MoE), `FlashAttention-4` (`arXiv:2603.05451`), `Muon` (`arXiv:2502.16982`), `scaling-book` (`lab01–lab12`), `cs329h` (`lab01–lab04`), `cs336` (`lab01–lab03`).

---

## 1. Product Vision & User Promise
Serve long-context agents and run post-training RL rollouts at **peak HBM-bandwidth utilization**—and train/align models with **built-in Goodhart guards and WSD schedule flexibility**—so compute dollars convert into maximum verified intelligence per watt.

---

## 2. Core Capabilities & SOTA Mechanisms

### A. Inference & RL Rollout Plane (Memory-First Serving)
1. **Prefill-Decode Disaggregation Router (`DistServe`):**
   - Routes compute-bound prompt prefills to high-TFLOP prefill pools (tuned for TTFT SLO) and memory-bandwidth-bound decode/RL rollouts to HBM-dense decode pools (tuned for TPOT SLO), eliminating cross-phase latency spikes (`scaling-book lab05` / `d2l lab05`).
2. **Speculative Verification Engine (`EAGLE-3`):**
   - Automatically enables $K$-token speculative drafting whenever batch size sits below the hardware ridge point (~240 tokens in BF16), cutting low-batch decode latency >3x (`scaling-book lab06`) and disabling drafting when large batches saturate compute.
3. **KV-Cache Compression & Prefix-Sharing:**
   - Supports GQA/MLA compressed latent caches (`d2l lab03`) and radix-tree prefix sharing across parallel GRPO rollouts ($G=8$–$16$ samples sharing one prompt).

### B. Training & Alignment Plane (Anti-Goodhart + WSD)
1. **Critic-Free `GRPO / RLOO` + `RLVR` Engine:**
   - Drops the 50%-HBM critic network (`cs329h lab02`), pairing prompt-grouped baselines with deterministic verifiers (math/code/schema) and live **KL-Over-Optimization Guards** that halt or raise $\beta$ before gold utility turns down (`cs329h lab04`).
2. **WSD Plateau Branching & Late-Stage Annealing:**
   - Maintains a Warmup-Stable-Decay (WSD) plateau checkpoint (`cs336 lab03`) so teams can branch 10–15% clean-data annealing runs (`cs336 lab02`) at any time without restarting from scratch.
3. **Automated 1B Proxy Ablation & MFU Profiler:**
   - Scores candidate changes via continuous bits-per-byte sensors (`cs336 lab01`) and enforces trace-level MFU (not inflated HFU, `scaling-book lab08`) across 5D/Zig-Zag CP/block-FP8 runs.

---

## 3. Core Data Contracts & APIs

```typescript
interface InferencePoolPolicy {
  model_id: string;
  prefill_pool: { tp: number; target_ttft_ms: number; };
  decode_pool: { tp: number; target_tpot_ms: number; kv_compression: "mla" | "gqa" | "fp8_kv"; };
  speculative_draft: { enabled_below_batch: number; k_tokens: number; };
}

interface AlignmentRunSpec {
  base_checkpoint: string;
  algorithm: "grpo" | "rloo" | "dpo" | "ppo";
  group_size_G: number;
  verifier_suite: string[];
  kl_guard: { beta: number; max_sqrt_kl: number; auto_stop_on_length_spike: boolean; };
}
```

- `POST /api/v1/fabric/pools` — Provision disaggregated prefill/decode serving pools with SLO targets.
- `POST /api/v1/fabric/rl-runs` — Launch a critic-free GRPO/RLVR job with KL-guard circuit breakers.
- `GET /api/v1/fabric/telemetry/roofline` — Live arithmetic intensity, HBM utilization, MFU vs. HFU, and p95 TTFT/TPOT.

---

## 4. North Star KPIs
- **SLO-Compliant Goodput:** ≥ 95% of requests meeting both TTFT and TPOT SLOs under bursty prefill traffic.
- **RL Rollout Throughput:** ≥ 2.5x tokens/sec vs. colocated un-speculative baselines.
- **Training MFU:** ≥ 50% sustained on dense / ≥ 35% on MoE with zero silent KL-collapse or HFU-proxy traps.
