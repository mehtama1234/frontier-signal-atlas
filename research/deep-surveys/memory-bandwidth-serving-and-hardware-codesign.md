# Why Moving Data Costs More Time Than Doing the Math on Modern Chips

- **Pillar Slug:** `memory-bandwidth-serving-and-hardware-codesign`
- **Primary Fundamental Limit:** `waiting_or_movement`
- **Covered Themes:** `efficient_ai_systems_and_hardware_codesign`, `ai_infrastructure_training_and_serving`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## Why This Problem Exists (First-Principles Opening)

**Why do modern AI chips that can multiply billions of numbers in a split second still sit mostly idle while answering one user?**

- **Why the problem exists:** Writing each new word forces the chip to haul billions of stored model numbers and all saved earlier conversation notes across narrow wires from off-chip memory. Multiplying numbers already inside the processor takes far less time and energy than moving those bytes across wires.
- **Why naive fixes fail:** Buying a chip with faster math circuits does not speed up a processor that spends most of its time waiting for bytes to arrive. Also, mixing long prompt readers with single-word writers on the same machine stalls active conversations behind memory traffic.
- **What fundamental limit governs it:** **Waiting on data movement** (`waiting_or_movement`). Real serving speed rises only when you shrink the bytes moved per word—by storing numbers with fewer digits, packing saved conversation notes tightly, grouping many users together. Also, splitting prompt reading from word writing.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Efficient AI Systems, Compression & Hardware Co-Design
*How do you shrink, schedule, and co-design frontier models so chips stop waiting on memory wires and fit real devices?*

#### Outlier-Aware Low-Bit storing numbers with fewer bits (spike-protecting rounding, SmoothQuant & side-list spike rounding) (`analysis/trends/outlier-aware-low-bit-quantization.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` (`sha256:54ab899867da`)
- **Academia:** storing numbers with fewer bits theory and MIT 6.5940 analyses show that large language and diffusion models concentrate 50x to 100x magnitude outliers in a tiny fixed subset of activation channels, causing uniform low-bit scales to waste nearly all integer levels.
- **Industrial Lab:** Research labs migrate scale difficulty across mathematically equivalent transforms (SmoothQuant), protect the 1% activation-high-impact weight channels (spike-protecting rounding). Also, absorb extreme diffusion spikes into a 16-bit low-rank branch (side-list spike rounding 4-bit weights and activations).
- **Industry:** Production serving stacks ship compact 4-bit stored numbers, compact 4-bit weight and memory (QServe). Also, 8-bit compact numbers/4-bit whole-number chip math steps on cloud GPUs and laptops, cutting memory-bandwidth demand by 2x to 4x during one-word-at-a-time decoding.
- **Gap Diagnosis:** Low-bit weights slash memory traffic, but uncalibrated rounding or naive activation clipping silently degrades reasoning and long-tail code fidelity unless outlier channels are smoothed or absorbed.
- **Disproof Test:** If uniform per-number-grid 4-bit whole-number storing numbers with fewer bits matches SmoothQuant or spike-protecting rounding next-word surprise score on a 7B+ large language model with strong activation outlier channels, then outlier-driven dynamic range distortion is not the cause of degradation.

#### Paged Saved-Note Memory (Saved-Context), Attention Sinks & Unified Long-Context Serving (`analysis/trends/paged-kv-and-sparse-long-context-serving.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/long-context-sparse-attention-lserve.json` (`sha256:c05ddee7d521`)
- **Academia:** Long-context systems studies in MIT 6.5940 show that percentage-scoring step attention dumps unused probability mass onto opening sink word pieces (StreamingLLM) and separates into a small set of retrieval heads plus many local streaming heads (DuoAttention).
- **Industrial Lab:** Labs pair PagedAttention block tables and prefix sharing with hierarchical sparse saved-note (saved-context) paging (LServe) to cut both prefill and decode memory traffic across 100k+ word piece windows.
- **Industry:** Production large language model engines rely on paged saved-note (saved-context) blocks and continuous iteration-level batching to eliminate 60%+ memory fragmentation, while sparse head-level saved-context eviction is beginning to enter long-context agent serving.
- **Gap Diagnosis:** Paging eliminates wasted empty slots, but truly million-word piece agent traces still outgrow single-GPU high-bandwidth memory (main chip memory) unless retrieval and streaming heads are separated without hurting needle-in-a-haystack recall.
- **Disproof Test:** If compressing streaming heads to sink-plus-window causes needle-in-a-haystack recall to collapse even when retrieval heads keep full saved-note (saved-context) history, then attention roles are not separable across heads.

