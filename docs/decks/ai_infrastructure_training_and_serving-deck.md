---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI Infrastructure, Distributed Training & Inference Serving
## Frontier Topic Conference Deck (`ai_infrastructure_training_and_serving`)

- **Subtopic Count:** 6 pinned frontier subtopics
- **Primary Fundamental Limits:** `boundary_constraint` (1), `waiting_or_movement` (3), `feedback_or_delay` (2)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (3), `inflecting` (2)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for AI Infrastructure, Distributed Training & Inference Serving. We cover 6 pinned subtopics anchored to 2 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: AI Infrastructure, Distributed Training & Inference Serving

In everyday terms, **AI Infrastructure, Distributed Training & Inference Serving** asks where real systems hit hard physical, data, time, or rule walls across **6 concrete subproblems**.
The binding walls here are Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`); Feedback or Delay Limit (`feedback_or_delay`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules forbid solutions outside a strict safe region.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Disaggregated Prefill/Decode Serving & KV-Cache Fabrics | `deploying` | `waiting_or_movement` |
| 2 | Asynchronous & Disaggregated RLVR Post-Training Infrastructure | `inflecting` | `feedback_or_delay` |
| 3 | FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training | `deploying` | `waiting_or_movement` |
| 4 | Hardware-Aware GPU Kernels & ML Compiler Stacks | `inflecting` | `waiting_or_movement` |
| 5 | Datacenter Power, Cooling, HBM & Interconnect Walls | `bottlenecked` | `boundary_constraint` |
| 6 | Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap | `deploying` | `feedback_or_delay` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`frontier-signal-atlas`, `jax-ml-scaling-book-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 6 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `boundary_constraint` (1), `waiting_or_movement` (3), `feedback_or_delay` (2) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame AI Infrastructure, Distributed Training & Inference Serving in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/6: Disaggregated Prefill/Decode Serving & KV-Cache Fabrics
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why does one long prompt freeze replies for everyone else sharing the same AI server, and how does splitting the work fix it?
- **Why It Is Hard:** If prompts are short or the network pipe between chips is slow, copying saved memory across the pipe costs more time than keeping both steps on one chip.
- **Why the Mechanism Works:** Prefill saturates matrix-multiply compute while decode waits on HBM memory bandwidth; putting them on separate GPUs stops one heavy prompt from freezing the token-generation pace of every active user on the same chip.
- **Fundamental Limit (`waiting_or_movement`):** It resolves the waiting_or_movement interference wall between two mismatched workloads, lifting tail-latency goodput dramatically once traffic and prompt lengths are large enough to amortize KV transfer.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* DistServe (Zhong et al., 2024) proved that separating compute-bound prefill from memory-bandwidth-bound decode serves up to 7.4× more requests or meets 12.6× tighter SLOs while keeping >90% of requests inside latency targets.
  - *Industrial Lab:* Mooncake (FAST 2025 Best Paper, arXiv:2407.00079) turned KV-cache pooling into a first-class fabric for Kimi, and DeepSeek deployed large-scale PD disaggregation across SGLang and custom transfer engines.
  - *Industry:* By 2026 NVIDIA Dynamo, vLLM, SGLang, llm-d, and Ray Serve ship disaggregated prefill/decode with Mooncake/LMCache stores—yet small clusters find KV-transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
  - *Gap Diagnosis:* Colocating prefill and decode causes long prompts to stall every concurrent user's token stream; disaggregation eliminates interference but trades GPU contention for high-speed RDMA/NVLink KV-transfer bandwidth.
- **Disproof Test:** If colocated prefill and decode matched disaggregated pools in P99 time-between-tokens under mixed 32K-prompt and short-chat traffic without stalling active streams, splitting GPU pools would add pure network overhead.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Disaggregated Prefill/Decode Serving & KV-Cache Fabrics: A busy coffee shop stops making the same barista both roast big bean batches and pour single espressos, putting roasting in the back room and passing warm beans to the front counter. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 2/6: Asynchronous & Disaggregated RLVR Post-Training Infrastructure
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why do training chips sit mostly idle during reasoning-model practice, and what goes wrong if you update too loosely?
- **Why It Is Hard:** If every practice rollout finishes in nearly the same short time, lockstep training stays simple and avoids stale-update drift.
- **Why the Mechanism Works:** Learner GPUs consume verified trajectories continuously instead of sitting idle while one slow 32K-token coding rollout finishes running unit tests in a sandbox.
- **Fundamental Limit (`feedback_or_delay`):** It breaks the feedback_or_delay straggler bottleneck of synchronous multi-turn RL without sacrificing cluster utilization, provided weight staleness stays bounded.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Systems research on RLHF/RLVR post-training shows synchronous on-policy rollouts leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
  - *Industrial Lab:* 2025–2026 frontier reports (DeepSeek-R1/V3, GigaChat 4 Nov 2026) adopt asynchronous post-training separating inference rollout fleets, sandboxed code/math verifiers, and gradient-update workers with periodic weight sync.
  - *Industry:* Teams running GRPO/RLVR over tool-using coding agents hit a dual bottleneck: long-tail sandbox execution latency stalls GPU utilization, while excessive staleness between rollout weights and learner weights destabilizes RL updates.
  - *Gap Diagnosis:* Synchronous RL wastes 40–70% of cluster hours on straggler rollouts, yet naive asynchronous pipelines introduce off-policy policy-lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.
