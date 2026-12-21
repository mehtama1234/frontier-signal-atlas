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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for AI Infrastructure, Distributed Training & Inference Serving. We cover 6 pinned subtopics anchored to 2 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: AI Infrastructure, Distributed Training & Inference Serving

### Plain-English Topic Primer (Zero Background Needed)

Training and serving large AI programs requires thousands of linked chips, fast network cables, cooling systems, and carefully timed data transfers. This topic studies how to split work across machines, overlap math with network transfers, and separate reading long inputs from writing one word-piece at a time. When chips sit idle waiting for power, cooling, memory reads, or slow network links, adding more raw math speed does not help. Good infrastructure keeps every chip fed without letting one stalled machine freeze the whole cluster.

**Binding Limits Here:** Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`); Feedback or Delay Limit (`feedback_or_delay`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics | `deploying` | `waiting_or_movement` |
| 2 | Asynchronous & Disaggregated RLVR Post-Training Infrastructure | `inflecting` | `feedback_or_delay` |
| 3 | FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training | `deploying` | `waiting_or_movement` |
| 4 | Hardware-Aware GPU Kernels & ML Compiler Stacks | `inflecting` | `waiting_or_movement` |
| 5 | Datacenter Power, Cooling, fast chip memory & Interconnect Walls | `bottlenecked` | `boundary_constraint` |
| 6 | Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap | `deploying` | `feedback_or_delay` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`frontier-signal-atlas`, `jax-ml-scaling-book-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 6 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `boundary_constraint` (1), `waiting_or_movement` (3), `feedback_or_delay` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for AI Infrastructure, Distributed Training & Inference Serving so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (10 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `quantization` | Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error. |
| `rlvr` | Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings. |
| `fp8` | An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range. |
| `fp4` | A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `nvlink` | A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |
| `disaggregated` | Running prompt reading and one-by-one answer writing on separate pools of chips so long prompts do not stall live replies. |
| `grpo` | Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average. |

<!-- Speaker Notes: Define only the exact technical words that appear in the AI Infrastructure, Distributed Training & Inference Serving slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/6: Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why does one long prompt freeze replies for everyone else sharing the same AI server, and how does splitting the work fix it?
- **When This Answer Flips:** If prompts are short or the network pipe between chips is slow. Copying saved memory across the pipe costs more time than keeping both steps on one chip.
- **What Actually Changes:** LLM serving engines split prompt reading (prefill). It also token generation (decode) onto dedicated GPU pools connected by a distributed saved prompt memory transfer fabric (Mooncake, LMCache, NVIDIA Dynamo).
- **Why the Mechanism Works:** Prefill saturates matrix-multiply compute while decode waits on fast chip memory memory bandwidth. Putting them on separate GPUs stops one heavy prompt from freezing the token-generation pace of every active user on the same chip.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** It resolves the waiting_or_movement interference wall between two mismatched workloads. Lifting tail-latency goodput dramatically once traffic and prompt lengths are large enough to amortize KV transfer.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* DistServe (Zhong et al., 2024) proved that separating compute-bound prefill from memory-bandwidth-bound decode serves up to 7.4× more requests or meets 12.6× tighter SLOs. At the same time, keeping >90% of requests inside latency targets.
  - *Industrial Lab:* Mooncake (FAST 2025 Best Paper, arXiv:2407.00079) turned saved prompt memory pooling into a first-class fabric for Kimi. In addition, DeepSeek deployed large-scale PD disaggregation across SGLang and custom transfer engines.
  - *Industry:* By 2026 NVIDIA Dynamo, vLLM, SGLang, llm-d, and Ray Serve ship disaggregated prefill/decode with Mooncake/LMCache stores. Yet small clusters find KV-transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
  - *Gap Diagnosis:* Colocating prefill and decode causes long prompts to stall every concurrent user's token stream; disaggregation eliminates interference but trades GPU contention for high-speed RDMA/NVLink KV-transfer bandwidth.
- **Disproof Test:** If colocated prefill and decode matched disaggregated pools in P99 time-between-tokens under mixed 32K-prompt and short-chat traffic without stalling active streams. Splitting GPU pools would add pure network overhead.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics: Reading a huge prompt is heavy math work, while typing each reply word is quick memory work. Running both on one chip makes quick replies wait behind every heavy read. Splitting them onto separate chips linked by a fast pipe keeps replies smooth. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 2/6: Asynchronous & Disaggregated RLVR Post-Training Infrastructure
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why do training chips sit mostly idle during reasoning-model practice, and what goes wrong if you update too loosely?
- **When This Answer Flips:** If every practice step-by-step trial finishes in nearly the same short time, lockstep training stays simple and avoids stale-update drift.
- **What Actually Changes:** RLVR training stacks decoupled step-by-step trial generation (running on serving-tuned engines + external verifiers) from policy gradient updates (running on training GPUs) via asynchronous queues. It also fast weight-broadcast channels.
- **Why the Mechanism Works:** Learner GPUs consume verified trajectories continuously instead of sitting idle while one slow 32K-token coding step-by-step trial finishes running unit tests in a sandbox.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It breaks the feedback_or_delay straggler bottleneck of synchronous multi-turn RL without sacrificing cluster utilization, provided weight staleness stays bounded.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Systems research on RLHF/RLVR post-training shows synchronous on-policy step-by-step trials leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
  - *Industrial Lab:* 2025–2026 frontier reports (DeepSeek-R1/V3, GigaChat 4 Nov 2026) adopt asynchronous post-training separating inference step-by-step trial fleets, sandboxed code/math verifiers, and gradient-update workers with periodic weight sync.
  - *Industry:* Teams running GRPO/RLVR over tool-using coding agents hit a dual bottleneck. Long-tail sandbox execution latency stalls GPU utilization, while excessive staleness between step-by-step trial weights and learner weights destabilizes RL updates.
  - *Gap Diagnosis:* Synchronous RL wastes 40–70% of cluster hours on straggler step-by-step trials. Yet naive asynchronous pipelines introduce off-policy policy-lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.
- **Disproof Test:** If all RLVR step-by-step trials had identical short lengths with zero external verifier latency. Or if bounded-staleness async updates diverged on GRPO even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Asynchronous & Disaggregated RLVR Post-Training Infrastructure: In lockstep practice, every chip sits idle waiting for the single slowest coding test to finish. Splitting practice workers from learning workers with a rolling queue removes that idle wait. Yet if the queue gets too stale, the learner trains on outdated habits and starts to drift. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 3/6: FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a lab train a giant model with half-sized numbers without the math blowing up or chips waiting on each other?
- **When This Answer Flips:** If sensitive layers like master weights or normalizations are also forced into tiny numbers, small rounding errors accumulate and ruin late training.
- **What Actually Changes:** Large-scale MoE pre-training shifted from BF16 with synchronous pipeline/all-to-all stalls to blockwise FP8 mixed precision paired with bidirectional compute-communication overlap (DualPipe + DeepEP). Details: 128×128 weight / 1×128 activation tiles.
- **Why the Mechanism Works:** Fine-grained block scaling isolates activation outliers so low-precision matrix multiplies stay accurate without loss spikes. At the same time, overlapping MoE all-to-all transfers with forward/backward compute hides network wait time.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** It attacks the waiting_or_movement limit of multi-thousand-GPU training—shrinking both memory-bandwidth traffic and cross-node communication bubbles simultaneously.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Distributed-training systems work (Zero Bubble, DualPipe, blockwise FP8 scaling) targets pipeline bubbles and cross-node MoE all-to-all communication that otherwise sit directly on the training critical path.
  - *Industrial Lab:* DeepSeek-V3 (arXiv:2412.19437) trained a 671B/37B MoE on 14.8T tokens in 2.664M H800 GPU hours ($5.576M official run) using fine-grained 128×128 weight / 1×128 activation FP8 scaling. DualPipe bidirectional overlap, and auxiliary-loss-free balancing. GigaChat 4 (Nov 2026) replicated this FP8 recipe at 708B.
  - *Industry:* Enterprises adopting FP8/FP4 training find that naive per-tensor scaling triggers loss spikes and expert-routing collapse. This requires fine-grained block scaling while keeping numerically sensitive norms and master weights in BF16/FP32.
  - *Gap Diagnosis:* Hardware FP8/FP4 tensor cores promise 2–4× peak math operations. Yet real training speedup depends equally on hiding cross-node MoE all-to-all communication (DualPipe/DeepEP) and preventing quantization outliers from destabilizing late-stage convergence.
- **Disproof Test:** If naive per-tensor FP8 matched blockwise FP8 stability at 600B+ scale, or if cross-node MoE all-to-all never stalled step time without DualPipe overlap, fine-grained co-design would be unnecessary.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training: Using small numbers doubles speed, yet one huge outlier can cause a math spike across an entire layer. Scaling numbers in tiny local blocks contains each spike. At the same time, sending data between chips while other math runs creates overlap so chips rarely wait. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 4/6: Hardware-Aware GPU Kernels & ML Compiler Stacks
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can two programs doing the exact same AI math run at totally different speeds on the exact same chip?
- **When This Answer Flips:** When a new chip generation changes its hardware layout, hand-tuned kernels break or lose speed until rewritten. In contrast, portable compilers adapt automatically with a modest speed gap.
- **What Actually Changes:** Core Transformer and MoE operators moved from unfused high-level tensor ops to fused, tile-scheduled kernels (FlashMLA, DeepGEMM, Triton, ThunderKittens) that keep intermediate values inside fast on-chip SRAM. It avoids writing back to fast chip memory.
- **Why the Mechanism Works:** Fusing operations eliminates redundant fast chip memory round-trips and saturates asynchronous tensor-core pipelines, turning memory-bound steps into compute-bound throughput.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** It directly attacks the waiting_or_movement limit inside a single chip. Fast chip memory memory bandwidth grows far slower than tensor-core math operations. As a result, avoiding off-chip reads is the primary lever for real speedup.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Compiler and kernel research (Triton, ThunderKittens, FlashAttention, MLIR) shows naive PyTorch graphs spend most time shuttling intermediate tensors to. It also from fast chip memory rather than executing tensor-core math.
  - *Industrial Lab:* Frontier labs open-source bespoke architecture-tuned kernels (DeepSeek FlashMLA, DeepGEMM, DeepEP) that fuse attention, quantization. In addition, all-to-all communication directly into SRAM/register tiles, even dropping older GPU generations for new FP8/FP4 paths.
  - *Industry:* Most enterprises rely on TorchInductor/Triton compilers for portability. At the same time, paying a 1.3–2× gap on new attention/MoE ops until vendor or open-source custom kernels catch up on each new chip generation.
  - *Gap Diagnosis:* Every new GPU generation (Hopper → Blackwell → next-gen) changes tensor-core shapes, async copy engines, and FP4/FP8 units faster than general compilers adapt. This creates a recurring tension between portable compiler code and hand-tuned kernels.
- **Disproof Test:** If unfused eager PyTorch ops achieved the same tokens/sec and fast chip memory utilization as fused SRAM-tiled kernels (FlashMLA/Triton) on long-context inference, custom kernel fusion would not matter.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Hardware-Aware GPU Kernels & ML Compiler Stacks: A chip can multiply numbers much faster than it can fetch them from main memory. Naive code makes wasted trips back and forth, leaving the math units idle. Fused kernels pack several steps onto the fast on-chip bench and match the chip's exact layout. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 5/6: Datacenter Power, Cooling, fast chip memory & Interconnect Walls
**Maturity:** `bottlenecked` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** When AI chips keep getting faster every year, why do giant datacenters still hit a wall on power, heat, and cables?
- **When This Answer Flips:** If sparse models, quantization, or local edge hardware cut energy per token sharply, existing power and cooling budgets can serve far more users without new plants.
- **What Actually Changes:** AI scaling shifted from a pure chip-count problem to a co-designed physical infrastructure problem spanning rack power/liquid cooling. Fast chip memory capacity, NVLink domain topology, and optical networking.
- **Why the Mechanism Works:** Designing model architectures (MLA, MoE sparsity, FP8/FP4) directly against rack-power and NVLink boundaries extracts higher tokens-per-watt and avoids cross-node communication cliffs.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** It hits a hard physical boundary_constraint: you cannot software-patch a missing electrical substation, an overheated rack, or a saturated copper link.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Computer-architecture and systems studies show chip math operations scaled far faster than off-chip electrical signaling, fast chip memory packaging yield, and grid-interconnection power capacity.
  - *Industrial Lab:* Labs design architectures explicitly around interconnect domains. Details: keeping MoE expert parallelism inside NVLink domains, compressing KV caches via MLA to cut fast chip memory footprint, and co-locating clusters near dedicated power.
  - *Industry:* Hyperscalers face multi-year electrical transformer/grid queues, liquid-cooling retrofits for 100kW+ racks, and networking cost walls when scaling disaggregated inference and 100K-GPU training fabrics.
  - *Gap Diagnosis:* Algorithmic benchmarks assume elastic, free compute, whereas real 2026 deployment is physically gated by megawatts per rack, liquid cooling, fast chip memory capacity, and inter-node optical bandwidth.
- **Disproof Test:** If scaling cluster size by 10× scaled training and serving throughput linearly without rack-power limits. Cooling redesigns, or cross-node interconnect stalls, physical datacenter walls would not bind AI scaling.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Datacenter Power, Cooling, fast chip memory & Interconnect Walls: Packing faster chips tighter demands far more electrical power, sheds intense heat, and needs faster cables between racks. When the building hits a power or cable wall, extra chips cannot run at full speed. Real progress now tracks useful tokens per watt, not raw chip count. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 6/6: Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap
**Maturity:** `deploying` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `jax-ml-scaling-book-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can printing one number inside a training loop stall a thousand chips?
- **When This Answer Flips:** If each compiled step already takes many seconds of heavy math, a one-millisecond wait per step barely matters.
- **What Actually Changes:** Whole-graph compilation (`jax.jit`), asynchronous host-device dispatch, operator fusion, and explicit `shard_map` collective placement replace eager un-fused ops and per-step host sync.
- **Why the Mechanism Works:** Enqueuing future compiled steps ahead of time keeps hardware streams full, while explicit `shard_map` collectives overlap network transfers with math instead of triggering silent resharding stalls.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** Synchronous host feedback barriers and un-overlapped collectives drain the execution queue, wasting huge fractions of cluster throughput.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* JAX ML Scaling Book principles quantify how synchronous Python scalar reads drain accelerator command queues and how whole-graph XLA fusion collapses memory-bound elementwise chains into single SRAM passes.
  - *Industrial Lab:* Frontier TPU/GPU training stacks combine `jax.jit` async dispatch, explicit `shard_map` collective overlap, and Python-embedded kernel DSLs. Details: Pallas / CuTe-DSL, 20-30x faster compile than C++ templates, arXiv:2603.05451.
  - *Industry:* Teams debugging low MFU on multi-node clusters repeatedly discover that per-step loss printing, metric logging, or silent GSPMD resharding copies stall thousands of chips between steps.
  - *Gap Diagnosis:* Engineers profile individual kernel math operations while missing host-to-device feedback barriers and compiler-inserted resharding collectives that leave accelerators idle between steps.
- **Disproof Test:** Simulate a 100-step loop comparing eager un-fused ops plus per-step host sync against JIT-fused async dispatch (logging every 50 steps) with 80% collective overlap. If stall time does not drop sharply, the dispatch-delay explanation is falsified.
- **SHA-256 Source Pin:** `b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a` (`jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json`)

<!-- Speaker Notes: Direct system explanation for Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap: Fast frameworks drop work tickets ahead of time so the accelerator queue never runs dry, while compiling bundles small steps into one pass. Printing a loss number forces the host to stop and wait for a receipt before sending the next ticket. Moving logging out of the loop keeps queues full. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: b44d4e7965ee3928... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 6 subtopics in `ai_infrastructure_training_and_serving` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json` (`b44d4e7965ee3928...`)
- **Companion Whitepaper:** `docs/whitepapers/ai_infrastructure_training_and_serving.md`

<!-- Speaker Notes: Close the AI Infrastructure, Distributed Training & Inference Serving deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