#### Hardware-Co-Designed Edge Search, Patch fast on-chip memory & Ahead-of-Time Codegen (`analysis/trends/hardware-codesigned-tinyml-and-edge-search.json`)
- **Maturity:** `deploying` | **Limit:** `boundary_constraint` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` (`sha256:81f1a2dac230`)
- **Academia:** TinyML co-design in MIT 6.5940 proves that peak early-layer activation fast on-chip memory—not Flash weight count—is the hard feasibility boundary on microcontrollers, and that Once-for-All supernets decouple training from per-device search.
- **Industrial Lab:** Edge labs combine two-stage memory-aware search (TinyNAS), patch-based spatial scheduling (MCUNetV2), and ahead-of-time model-specific codegen (TinyEngine) with joint neural-accelerator search (NAAS).
- **Industry:** Wearables, smart cameras, robotics controllers, and automotive edge chips deploy compiled static runtimes and quantized subnetworks to hit millisecond budgets under tight watt and kilobyte caps.
- **Gap Diagnosis:** Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead, causing models that fit in storage to crash or miss latency targets on-device.
- **Disproof Test:** If a standard layer-by-layer interpreter executes a high-resolution vision network inside 256 KB fast on-chip memory without patch slicing or ahead-of-time buffer scheduling, then peak activation memory and interpreter overhead are not the binding boundary.

#### Chip math step Compilers, chip-level math code Graphs & IO-Aware Hardware Execution (`analysis/trends/kernel-compilers-and-io-aware-execution.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` (`sha256:28a9d5872971`)
- **Academia:** Roofline analysis and IO-aware algorithms (Tile-by-Tile Attention, MIT 6.5940 Lab 1) prove that off-chip high-bandwidth memory (main chip memory) transfers and host chip math step launch gaps—not arithmetic operations per second (FLOPs)—dominate runtime whenever operations per byte sit below the hardware ridge point.
- **Industrial Lab:** Labs build warp-specialized fast on-chip memory-tiled chip math steps (Tile-by-Tile Attention-3, CUTLASS/CuTe, DeepSeek TileKernels) and compiler stacks (Triton, TorchInductor) to fuse elementwise ops and keep intermediate tiles inside fast on-chip fast on-chip memory.
- **Industry:** Production inference servers capture static decode steps into chip-level math code Graphs and ship fused storing numbers with fewer bits-plus-attention chip math steps so GPUs spend cycles computing instead of stalling on Python/CPU dispatch or off-chip memory (main chip memory) round-trips.
- **Gap Diagnosis:** Every new chip generation widens the gap between Number-grid Core compute and off-chip memory (main chip memory) bandwidth, so handwritten or compiler-fused IO-aware chip math steps matter more than shaving raw parameter counts.
- **Disproof Test:** If fusing elementwise ops into fast on-chip memory tiles and capturing static chip-level math code Graphs fails to reduce off-chip memory (main chip memory) bytes transferred or idle profiler gaps on a GPU trace, then memory round-trips and launch stalls were not the bottleneck.

#### Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning (`analysis/trends/structured-nm-sparsity-and-hardware-pruning.json`)
- **Maturity:** `bottlenecked` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` (`sha256:49d45d0a82fb`)
- **Academia:** MIT 6.5940 Lectures 3 and 4 show that fine-grained unstructured pruning achieves high zero ratios yet requires bulky CSC/CSR index pointers and irregular memory fetches that cancel speedups on dense SIMD hardware.
- **Industrial Lab:** Labs pair hardware-aligned 2:4 N:M sparsity (two non-zeros per four values, 2-bit masks) with one-shot large language model pruning and structured width/depth pruning (Minitron) to engage NVIDIA Sparse Number-grid Cores.
- **Industry:** In production large language model serving, weight pruning remains bottlenecked behind 4-bit/8-bit storing numbers with fewer bits (spike-protecting rounding, 8-bit compact numbers, block-scaled 4-bit) because 2:4 pruning often requires costly recovery follow-up training to match quantized quality.
- **Gap Diagnosis:** Deleting parameters only yields wall-clock speedups when zero patterns align with hardware memory coalescing and MMA lanes; otherwise low-bit dense storing numbers with fewer bits delivers cleaner speed-quality trade-offs.
- **Disproof Test:** If a standard GPU runs a 50% randomly pruned matrix faster than a 2:4 structured matrix of equal size without custom sparse hardware, then irregular indexing is not the bottleneck.

