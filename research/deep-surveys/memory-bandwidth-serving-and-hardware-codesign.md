# Deep Survey: Why Moving Data Costs More Time Than Doing the Math on Modern Chips

- **Pillar Slug:** `memory-bandwidth-serving-and-hardware-codesign`
- **Primary Fundamental Limit:** `waiting_or_movement`
- **Covered Themes:** `efficient_ai_systems_and_hardware_codesign`, `ai_infrastructure_training_and_serving`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## Why This Problem Exists (First-Principles Opening)

**Why do modern AI chips that can multiply billions of numbers in a split second still sit mostly idle while answering one user?**

- **Why the problem exists:** Writing each new word forces the chip to haul billions of stored model numbers and all saved short-term conversation memory across narrow wires from main chip memory. Multiplying numbers already inside the processor takes far less time and energy than moving those bytes across wires—packing weights from 16 bits down to 4 bits cuts bytes moved per word by 4× without changing the chip's math circuits.
- **Why naive fixes fail:** Buying a chip with faster math circuits does not speed up a processor that spends most of its time waiting for bytes to arrive. Mixing long prompt readers with single-word writers on the same machine also stalls active conversations behind memory traffic.
- **What fundamental limit governs it:** **Waiting on data movement** (`waiting_or_movement`). Real serving speed rises only when you shrink the bytes moved per word—by packing numbers with fewer bits, paging saved conversation notes tightly, grouping many users together, and splitting prompt reading from word writing (lifting goodput from 525 to 665 word-pieces/sec/GPU, +26.7%, in our router benchmark).

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Efficient AI Systems, Compression & Hardware Co-Design
*How do you shrink, schedule, and co-design frontier models so chips stop waiting on memory wires and fit real devices?*

#### Outlier-Aware Low-Bit Number Packing (`AWQ`, `SmoothQuant` & Side-List Spike Rounding) (`analysis/trends/outlier-aware-low-bit-quantization.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` (`sha256:54ab899867da`)
- **Academia:** Low-bit number packing theory and MIT 6.5940 analyses show that large language and diffusion models concentrate 50× to 100× magnitude outliers in a tiny fixed subset of activation channels, causing uniform low-bit scales to waste nearly all integer levels.
- **Industrial Lab:** Research labs migrate scale difficulty across mathematically equivalent transforms (`SmoothQuant`), protect the 1% high-impact weight channels (`AWQ`), and absorb extreme diffusion spikes into a 16-bit low-rank side branch (`SVDQuant` 4-bit weights and activations).
- **Industry:** Production serving stacks ship compact 4-bit stored weights, compact 4-bit weight-and-memory paths (`QServe`), and 8-bit/4-bit integer chip programs on cloud GPUs and laptops, cutting memory-bandwidth demand by 2× to 4× during one-word-at-a-time decoding.
- **Gap Diagnosis:** Low-bit weights slash memory traffic, but uncalibrated rounding or naive activation clipping silently degrades reasoning and long-tail code fidelity unless outlier channels are smoothed or absorbed.
- **Disproof Test:** If uniform per-array 4-bit integer number packing matches `SmoothQuant` or `AWQ` next-word surprise score on a 7B+ language model with strong activation outlier channels, then outlier-driven dynamic range distortion is not the cause of degradation.

#### Paged Saved Short-Term Memory, Attention Sinks & Unified Long-Context Serving (`analysis/trends/paged-kv-and-sparse-long-context-serving.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/long-context-sparse-attention-lserve.json` (`sha256:c05ddee7d521`)
- **Academia:** Long-context systems studies in MIT 6.5940 show that percentage-scoring attention dumps unused probability mass onto opening sink word pieces (`StreamingLLM`) and separates into a small set of retrieval channels plus many local streaming channels (`DuoAttention`).
- **Industrial Lab:** Labs pair `PagedAttention` block tables and prefix sharing with hierarchical sparse saved-memory paging (`LServe`) to cut both prompt-reading and reply-writing memory traffic across 100k+ word-piece windows.
- **Industry:** Production language-model engines rely on paged saved-memory blocks and continuous iteration-level batching to eliminate 60%+ memory fragmentation, while sparse channel-level saved-memory eviction is beginning to enter long-context agent serving.
- **Gap Diagnosis:** Paging eliminates wasted empty slots, but truly million-word-piece agent traces still outgrow single-GPU main chip memory unless retrieval and streaming channels are separated without hurting needle-in-a-haystack recall.
- **Disproof Test:** If compressing streaming channels to sink-plus-window causes needle-in-a-haystack recall to collapse even when retrieval channels keep full saved short-term memory, then attention roles are not separable across channels.