- **Disproof Test:** If all RLVR rollouts had identical short lengths with zero external verifier latency, or if bounded-staleness async updates diverged on GRPO even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Asynchronous & Disaggregated RLVR Post-Training Infrastructure: A relay coach stops forcing 20 runners to wait for the slowest sprinter before starting the next drill, letting runners feed times into a rolling scoreboard while updating technique every few minutes. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 3/6: FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a lab train a giant model with half-sized numbers without the math blowing up or chips waiting on each other?
- **Why It Is Hard:** If sensitive layers like master weights or normalizations are also forced into tiny numbers, small rounding errors accumulate and ruin late training.
- **Why the Mechanism Works:** Fine-grained block scaling isolates activation outliers so low-precision matrix multiplies stay accurate without loss spikes, while overlapping MoE all-to-all transfers with forward/backward compute hides network wait time.
- **Fundamental Limit (`waiting_or_movement`):** It attacks the waiting_or_movement limit of multi-thousand-GPU training—shrinking both memory-bandwidth traffic and cross-node communication bubbles simultaneously.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Distributed-training systems work (Zero Bubble, DualPipe, blockwise FP8 scaling) targets pipeline bubbles and cross-node MoE all-to-all communication that otherwise sit directly on the training critical path.
  - *Industrial Lab:* DeepSeek-V3 (arXiv:2412.19437) trained a 671B/37B MoE on 14.8T tokens in 2.664M H800 GPU hours ($5.576M official run) using fine-grained 128×128 weight / 1×128 activation FP8 scaling, DualPipe bidirectional overlap, and auxiliary-loss-free balancing; GigaChat 4 (Nov 2026) replicated this FP8 recipe at 708B.
  - *Industry:* Enterprises adopting FP8/FP4 training find that naive per-tensor scaling triggers loss spikes and expert-routing collapse, requiring fine-grained block scaling while keeping numerically sensitive norms and master weights in BF16/FP32.
  - *Gap Diagnosis:* Hardware FP8/FP4 tensor cores promise 2–4× peak FLOPs, yet real training speedup depends equally on hiding cross-node MoE all-to-all communication (DualPipe/DeepEP) and preventing quantization outliers from destabilizing late-stage convergence.
- **Disproof Test:** If naive per-tensor FP8 matched blockwise FP8 stability at 600B+ scale, or if cross-node MoE all-to-all never stalled step time without DualPipe overlap, fine-grained co-design would be unnecessary.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training: A factory speeds up assembly by packing parts into smaller, lighter trays (FP8) and shipping the next tray down the belt while workers bolt the current one (DualPipe), instead of halting the line for every delivery. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 4/6: Hardware-Aware GPU Kernels & ML Compiler Stacks
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can two programs doing the exact same AI math run at totally different speeds on the exact same chip?
- **Why It Is Hard:** When a new chip generation changes its hardware layout, hand-tuned kernels break or lose speed until rewritten, whereas portable compilers adapt automatically with a modest speed gap.
- **Why the Mechanism Works:** Fusing operations eliminates redundant HBM round-trips and saturates asynchronous tensor-core pipelines, turning memory-bound steps into compute-bound throughput.
- **Fundamental Limit (`waiting_or_movement`):** It directly attacks the waiting_or_movement limit inside a single chip: HBM memory bandwidth grows far slower than tensor-core FLOPs, so avoiding off-chip reads is the primary lever for real speedup.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Compiler and kernel research (Triton, ThunderKittens, FlashAttention, MLIR) shows naive PyTorch graphs spend most time shuttling intermediate tensors to and from HBM rather than executing tensor-core math.
  - *Industrial Lab:* Frontier labs open-source bespoke architecture-tuned kernels (DeepSeek FlashMLA, DeepGEMM, DeepEP) that fuse attention, quantization, and all-to-all communication directly into SRAM/register tiles, even dropping older GPU generations for new FP8/FP4 paths.
  - *Industry:* Most enterprises rely on TorchInductor/Triton compilers for portability while paying a 1.3–2× gap on new attention/MoE ops until vendor or open-source custom kernels catch up on each new chip generation.
  - *Gap Diagnosis:* Every new GPU generation (Hopper → Blackwell → next-gen) changes tensor-core shapes, async copy engines, and FP4/FP8 units faster than general compilers adapt, creating a recurring tension between portable compiler code and hand-tuned kernels.