#### Sparse Mixture-of-Experts (specialist-router) Routing & All-to-All Expert Parallelism (`analysis/trends/sparse-moe-routing-and-expert-parallelism.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`sha256:551788f7f4ea`)
- **Academia:** Conditional computation theory shows that activating only top-k experts per word piece decouples total parameter capacity from per-word piece math operations (FLOPs), yet imbalanced routing collapses capacity onto a few hot experts.
- **Industrial Lab:** Frontier labs (DeepSeek-V3/V4, Qwen3-specialist-router, Llama-4, gpt-oss-120b) pair auxiliary-loss-free load balancing with dedicated All-to-All Expert Parallelism chip math steps (DeepEP) and native 8-bit compact numbers/MXFP4 expert weights.
- **Industry:** Large-scale serving stacks (SGLang DP+EP on 96 H100s, vLLM, TensorRT-large language model) achieve massive word piece throughput on sparse expert (specialist-router) models, but small single-user batches still suffer because all expert weights must sit in off-chip chip memory (main chip memory) even when few are active.
- **Gap Diagnosis:** Sparse expert routing (specialist-router) cuts active math per word piece dramatically, yet shifts the bottleneck directly into off-chip memory (main chip memory) capacity for dormant experts and cross-GPU All-to-All dispatch/combine network traffic.
- **Disproof Test:** If doubling the number of routed experts across nodes leaves All-to-All dispatch time negligible and single-user off-chip memory (main chip memory) footprint flat, then expert movement and capacity walls are not binding.

#### 3D/4D Distributed Parallelism & Native 8-bit compact numbers/4-bit compact numbers Pretraining (`analysis/trends/distributed-parallelism-and-low-precision-training.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`sha256:551788f7f4ea`)
- **Academia:** MIT 6.5940 Lecture 19 and microscaling research show how 3D parallelism (DP/TP/PP + ZeRO/FSDP) bounds pipeline bubble fraction (p-1)/(m+p-1) and why block-level scaling + random-step rounding are required to prevent gradient bias in 4-bit training.
- **Industrial Lab:** DeepSeek-V3 proved selective 8-bit compact numbers pretraining (128x128 weight blocks, 128x1 activation tiles, high-precision norms/gating/optimizer). Meanwhile, NVIDIA Blackwell pushes microscaling block-scaled 4-bit (16-element blocks + 8-bit compact numbers scales, ~1.5% loss gap vs 2.5% for MXFP4).
- **Industry:** Frontier clusters run 8-bit compact numbers training with ZeRO/FSDP and intra-node fast chip-to-chip wire Number-grid Parallelism in production. Meanwhile, native 4-bit compact numbers pretraining remains research-grade in 2026 because tiny numerical instability wastes millions of dollars in extra word pieces.
- **Gap Diagnosis:** Halving numeric bit-width doubles raw Number-grid Core math throughput (FLOPs), which makes inter-node network delay, pipeline bubbles, and subtle backward-pass rounding bias the true scaling walls.
- **Disproof Test:** If unscaled per-number-grid 4-bit compact numbers pretraining or cross-Ethernet Number-grid Parallelism matches block-scaled 8-bit compact numbers/block-scaled 4-bit with intra-node fast chip-to-chip wire TP in final loss and wall-clock time, then synchronization delay and block-scale bias are not binding.