#### Hardware-Co-Designed Edge Search, Patch On-Chip Memory & Ahead-of-Time Codegen (`analysis/trends/hardware-codesigned-tinyml-and-edge-search.json`)
- **Maturity:** `deploying` | **Limit:** `boundary_constraint` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` (`sha256:81f1a2dac230`)
- **Academia:** TinyML co-design in MIT 6.5940 proves that peak early-layer activation on-chip memory (`SRAM`)—not Flash weight count—is the hard feasibility boundary on microcontrollers, and that Once-for-All supernets decouple training from per-device search.
- **Industrial Lab:** Edge labs combine two-stage memory-aware search (`TinyNAS`), patch-based spatial scheduling (`MCUNetV2`), and ahead-of-time model-specific codegen (`TinyEngine`) with joint neural-accelerator search (`NAAS`).
- **Industry:** Wearables, smart cameras, robotics controllers, and automotive edge chips deploy compiled static runtimes and low-bit packed subnetworks to hit millisecond budgets under tight watt and kilobyte caps.
- **Gap Diagnosis:** Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead, causing models that fit in storage to crash or miss latency targets on-device.
- **Disproof Test:** If a standard layer-by-layer interpreter executes a high-resolution vision network inside 256 KB on-chip memory without patch slicing or ahead-of-time buffer scheduling, then peak activation memory and interpreter overhead are not the binding boundary.

#### Chip-Program Compilers, Static Execution Graphs & IO-Aware Hardware Execution (`analysis/trends/kernel-compilers-and-io-aware-execution.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` (`sha256:28a9d5872971`)
- **Academia:** Roofline analysis and IO-aware algorithms (`FlashAttention`, MIT 6.5940 Lab 1) prove that main chip memory transfers and host chip-program launch gaps—not arithmetic operations per second (`FLOPs`)—dominate runtime whenever operations per byte sit below the hardware ridge point.
- **Industrial Lab:** Labs build warp-specialized on-chip memory-tiled chip programs (`FlashAttention-3`, `CUTLASS`/`CuTe`, `DeepSeek TileKernels`) and compiler stacks (`Triton`, `TorchInductor`) to fuse elementwise ops and keep intermediate tiles inside fast on-chip memory.
- **Industry:** Production inference servers capture static decode steps into static execution graphs (`CUDA Graphs`) and ship fused low-bit-packing-plus-attention chip programs so GPUs spend cycles computing instead of stalling on Python/CPU dispatch or main chip memory round-trips.
- **Gap Diagnosis:** Every new chip generation widens the gap between matrix-math core compute and main chip memory bandwidth, so handwritten or compiler-fused IO-aware chip programs matter more than shaving raw parameter counts.
- **Disproof Test:** If fusing elementwise ops into on-chip memory tiles and capturing static execution graphs fails to reduce main chip memory bytes transferred or idle profiler gaps on a GPU trace, then memory round-trips and launch stalls were not the bottleneck.

#### Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning (`analysis/trends/structured-nm-sparsity-and-hardware-pruning.json`)
- **Maturity:** `bottlenecked` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` (`sha256:49d45d0a82fb`)
- **Academia:** MIT 6.5940 Lectures 3 and 4 show that fine-grained unstructured pruning achieves high zero ratios yet requires bulky index pointers and irregular memory fetches that cancel speedups on dense SIMD hardware.
- **Industrial Lab:** Labs pair hardware-aligned 2:4 N:M sparsity (two non-zeros per four values, 2-bit masks) with one-shot language-model pruning and structured width/depth pruning (`Minitron`) to engage NVIDIA Sparse Matrix Cores.
- **Industry:** In production language-model serving, weight pruning remains bottlenecked behind 4-bit/8-bit low-bit number packing (`AWQ`, 8-bit compact numbers, block-scaled 4-bit) because 2:4 pruning often requires costly recovery follow-up training to match low-bit packed quality.
- **Gap Diagnosis:** Deleting parameters only yields wall-clock speedups when zero patterns align with hardware memory coalescing and matrix-multiply lanes; otherwise low-bit dense number packing delivers cleaner speed-quality trade-offs.
- **Disproof Test:** If a standard GPU runs a 50% randomly pruned matrix faster than a 2:4 structured matrix of equal size without custom sparse hardware, then irregular indexing is not the bottleneck.