- **Disproof Test:** If unfused eager PyTorch ops achieved the same tokens/sec and HBM utilization as fused SRAM-tiled kernels (FlashMLA/Triton) on long-context inference, custom kernel fusion would not matter.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Hardware-Aware GPU Kernels & ML Compiler Stacks: A carpenter keeps nails, saw, and measuring tape on the workbench right beside the board instead of walking back to the garage shelf after every single cut. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 5/6: Datacenter Power, Cooling, HBM & Interconnect Walls
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** When AI chips keep getting faster every year, why do giant datacenters still hit a wall on power, heat, and cables?
- **Why It Is Hard:** If sparse models, quantization, or local edge hardware cut energy per token sharply, existing power and cooling budgets can serve far more users without new plants.
- **Why the Mechanism Works:** Designing model architectures (MLA, MoE sparsity, FP8/FP4) directly against rack-power and NVLink boundaries extracts higher tokens-per-watt and avoids cross-node communication cliffs.
- **Fundamental Limit (`boundary_constraint`):** It hits a hard physical boundary_constraint: you cannot software-patch a missing electrical substation, an overheated rack, or a saturated copper link.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Computer-architecture and systems studies show chip FLOPs scaled far faster than off-chip electrical signaling, HBM packaging yield, and grid-interconnection power capacity.
  - *Industrial Lab:* Labs design architectures explicitly around interconnect domains (keeping MoE expert parallelism inside NVLink domains, compressing KV caches via MLA to cut HBM footprint, and co-locating clusters near dedicated power).
  - *Industry:* Hyperscalers face multi-year electrical transformer/grid queues, liquid-cooling retrofits for 100kW+ racks, and networking cost walls when scaling disaggregated inference and 100K-GPU training fabrics.
  - *Gap Diagnosis:* Algorithmic benchmarks assume elastic, free compute, whereas real 2026 deployment is physically gated by megawatts per rack, liquid cooling, HBM capacity, and inter-node optical bandwidth.
- **Disproof Test:** If scaling cluster size by 10× scaled training and serving throughput linearly without rack-power limits, cooling redesigns, or cross-node interconnect stalls, physical datacenter walls would not bind AI scaling.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Everyday picture for Datacenter Power, Cooling, HBM & Interconnect Walls: Buying ten faster sports cars does not speed up your commute when the bridge into town only has two lanes and one gas station. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 6/6: Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap
**Maturity:** `deploying` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `jax-ml-scaling-book-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can printing one number inside a training loop stall a thousand chips?
- **Why It Is Hard:** If each compiled step already takes many seconds of heavy math, a one-millisecond wait per step barely matters.
- **Why the Mechanism Works:** Enqueuing future compiled steps ahead of time keeps hardware streams full, while explicit `shard_map` collectives overlap network transfers with math instead of triggering silent resharding stalls.
- **Fundamental Limit (`feedback_or_delay`):** Synchronous host feedback barriers and un-overlapped collectives drain the execution queue, wasting huge fractions of cluster throughput.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* JAX ML Scaling Book principles quantify how synchronous Python scalar reads drain accelerator command queues and how whole-graph XLA fusion collapses memory-bound elementwise chains into single SRAM passes.
  - *Industrial Lab:* Frontier TPU/GPU training stacks combine `jax.jit` async dispatch, explicit `shard_map` collective overlap, and Python-embedded kernel DSLs (Pallas / CuTe-DSL, 20-30x faster compile than C++ templates, arXiv:2603.05451).
  - *Industry:* Teams debugging low MFU on multi-node clusters repeatedly discover that per-step loss printing, metric logging, or silent GSPMD resharding copies stall thousands of chips between steps.
  - *Gap Diagnosis:* Engineers profile individual kernel FLOPs while missing host-to-device feedback barriers and compiler-inserted resharding collectives that leave accelerators idle between steps.
- **Disproof Test:** Simulate a 100-step loop comparing eager un-fused ops plus per-step host sync against JIT-fused async dispatch (logging every 50 steps) with 80% collective overlap; if stall time does not drop sharply, the dispatch-delay explanation is falsified.
- **SHA-256 Source Pin:** `b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a` (`jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json`)

<!-- Speaker Notes: Everyday picture for Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap: A waiter who hands the kitchen ten order tickets in advance so the cooks never stop chopping, versus a waiter who waits for a printed receipt from each dish before placing the next order. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: b44d4e7965ee3928... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 6 subtopics in `ai_infrastructure_training_and_serving` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json` (`b44d4e7965ee3928...`)
- **Companion Whitepaper:** `docs/whitepapers/ai_infrastructure_training_and_serving.md`

<!-- Speaker Notes: Close the AI Infrastructure, Distributed Training & Inference Serving deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