#### Draft-and-Check Word Generation, Split-Pool Prefill/Decode & Serving Goodput (`analysis/trends/speculative-decoding-and-disaggregated-serving.json`)
- **Maturity:** `deploying` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/paged-kv-cache-and-serving-memory.json` (`sha256:ef9bf9292b18`)
- **Academia:** DistServe (OSDI 2024), DuetServe (ICML 2026), EAGLE-3 (NeurIPS 2025), and DFlash (ICML 2026) formalize why co-locating compute-bound prefill with memory-bound decode causes severe tail-latency interference, and prove lossless draft-and-verify acceleration.
- **Industrial Lab:** Labs ship native Multi-Word piece Prediction (MTP) heads (DeepSeek, Qwen3), EAGLE-3 feature drafters, block-diffusion drafters (DFlash), and split across separate pools serving stacks (NVIDIA Dynamo, DeepSeek PD architecture).
- **Industry:** Production engines (SGLang, vLLM, TensorRT-large language model, llama.cpp) deploy PD splitting prompt reading from word writing and MTP/EAGLE-3 to hit strict TTFT and TPOT SLOs—while honestly disabling speculation at high concurrency (batch >= 32) where verification waste drops speed below 1x.
- **Gap Diagnosis:** Optimizing raw word pieces-per-second hides P99 latency spikes and goodput collapse; splitting prefill from decode and speculating word pieces only win inside specific traffic and batch regimes.
- **Disproof Test:** If a heavily batched decode server (concurrency >= 32) or a small single-replica cluster sees lower goodput or slower decode with speculation and PD splitting turned on, then the overhead of rejected drafts or saved-note (saved-context) network transfers outweighs the gain.

#### Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention) (`analysis/trends/efficient-multimodal-video-and-diffusion.json`)
- **Maturity:** `inflecting` | **Limit:** `information` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` (`sha256:03ea66e1f07a`)
- **Academia:** MIT 6.5940 Lectures 16-18 show that high-resolution images and long videos explode dense quadratic attention across dozens of denoising steps unless spatial word pieces are aggressively compressed (DC-AE 32x-64x) and attention is linearized or localized.
- **Industrial Lab:** MIT HAN Lab and frontier media labs ship SANA (linear-attention 4K diffusion), SANA-Video, Sparse VideoGen, Radial Attention for long video, HART hybrid one-word-at-a-time-diffusion, and 4-bit weights and activations side-list spike rounding.
- **Industry:** Real-time image and video apps deploy few-step distilled linear/sparse denoisers and 4-bit quantized weights on consumer GPUs and laptops, while multimodal serving begins disaggregating vision encoders (EPDServe).
- **Gap Diagnosis:** Compressing spatial word pieces 64x and skipping distant attention pairs make real-time video synthesis practical, yet aggressive compression still risks blurring small text and fine geometric consistency.
- **Disproof Test:** If 32x-64x latent compression or Radial Attention visibly degrades small text legibility and multi-second object permanence compared to dense 8x latent baselines, then too much spatial information was discarded.

### Theme: AI Infrastructure, Distributed Training & Inference Serving
*When models outgrow a single chip, what stops GPUs from sitting idle waiting on memory, networks, and power?*

#### Split-Pool Prefill/Decode Serving & Saved-Note (Saved-Context) Fabrics (`analysis/trends/disaggregated-prefill-decode-kv-fabrics.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** DistServe (Zhong et al., 2024) proved that separating compute-bound prefill from memory-bandwidth-bound decode serves up to 7.4× more requests or meets 12.6× tighter SLOs while keeping >90% of requests inside latency targets.
- **Industrial Lab:** Mooncake (FAST 2025 Best Paper, arXiv:2407.00079) turned saved conversation-note (saved conversation memory) pooling into a first-class fabric for Kimi. Also, DeepSeek deployed large-scale PD splitting prompt reading from word writing across SGLang and custom transfer engines.
- **Industry:** By 2026 NVIDIA Dynamo, vLLM, SGLang, llm-d. Also, Ray Serve ship split across separate pools prefill/decode with Mooncake/LMCache stores—yet small clusters find saved-note (saved-context) transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
- **Gap Diagnosis:** Colocating prefill and decode causes long prompts to stall every concurrent user's word piece stream. splitting prompt reading from word writing eliminates interference but trades GPU contention for high-speed RDMA/fast chip-to-chip wire saved-note (saved-context) transfer bandwidth.
- **Disproof Test:** If colocated prefill and decode matched split across separate pools pools in P99 time-between-word pieces under mixed 32K-prompt and short-chat traffic without stalling active streams, splitting GPU pools would add pure network overhead.

