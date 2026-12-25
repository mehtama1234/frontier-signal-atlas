# AI Infrastructure, Distributed Training & Inference Serving

> **Topic ID:** `ai_infrastructure_training_and_serving` | **Subtopics:** 6 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`)

## 1. Every Production AI Failure Hits One of Six Real Limits

### What You Need to Know First

Training and serving large AI programs requires thousands of linked chips, fast network cables, cooling systems. Also, carefully timed data transfers. This topic studies how to split work across machines, overlap math with network transfers. Also, separate reading long inputs from writing one word-piece at a time. When chips sit idle waiting for power, cooling, memory reads, or slow network links, adding more raw math speed does not help. Good infrastructure keeps every chip fed without letting one stalled machine freeze the whole cluster.

This whitepaper explains **AI Infrastructure, Distributed Training & Inference Serving** across **6 pinned frontier subtopics** in direct everyday language.
Each subtopic names the real problem, why simple fixes fail, what changes, which hard limit binds, and the disproof test.
Across this topic, the binding limits are: `boundary_constraint` (1), `waiting_or_movement` (3), `feedback_or_delay` (2).
Current maturity mix: `bottlenecked`: 1, `deploying`: 3, `inflecting`: 2.

### Key Terms Used in This Guide

| Word or Term | Plain-English Meaning |
| --- | --- |
| `quantization` | Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error. |
| `rlvr` | Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings. |
| `fp8` | An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range. |
| `fp4` | A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk. |
| `hbm` | High Bandwidth Memory, the large main memory bank stacked beside an AI chip that holds billions of weights but moves data slower than on-chip memory. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `nvlink` | A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |
| `disaggregated` | Running prompt reading and one-by-one answer writing on separate pools of chips so long prompts do not stall live replies. |
| `grpo` | Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average. |

### Core Problems and Solutions in This Area

| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |
| ---: | --- | --- | --- | --- | --- |
| 1 | Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics | `deploying` | `waiting_or_movement` | `frontier-signal-atlas` | `f16ae7a8c4d8` |
| 2 | Asynchronous & Disaggregated RLVR Post-Training Infrastructure | `inflecting` | `feedback_or_delay` | `frontier-signal-atlas` | `f16ae7a8c4d8` |
| 3 | FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training | `deploying` | `waiting_or_movement` | `frontier-signal-atlas` | `f16ae7a8c4d8` |
| 4 | Hardware-Aware GPU Kernels & ML Compiler Stacks | `inflecting` | `waiting_or_movement` | `frontier-signal-atlas` | `f16ae7a8c4d8` |
| 5 | Datacenter Power, Cooling, high-bandwidth memory (HBM) & Interconnect Walls | `bottlenecked` | `boundary_constraint` | `frontier-signal-atlas` | `f16ae7a8c4d8` |
| 6 | Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap | `deploying` | `feedback_or_delay` | `jax-ml-scaling-book-concepts-research` | `b44d4e7965ee` |

## 2. Root Causes and Research-to-Production Reality

### 2.1 Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics

- **Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `data/frontier-sources-2026.md`
- **Source SHA-256:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why does one long prompt freeze replies for everyone else sharing the same AI server. Also, how does splitting the work fix it? Reading a huge prompt is heavy math work. Meanwhile, typing each reply word is quick memory work. Running both on one chip makes quick replies wait behind every heavy read. Splitting them onto separate chips linked by a fast pipe keeps replies smooth.
2. **When This Answer Flips:** If prompts are short or the network pipe between chips is slow. Copying saved memory across the pipe costs more time than keeping both steps on one chip.
3. **What Actually Changes & Step-by-Step Mechanism:** AI language model serving engines split prompt reading (prefill). It also token generation (decode) onto dedicated GPU pools connected by a distributed saved prompt memory transfer fabric (Mooncake, LMCache, NVIDIA Dynamo). Prefill saturates matrix-multiply compute while decode waits on high-bandwidth memory (main high-speed chip memory) bandwidth. Putting them on separate GPUs stops one heavy prompt from freezing the token-generation pace of every active user on the same chip.
4. **The Hard Limit It Hits (`waiting_or_movement` — Waiting or Movement Limit):** Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. It resolves the waiting_or_movement interference wall between two mismatched workloads, lifting tail-latency goodput dramatically once traffic and prompt lengths are large enough to amortize saved-memory transfer.
5. **What Test Proves It Wrong (Disproof Test):** If colocated prefill and decode matched disaggregated pools in P99 time-between-tokens under mixed 32K-prompt and short-chat traffic without stalling active streams. Splitting GPU pools would add pure network overhead.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** DistServe (Zhong et al., 2024) proved that separating compute-bound prefill from memory-bandwidth-bound decode serves up to 7.4× more requests or meets 12.6× tighter SLOs. At the same time, keeping >90% of requests inside latency targets.
- **Industrial Lab:** Mooncake (FAST 2025 Best Paper, arXiv:2407.00079) turned saved prompt memory pooling into a first-class fabric for Kimi. In addition, DeepSeek deployed large-scale PD disaggregation across SGLang and custom transfer engines.
- **Industry:** By 2026 NVIDIA Dynamo, vLLM, SGLang, llm-d, and Ray Serve ship disaggregated prefill/decode with Mooncake/LMCache stores. Yet small clusters find saved-memory-transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
- **Gap Diagnosis:** Colocating prefill and decode causes long prompts to stall every concurrent user's token stream; disaggregation eliminates interference but trades GPU contention for high-speed RDMA/fast chip-to-chip wire saved-memory-transfer bandwidth.

### 2.2 Asynchronous & Disaggregated RLVR Post-Training Infrastructure

- **Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `data/frontier-sources-2026.md`
- **Source SHA-256:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why do training chips sit mostly idle during reasoning-model practice. Also, what goes wrong if you update too loosely? In lockstep practice, every chip sits idle waiting for the single slowest coding test to finish. Splitting practice workers from learning workers with a rolling queue removes that idle wait. Yet if the queue gets too stale, the learner trains on outdated habits and starts to drift.
2. **When This Answer Flips:** If every practice step-by-step trial finishes in nearly the same short time, lockstep training stays simple and avoids stale-update drift.
3. **What Actually Changes & Step-by-Step Mechanism:** checked self-training training stacks decoupled step-by-step trial generation from policy gradient updates (running on training GPUs) via asynchronous queues. Details: running on serving-tuned engines + external verifiers. It also fast weight-broadcast channels. Learner GPUs consume verified trajectories continuously instead of sitting idle while one slow 32K-token coding step-by-step trial finishes running unit tests in a sandbox.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. It breaks the feedback_or_delay straggler bottleneck of synchronous multi-turn RL without sacrificing cluster utilization, provided weight staleness stays bounded.
5. **What Test Proves It Wrong (Disproof Test):** If all checked self-training step-by-step trials had identical short lengths with zero external verifier latency. Or if bounded-staleness async updates diverged on group-scored policy training even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Systems research on human-rating training/checked self-training post-training shows synchronous on-policy step-by-step trials leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
- **Industrial Lab:** 2025–2026 frontier reports (DeepSeek-R1/V3, GigaChat 4 Nov 2026) adopt asynchronous post-training separating inference step-by-step trial fleets, sandboxed code/math verifiers, and gradient-update workers with periodic weight sync.
- **Industry:** Teams running group-scored policy training/checked self-training over tool-using coding agents hit a dual bottleneck. Long-tail sandbox execution latency stalls GPU utilization. Meanwhile, excessive staleness between step-by-step trial weights and learner weights destabilizes RL updates.
- **Gap Diagnosis:** Synchronous RL wastes 40–70% of cluster hours on straggler step-by-step trials. Yet naive asynchronous pipelines introduce off-policy policy-lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.

### 2.3 FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training

- **Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `data/frontier-sources-2026.md`
- **Source SHA-256:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** How can a lab train a giant model with half-sized numbers without the math blowing up or chips waiting on each other? Using small numbers doubles speed, yet one huge outlier can cause a math spike across an entire layer. Scaling numbers in tiny local blocks contains each spike. At the same time, sending data between chips while other math runs creates overlap so chips rarely wait.
2. **When This Answer Flips:** If sensitive layers like master weights or normalizations are also forced into tiny numbers, small rounding errors accumulate and ruin late training.
3. **What Actually Changes & Step-by-Step Mechanism:** Large-scale specialist-router pre-training shifted from BF16 with synchronous pipeline/all-to-all stalls to blockwise 8-bit mixed precision paired. It uses bidirectional compute-communication overlap (DualPipe + DeepEP). Details: 128×128 weight / 1×128 activation tiles. Fine-grained block scaling isolates activation outliers so low-precision matrix multiplies stay accurate without loss spikes. Meanwhile, overlapping specialist-router all-to-all transfers with forward/backward compute hides network wait time.
4. **The Hard Limit It Hits (`waiting_or_movement` — Waiting or Movement Limit):** Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. It attacks the waiting_or_movement limit of multi-thousand-GPU training—shrinking both memory-bandwidth traffic and cross-node communication bubbles simultaneously.
5. **What Test Proves It Wrong (Disproof Test):** If naive per-tensor 8-bit matched blockwise 8-bit stability at 600B+ scale. Or if cross-node specialist-router all-to-all never stalled step time without DualPipe overlap, fine-grained co-design would be unnecessary.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Distributed-training systems work (Zero Bubble, DualPipe, blockwise 8-bit scaling) targets pipeline bubbles and cross-node specialist-router all-to-all communication that otherwise sit directly on the training critical path.
- **Industrial Lab:** DeepSeek-V3 (arXiv:2412.19437) trained a 671B/37B specialist-router on 14.8T tokens in 2.664M H800 GPU hours ($5.576M official run) using fine-grained 128×128 weight / 1×128 activation 8-bit scaling. DualPipe bidirectional overlap. Also, auxiliary-loss-free balancing. GigaChat 4 (Nov 2026) replicated this 8-bit recipe at 708B.
- **Industry:** Enterprises adopting compact 8-bit and 4-bit training find that naive per-tensor scaling triggers loss spikes and expert-routing collapse. This requires fine-grained block scaling while keeping numerically sensitive norms and master weights in BF16/FP32.
- **Gap Diagnosis:** Hardware compact 8-bit and 4-bit tensor cores promise 2–4× peak math operations. Yet real training speedup depends equally on hiding cross-node specialist-router all-to-all communication (DualPipe/DeepEP) and preventing quantization outliers from destabilizing late-stage convergence.

### 2.4 Hardware-Aware GPU Kernels & ML Compiler Stacks

- **Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `data/frontier-sources-2026.md`
- **Source SHA-256:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why can two programs doing the exact same AI math run at totally different speeds on the exact same chip? A chip can multiply numbers much faster than it can fetch them from main memory. Naive code makes wasted trips back and forth, leaving the math units idle. Fused kernels pack several steps onto the fast on-chip bench and match the chip's exact layout.
2. **When This Answer Flips:** When a new chip generation changes its hardware layout, hand-tuned kernels break or lose speed until rewritten. In contrast, portable compilers adapt automatically with a modest speed gap.
3. **What Actually Changes & Step-by-Step Mechanism:** Core Transformer and specialist-router operators moved from unfused high-level tensor ops to fused. Tile-scheduled kernels (FlashMLA, DeepGEMM, Triton, ThunderKittens) that keep intermediate values inside fast on-chip fast on-chip memory. It avoids writing back to high-bandwidth memory (main high-speed chip memory). Fusing operations eliminates redundant high-bandwidth memory (main high-speed chip memory) round-trips and saturates asynchronous tensor-core pipelines, turning memory-bound steps into compute-bound throughput.
4. **The Hard Limit It Hits (`waiting_or_movement` — Waiting or Movement Limit):** Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. It directly attacks the waiting_or_movement limit inside a single chip. High-bandwidth memory (main high-speed chip memory) bandwidth grows far slower than tensor-core math operations, so avoiding off-chip reads is the primary lever for real speedup.
5. **What Test Proves It Wrong (Disproof Test):** If unfused eager PyTorch ops achieved the same tokens/sec and high-bandwidth memory (main high-speed chip memory) utilization as fused fast on-chip memory-tiled kernels (FlashMLA/Triton) on long-context inference. Custom kernel fusion would not matter.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Compiler and kernel research (Triton, ThunderKittens, FlashAttention, MLIR) shows naive PyTorch graphs spend most time shuttling intermediate tensors to. It also from high-bandwidth memory (main high-speed chip memory) rather than executing tensor-core math.
- **Industrial Lab:** Frontier labs open-source bespoke architecture-tuned kernels (DeepSeek FlashMLA, DeepGEMM, DeepEP) that fuse attention, quantization. In addition, all-to-all communication directly into fast on-chip memory/register tiles, even dropping older GPU generations for new compact 8-bit and 4-bit paths.
- **Industry:** Most enterprises rely on TorchInductor/Triton compilers for portability. At the same time, paying a 1.3–2× gap on new attention/specialist-router ops until vendor or open-source custom kernels catch up on each new chip generation.
- **Gap Diagnosis:** Every new GPU generation (Hopper → Blackwell → newer) changes tensor-core shapes, async copy engines. Also, 4-bit/8-bit units faster than general compilers adapt. This creates a recurring tension between portable compiler code and hand-tuned kernels.

### 2.5 Datacenter Power, Cooling, high-bandwidth memory (HBM) & Interconnect Walls

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `data/frontier-sources-2026.md`
- **Source SHA-256:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** When AI chips keep getting faster every year, why do giant datacenters still hit a wall on power, heat. Also, cables? Packing faster chips tighter demands far more electrical power, sheds intense heat. Also, needs faster cables between racks. When the building hits a power or cable wall, extra chips cannot run at full speed. Real progress now tracks useful tokens per watt, not raw chip count.
2. **When This Answer Flips:** If sparse models, quantization, or local edge hardware cut energy per token sharply, existing power and cooling budgets can serve far more users without new plants.
3. **What Actually Changes & Step-by-Step Mechanism:** AI scaling shifted from a pure chip-count problem to a co-designed physical infrastructure problem spanning rack power/liquid cooling. High-bandwidth memory (main high-speed chip memory) capacity, fast chip-to-chip wire domain topology. Also, optical networking. Designing model architectures (compressed-memory attention, specialist-router sparsity, compact 8-bit and 4-bit) directly against rack-power and fast chip-to-chip wire boundaries extracts higher tokens-per-watt and avoids cross-node communication cliffs.
4. **The Hard Limit It Hits (`boundary_constraint` — Boundary Constraint):** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone. It hits a hard physical boundary_constraint: you cannot software-patch a missing electrical substation, an overheated rack, or a saturated copper link.
5. **What Test Proves It Wrong (Disproof Test):** If scaling cluster size by 10× scaled training and serving throughput linearly without rack-power limits. Cooling redesigns, or cross-node interconnect stalls, physical datacenter walls would not bind AI scaling.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Computer-architecture and systems studies show chip math operations scaled far faster than off-chip electrical signaling, high-bandwidth memory (main high-speed chip memory) packaging yield, and grid-interconnection power capacity.
- **Industrial Lab:** Labs design architectures explicitly around interconnect domains. Details: keeping specialist-router expert parallelism inside fast chip-to-chip wire domains, compressing saved-memory caches via compressed-memory attention to cut high-bandwidth memory (main high-speed chip memory) footprint. Also, co-locating clusters near dedicated power.
- **Industry:** Hyperscalers face multi-year electrical transformer/grid queues, liquid-cooling retrofits for 100kW+ racks, and networking cost walls when scaling disaggregated inference and 100K-GPU training fabrics.
- **Gap Diagnosis:** Algorithmic benchmarks assume elastic, free compute, whereas real 2026 deployment is physically gated by megawatts per rack, liquid cooling, high-bandwidth memory (main high-speed chip memory) capacity, and inter-node optical bandwidth.

### 2.6 Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap

- **Maturity:** `deploying` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json`
- **Source SHA-256:** `b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why can printing one number inside a training loop stall a thousand chips? Fast frameworks drop work tickets ahead of time so the accelerator queue never runs dry. Meanwhile, compiling bundles small steps into one pass. Printing a loss number forces the host to stop and wait for a receipt before sending the next ticket. Moving logging out of the loop keeps queues full.
2. **When This Answer Flips:** If each compiled step already takes many seconds of heavy math, a one-millisecond wait per step barely matters.
3. **What Actually Changes & Step-by-Step Mechanism:** Whole-graph compilation (`jax.jit`), asynchronous host-device dispatch, operator fusion. Also, explicit `shard_map` collective placement replace eager un-fused ops and per-step host sync. Enqueuing future compiled steps ahead of time keeps hardware streams full. Meanwhile, explicit `shard_map` collectives overlap network transfers with math instead of triggering silent resharding stalls.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. Synchronous host feedback barriers and un-overlapped collectives drain the execution queue, wasting huge fractions of cluster throughput.
5. **What Test Proves It Wrong (Disproof Test):** Simulate a 100-step loop comparing eager un-fused ops plus per-step host sync against JIT-fused async dispatch (logging every 50 steps). It uses 80% collective overlap. If stall time does not drop sharply, the dispatch-delay explanation is falsified.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** JAX ML Scaling Book principles quantify how synchronous Python scalar reads drain accelerator command queues and how whole-graph XLA fusion collapses memory-bound elementwise chains into single fast on-chip memory passes.
- **Industrial Lab:** Frontier TPU/GPU training stacks combine `jax.jit` async dispatch, explicit `shard_map` collective overlap, and Python-embedded kernel DSLs. Details: Pallas / CuTe-DSL, 20-30x faster compile than C++ templates, arXiv:2603.05451.
- **Industry:** Teams debugging low MFU on multi-node clusters repeatedly discover that per-step loss printing, metric logging, or silent GSPMD resharding copies stall thousands of chips between steps.
- **Gap Diagnosis:** Engineers profile individual kernel math operations while missing host-to-device feedback barriers and compiler-inserted resharding collectives that leave accelerators idle between steps.

## 3. University Course Foundations & Source Files

| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |
| --- | --- | --- | --- |
| Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics | `frontier-signal-atlas` | `data/frontier-sources-2026.md` | `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` |
| Asynchronous & Disaggregated checked self-training Post-Training Infrastructure | `frontier-signal-atlas` | `data/frontier-sources-2026.md` | `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` |
| compact 8-bit and 4-bit Mixed-Precision & 3D/4D specialist-router Parallel Training | `frontier-signal-atlas` | `data/frontier-sources-2026.md` | `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` |
| Hardware-Aware GPU Kernels & ML Compiler Stacks | `frontier-signal-atlas` | `data/frontier-sources-2026.md` | `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` |
| Datacenter Power, Cooling, high-bandwidth memory (main high-speed chip memory) & Interconnect Walls | `frontier-signal-atlas` | `data/frontier-sources-2026.md` | `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` |
| Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap | `jax-ml-scaling-book-concepts-research` | `mml/jax-sharding-jit-and-compiler-overlap.json` | `b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a` |

## 4. What This Document Does Not Show

- **Review Status (`claims_allowed: false`):** All subtopics stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.
- **Scope Boundary:** This document reports only pinned fields in `frontier-landscape.json`. It does not invent benchmark numbers, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each mechanism holds only when its stated condition is met. Run the listed disproof test before relying on it in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