#### Sparse Specialist-Router Architectures & All-to-All Expert Parallelism (`analysis/trends/sparse-moe-routing-and-expert-parallelism.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`sha256:551788f7f4ea`)
- **Academia:** Conditional computation theory shows that activating only top-`k` specialists per word piece decouples total parameter capacity from per-word-piece math operations, yet imbalanced routing collapses capacity onto a few hot specialists.
- **Industrial Lab:** Frontier labs (`DeepSeek-V3/V4`, `Qwen3`, `Llama-4`, `gpt-oss-120b`) pair auxiliary-loss-free load balancing with dedicated All-to-All Expert Parallelism chip programs (`DeepEP`) and native 8-bit/4-bit specialist weights.
- **Industry:** Large-scale serving stacks (`SGLang` DP+EP on 96 H100s, `vLLM`, `TensorRT-LLM`) achieve massive word-piece throughput on sparse specialist-router models, but small single-user batches still suffer because all specialist weights must sit in main chip memory even when few are active.
- **Gap Diagnosis:** Sparse specialist routing cuts active math per word piece dramatically, yet shifts the bottleneck directly into main chip memory capacity for dormant specialists and cross-GPU All-to-All dispatch/combine network traffic.
- **Disproof Test:** If doubling the number of routed specialists across nodes leaves All-to-All dispatch time negligible and single-user main chip memory footprint flat, then specialist movement and capacity walls are not binding.

#### 3D/4D Distributed Parallelism & Native 8-Bit / 4-Bit Pretraining (`analysis/trends/distributed-parallelism-and-low-precision-training.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`sha256:551788f7f4ea`)
- **Academia:** MIT 6.5940 Lecture 19 and microscaling research show how 3D parallelism (data/matrix-slice/pipeline + `ZeRO`/`FSDP`) bounds pipeline bubble fraction `(p-1)/(m+p-1)` and why block-level scaling plus random-step rounding are required to prevent update bias in 4-bit training.
- **Industrial Lab:** `DeepSeek-V3` proved selective 8-bit pretraining (128×128 weight blocks, 128×1 activation tiles, high-precision norms/gating/optimizer). Meanwhile, NVIDIA Blackwell pushes microscaling block-scaled 4-bit (16-element blocks + 8-bit scales, ~1.5% loss gap vs. 2.5% for `MXFP4`).
- **Industry:** Frontier clusters run 8-bit training with `ZeRO`/`FSDP` and intra-node fast chip-to-chip matrix-slice parallelism in production. Native 4-bit pretraining remains research-grade in 2026 because tiny numerical instability wastes millions of dollars in extra word pieces.
- **Gap Diagnosis:** Halving numeric bit-width doubles raw matrix-math throughput, which makes inter-node network delay, pipeline bubbles, and subtle backward-pass rounding bias the true scaling walls.
- **Disproof Test:** If unscaled per-array 4-bit pretraining or cross-Ethernet matrix-slice parallelism matches block-scaled 8-bit/4-bit with intra-node fast chip-to-chip links in final loss and wall-clock time, then synchronization delay and block-scale bias are not binding.