#### Asynchronous & split across separate pools Pass-Fail Outcome (outcome-verified training) Post-Training Infrastructure (`analysis/trends/async-rlvr-post-training-infra.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Systems research on human-preference and pass-fail outcome (outcome-verified training) post-training shows synchronous on-policy rollouts leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
- **Industrial Lab:** 2025–2026 frontier reports (DeepSeek-R1/V3, GigaChat 4 Nov 2026) adopt asynchronous post-training separating inference rollout fleets, sandboxed code/math verifiers, and gradient-update workers with periodic weight sync.
- **Industry:** Teams running group-relative pass-fail outcome training (group-scored policy training/outcome-verified training) over tool-using coding agents hit a dual bottleneck: long-tail sandbox execution latency stalls GPU utilization. Meanwhile, excessive staleness between rollout weights and learner weights destabilizes RL updates.
- **Gap Diagnosis:** Synchronous RL wastes 40–70% of cluster hours on straggler rollouts, yet naive asynchronous pipelines introduce off-policy policy-lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.
- **Disproof Test:** If all pass-fail outcome (outcome-verified training) rollouts had identical short lengths with zero external verifier latency, or if bounded-staleness async updates diverged on group-scored policy training even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.

#### 8-bit compact numbers/4-bit compact numbers Mixed-Precision & 3D/4D Sparse-Expert (specialist-router) Parallel Training (`analysis/trends/fp8-fp4-parallel-training-stability.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Distributed-training systems work (Zero Bubble, DualPipe, blockwise 8-bit compact numbers scaling) targets pipeline bubbles and cross-node sparse-expert (specialist-router) all-to-all communication that otherwise sit directly on the training critical path.
- **Industrial Lab:** DeepSeek-V3 (arXiv:2412.19437) trained a 671B/37B sparse-expert (specialist-router) model on 14.8T word pieces in 2.664M H800 GPU hours ($5.576M official run) using fine-grained 128×128 weight / 1×128 activation 8-bit compact numbers scaling, DualPipe bidirectional overlap, and auxiliary-loss-free balancing; GigaChat 4 (Nov 2026) replicated this 8-bit compact numbers recipe at 708B.
- **Industry:** Enterprises adopting 8-bit compact numbers/4-bit compact numbers training find that naive per-number-grid scaling triggers loss spikes and expert-routing collapse, requiring fine-grained block scaling while keeping numerically sensitive norms and master weights in BF16/FP32.
- **Gap Diagnosis:** Hardware 8-bit compact numbers/4-bit compact numbers number-grid cores promise 2–4× peak math throughput (FLOPs), yet real training speedup depends equally on hiding cross-node sparse-expert (specialist-router) all-to-all communication (DualPipe/DeepEP) and preventing storing numbers with fewer bits outliers from destabilizing late-stage convergence.
- **Disproof Test:** If naive per-number-grid 8-bit compact numbers matched blockwise 8-bit compact numbers stability at 600B+ scale, or if cross-node sparse-expert (specialist-router) all-to-all never stalled step time without DualPipe overlap, fine-grained co-design would be unnecessary.

#### Hardware-Aware GPU Chip math steps & ML Compiler Stacks (`analysis/trends/gpu-kernel-engineering-and-ml-compilers.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Compiler and chip math step research (Triton, ThunderKittens, Tile-by-Tile Attention, MLIR) shows naive PyTorch graphs spend most time shuttling intermediate number-grids to and from off-chip memory (main chip memory) rather than executing number-grid-core math.
- **Industrial Lab:** Frontier labs open-source bespoke architecture-tuned chip math steps (DeepSeek FlashMLA, DeepGEMM, DeepEP) that fuse attention, storing numbers with fewer bits. Also, all-to-all communication directly into fast on-chip memory/register tiles, even dropping older GPU generations for new 8-bit compact numbers/4-bit compact numbers paths.
- **Industry:** Most enterprises rely on TorchInductor/Triton compilers for portability while paying a 1.3–2× gap on new attention/sparse-expert (specialist-router) ops until vendor or open-source custom chip math steps catch up on each new chip generation.
- **Gap Diagnosis:** Every new GPU generation (Hopper → Blackwell → upcoming silicon) changes number-grid-core shapes, async copy engines. Also, 4-bit compact numbers/8-bit compact numbers units faster than general compilers adapt, creating a recurring tension between portable compiler code and hand-tuned chip math steps.
- **Disproof Test:** If unfused eager PyTorch ops achieved the same word pieces/sec and off-chip memory (main chip memory) utilization as fused fast on-chip memory-tiled chip math steps (FlashMLA/Triton) on long-context inference, custom chip math step fusion would not matter.

#### Datacenter Power, Cooling, Off-Chip Memory (main chip memory) & Interconnect Walls (`analysis/trends/datacenter-power-hbm-optical-walls.json`)
- **Maturity:** `bottlenecked` | **Limit:** `boundary_constraint` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Computer-architecture and systems studies show chip math throughput (FLOPs) scaled far faster than off-chip electrical signaling, stacked memory (main chip memory) packaging yield, and grid-interconnection power capacity.
- **Industrial Lab:** Labs design architectures explicitly around interconnect domains (keeping sparse-expert, or specialist-router, parallelism inside fast chip-to-chip wire domains, compressing saved conversation notes via compressed-memory attention to cut off-chip memory footprint. Also, co-locating clusters near dedicated power).
- **Industry:** Hyperscalers face multi-year electrical attention-based model/grid queues, liquid-cooling retrofits for 100kW+ racks, and networking cost walls when scaling split across separate pools inference and 100K-GPU training fabrics.
- **Gap Diagnosis:** Algorithmic benchmarks assume elastic, free compute, whereas real 2026 deployment is physically gated by megawatts per rack, liquid cooling, off-chip memory (main chip memory) capacity, and inter-node optical bandwidth.
- **Disproof Test:** If scaling cluster size by 10× scaled training and serving throughput linearly without rack-power limits, cooling redesigns, or cross-node interconnect stalls, physical datacenter walls would not bind AI scaling.

## 2. Collision Bet Memos & Measured Laptop Benchmark Verdicts

### Shared Saved-Note (Saved-Context) Fabric Bridging Split-Pool Prefill/Decode Serving & Async Outcome-Verified (outcome-verified training) Rollouts (`analysis/bets/disaggregated-rlvr-kv-fabric-co-design.json`)
- **Colliding Limits:** `waiting_or_movement` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Reusing a Mooncake-style distributed saved-note (saved conversation memory) store across branched pass-fail outcome (outcome-verified training) coding rollouts (sharing common repo/system prefixes across N=16 parallel attempts) cuts rollout GPU-hours by >50% while bounding weight-sync staleness to <= 2 steps.
- **Measured Simulation Summary (`data/bet-results.json`):** Shared prefix saved-context-fabric + async learner queue (staleness<=2) cut 16-sample 32K group-scored policy training step time from 14.8s to 7.6s (1.95x rollouts/GPU-hr) with 14.5% saved-context-transfer overhead.
- **Kill-Criteria Check:** Pass: saved-context transfer overhead 14.5% (<=25% ceiling) and pass@1 delta -0.8 pts (<=2.0 pt bar).

### Regime-Aware Serving Routers: Auto-Switching splitting prompt reading from word writing, MTP Speculation & W4A8/block-scaled 4-bit by Live Batch & Prefix Load (`analysis/bets/efficient-serving-disaggregation-speculation.json`)
- **Colliding Limits:** `waiting_or_movement` × `incentive_or_proxy_gap` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** A regime-aware serving controller that dynamically enables MTP/EAGLE-3 speculation only in low-concurrency memory-bound windows, routes shared-prefix agent loops to warm saved-context nodes. Also, disaggregates prefill only above the saved-context-transfer crossover improves SLO-compliant goodput per dollar by >35% over static vLLM/SGLang configurations.
- **Measured Simulation Summary (`data/bet-results.json`):** Regime-aware auto-toggling router achieved 665 goodput tok/s/GPU vs. 525 for best static PD+MTP (+26.7%) with 6.4 ms mode-switch overhead.
- **Kill-Criteria Check:** Pass: +26.7% goodput over best static profile (>=20% bar) and 6.4 ms switch overhead (<=15 ms ceiling).