#### Draft-and-Verify Decoding, Split Prompt/Reply Serving & Goodput (`analysis/trends/speculative-decoding-and-disaggregated-serving.json`)
- **Maturity:** `deploying` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/paged-kv-cache-and-serving-memory.json` (`sha256:ef9bf9292b18`)
- **Academia:** `DistServe` (OSDI 2024), `DuetServe` (ICML 2026), `EAGLE-3` (NeurIPS 2025), and `DFlash` (ICML 2026) formalize why co-locating compute-bound prompt reading with memory-bound reply writing causes severe tail-latency interference, and prove lossless draft-and-verify acceleration.
- **Industrial Lab:** Labs ship native multi-word-piece prediction (`MTP`) heads (DeepSeek, Qwen3), `EAGLE-3` feature drafters, block-diffusion drafters (`DFlash`), and split-pool serving stacks (`NVIDIA Dynamo`, DeepSeek PD architecture).
- **Industry:** Production engines (`SGLang`, `vLLM`, `TensorRT-LLM`, `llama.cpp`) deploy split prompt/reply serving and `MTP`/`EAGLE-3` to hit strict time-to-first-word and time-per-word service targets—while honestly disabling speculation at high concurrency (`batch >= 32`) where verification waste drops speed below 1×.
- **Gap Diagnosis:** Optimizing raw word-pieces-per-second hides P99 latency spikes and goodput collapse; splitting prompt reading from word writing and speculating word pieces only win inside specific traffic and batch regimes.
- **Disproof Test:** If a heavily batched decode server (`concurrency >= 32`) or a small single-replica cluster sees lower goodput or slower decode with speculation and pool splitting turned on, then the overhead of rejected drafts or saved-memory network transfers outweighs the gain.

#### Efficient Multimodal, Video & Diffusion Generation (`DC-AE`, `SANA` & Radial Attention) (`analysis/trends/efficient-multimodal-video-and-diffusion.json`)
- **Maturity:** `inflecting` | **Limit:** `information` | **Pinned Source:** `mit-65940-efficient-ai-concepts-research/analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` (`sha256:03ea66e1f07a`)
- **Academia:** MIT 6.5940 Lectures 16–18 show that high-resolution images and long videos explode dense quadratic attention across dozens of denoising steps unless spatial word pieces are aggressively compressed (`DC-AE` 32×–64×) and attention is linearized or localized.
- **Industrial Lab:** MIT HAN Lab and frontier media labs ship `SANA` (linear-attention 4K diffusion), `SANA-Video`, `Sparse VideoGen`, Radial Attention for long video, `HART` hybrid sequential-diffusion, and 4-bit `SVDQuant`.
- **Industry:** Real-time image and video apps deploy few-step compressed linear/sparse denoisers and 4-bit packed weights on consumer GPUs and laptops, while multimodal serving begins splitting vision encoders (`EPDServe`).
- **Gap Diagnosis:** Compressing spatial patches 64× and skipping distant attention pairs make real-time video synthesis practical, yet aggressive compression still risks blurring small text and fine geometric consistency.
- **Disproof Test:** If 32×–64× spatial compression or Radial Attention visibly degrades small text legibility and multi-second object permanence compared to dense 8× baselines, then too much spatial information was discarded.

### Theme: AI Infrastructure, Distributed Training & Inference Serving
*When models outgrow a single chip, what stops GPUs from sitting idle waiting on memory, networks, and power?*

#### Split Prompt/Reply Serving Pools & Shared Saved-Memory Fabrics (`analysis/trends/disaggregated-prefill-decode-kv-fabrics.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** `DistServe` (Zhong et al., 2024) proved that separating compute-bound prompt reading from memory-bandwidth-bound reply writing serves up to 7.4× more requests or meets 12.6× tighter latency targets while keeping >90% of requests inside targets.
- **Industrial Lab:** `Mooncake` (FAST 2025 Best Paper, arXiv:2407.00079) turned saved short-term conversation memory pooling into a first-class fabric for Kimi, and DeepSeek deployed large-scale split prompt/reply serving across `SGLang` and custom transfer engines.
- **Industry:** By 2026 `NVIDIA Dynamo`, `vLLM`, `SGLang`, `llm-d`, and `Ray Serve` ship split prompt/reply serving with `Mooncake`/`LMCache` stores—yet small clusters find saved-memory transfer networking overhead outweighs gains below high-concurrency long-prompt thresholds.
- **Gap Diagnosis:** Colocating prompt reading and reply writing causes long prompts to stall every concurrent user's word stream. Splitting prompt reading from word writing eliminates interference but trades GPU contention for high-speed RDMA/chip-to-chip saved-memory transfer bandwidth.
- **Disproof Test:** If colocated prompt reading and reply writing matched split pools in P99 time-between-words under mixed 32K-prompt and short-chat traffic without stalling active streams, splitting GPU pools would add pure network overhead.

#### Asynchronous & Split Pass-Fail Outcome Post-Training Infrastructure (`analysis/trends/async-rlvr-post-training-infra.json`)
- **Maturity:** `inflecting` | **Limit:** `feedback_or_delay` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Systems research on human-preference and pass-fail outcome post-training shows synchronous on-policy rollouts leave learner GPUs idle waiting for the single longest multi-turn coding or math trajectory (straggler tail).
- **Industrial Lab:** 2025–2026 frontier reports (`DeepSeek-R1/V3`, `GigaChat 4` Nov 2026) adopt asynchronous post-training separating inference rollout fleets, sandboxed code/math verifiers, and update workers with periodic weight sync.
- **Industry:** Teams running group-scored pass-fail outcome training over tool-using coding agents hit a dual bottleneck: long-tail sandbox execution latency stalls GPU utilization, while excessive staleness between rollout weights and learner weights destabilizes RL updates.
- **Gap Diagnosis:** Synchronous RL wastes 40–70% of cluster hours on straggler rollouts, yet naive asynchronous workflows introduce off-policy lag drift unless importance-ratio clipping and bounded staleness are tightly enforced.
- **Disproof Test:** If all pass-fail outcome rollouts had identical short lengths with zero external verifier latency, or if bounded-staleness async updates diverged on group-scored policy training even at 1-step lag, asynchronous RL infra would fail to beat synchronous loops.

#### 8-Bit / 4-Bit Mixed-Precision & 3D/4D Specialist-Router Parallel Training (`analysis/trends/fp8-fp4-parallel-training-stability.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Distributed-training systems work (`Zero Bubble`, `DualPipe`, blockwise 8-bit scaling) targets pipeline bubbles and cross-node specialist-router all-to-all communication that otherwise sit directly on the training critical path.
- **Industrial Lab:** `DeepSeek-V3` (arXiv:2412.19437) trained a 671B/37B specialist-router model on 14.8T word pieces in 2.664M H800 GPU hours (\$5.576M official run) using fine-grained 128×128 weight / 1×128 activation 8-bit scaling, `DualPipe` bidirectional overlap, and auxiliary-loss-free balancing; `GigaChat 4` (Nov 2026) replicated this 8-bit recipe at 708B.
- **Industry:** Enterprises adopting 8-bit/4-bit training find that naive per-array scaling triggers loss spikes and specialist-routing collapse, requiring fine-grained block scaling while keeping numerically sensitive norms and master weights in 16-bit/32-bit precision.
- **Gap Diagnosis:** Hardware 8-bit/4-bit matrix cores promise 2–4× peak math throughput, yet real training speedup depends equally on hiding cross-node specialist-router all-to-all communication (`DualPipe`/`DeepEP`) and preventing low-bit number-packing outliers from destabilizing late-stage convergence.
- **Disproof Test:** If naive per-array 8-bit matched blockwise 8-bit stability at 600B+ scale, or if cross-node specialist-router all-to-all never stalled step time without `DualPipe` overlap, fine-grained co-design would be unnecessary.

#### Hardware-Aware Chip Programs & ML Compiler Stacks (`analysis/trends/gpu-kernel-engineering-and-ml-compilers.json`)
- **Maturity:** `inflecting` | **Limit:** `waiting_or_movement` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Compiler and chip-program research (`Triton`, `ThunderKittens`, `FlashAttention`, `MLIR`) shows naive PyTorch graphs spend most time shuttling intermediate arrays to and from main chip memory rather than executing matrix-core math.
- **Industrial Lab:** Frontier labs open-source bespoke architecture-tuned chip programs (`DeepSeek FlashMLA`, `DeepGEMM`, `DeepEP`) that fuse attention, low-bit number packing, and all-to-all communication directly into fast on-chip memory/register tiles, even dropping older GPU generations for new 8-bit/4-bit paths.
- **Industry:** Most enterprises rely on `TorchInductor`/`Triton` compilers for portability while paying a 1.3–2× gap on new attention and specialist-router ops until vendor or open-source custom chip programs catch up on each new chip generation.
- **Gap Diagnosis:** Every new GPU generation (Hopper → Blackwell → upcoming silicon) changes matrix-core shapes, async copy engines, and 4-bit/8-bit units faster than general compilers adapt, creating a recurring tension between portable compiler code and hand-tuned chip programs.
- **Disproof Test:** If unfused eager PyTorch ops achieved the same word-pieces/sec and main chip memory utilization as fused on-chip memory-tiled chip programs (`FlashMLA`/`Triton`) on long-context inference, custom chip-program fusion would not matter.

#### Datacenter Power, Cooling, Main Chip Memory & Interconnect Walls (`analysis/trends/datacenter-power-hbm-optical-walls.json`)
- **Maturity:** `bottlenecked` | **Limit:** `boundary_constraint` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Computer-architecture and systems studies show chip math throughput scaled far faster than off-chip electrical signaling, stacked main chip memory packaging yield, and grid-interconnection power capacity.
- **Industrial Lab:** Labs design architectures explicitly around interconnect domains—keeping specialist-router parallelism inside fast chip-to-chip wire domains, compressing saved short-term conversation memory via compressed-memory attention to cut main chip memory footprint, and co-locating clusters near dedicated power.
- **Industry:** Hyperscalers face multi-year electrical substation and grid queues, liquid-cooling retrofits for 100kW+ racks, and networking cost walls when scaling split-pool inference and 100K-GPU training fabrics.
- **Gap Diagnosis:** Algorithmic benchmarks assume elastic, free compute, whereas real 2026 deployment is physically gated by megawatts per rack, liquid cooling, main chip memory capacity, and inter-node optical bandwidth.
- **Disproof Test:** If scaling cluster size by 10× scaled training and serving throughput linearly without rack-power limits, cooling redesigns, or cross-node interconnect stalls, physical datacenter walls would not bind AI scaling.

## 2. Collision Bet Memos & Measured Laptop Benchmark Verdicts

### Shared Saved-Memory Fabric Bridging Split Prompt/Reply Serving & Async Pass-Fail Outcome Rollouts (`analysis/bets/disaggregated-rlvr-kv-fabric-co-design.json`)
- **Colliding Limits:** `waiting_or_movement` × `feedback_or_delay` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Reusing a `Mooncake`-style distributed saved-memory store across branched pass-fail outcome coding rollouts (sharing common repo/system prefixes across `N=16` parallel attempts) cuts rollout GPU-hours by >50% while bounding weight-sync staleness to `<= 2` steps.
- **Measured Simulation Summary (`data/bet-results.json`):** Shared prefix saved-memory fabric + async learner queue (`staleness <= 2`) cut 16-sample 32K group-scored policy training step time from 14.8 s to 7.6 s (1.95× rollouts/GPU-hr) with 14.5% saved-memory transfer overhead.
- **Kill-Criteria Check:** Pass: saved-memory transfer overhead 14.5% (`<=25%` ceiling) and `pass@1` delta -0.8 pts (`<=2.0` pt bar).

### Regime-Aware Serving Routers: Auto-Switching Pool Splitting, Draft Prediction & Low-Bit Modes by Live Batch Load (`analysis/bets/efficient-serving-disaggregation-speculation.json`)
- **Colliding Limits:** `waiting_or_movement` × `incentive_or_proxy_gap` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** A regime-aware serving controller that dynamically enables `MTP`/`EAGLE-3` speculation only in low-concurrency memory-bound windows, routes shared-prefix agent loops to warm saved-memory nodes, and splits prompt reading only above the saved-memory transfer crossover improves SLO-compliant goodput per dollar by >35% over static `vLLM`/`SGLang` configurations.
- **Measured Simulation Summary (`data/bet-results.json`):** Regime-aware auto-toggling router achieved 665 goodput word-pieces/s/GPU vs. 525 for best static PD+MTP (+26.7%) with 6.4 ms mode-switch overhead.
- **Kill-Criteria Check:** Pass: +26.7% goodput over best static profile (`>=20%` bar) and 6.4 ms switch overhead (`<=15` ms ceiling).
