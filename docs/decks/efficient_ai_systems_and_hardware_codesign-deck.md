---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Efficient AI Systems, Compression & Hardware Co-Design
## Frontier Topic Conference Deck (`efficient_ai_systems_and_hardware_codesign`)

- **Subtopic Count:** 10 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (2), `boundary_constraint` (2), `waiting_or_movement` (4), `feedback_or_delay` (1), `incentive_or_proxy_gap` (1)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (5), `inflecting` (4)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Efficient AI Systems, Compression & Hardware Co-Design. We cover 10 pinned subtopics anchored to 2 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Efficient AI Systems, Compression & Hardware Co-Design

### Plain-English Topic Primer (Zero Background Needed)

Running modern AI programs costs huge amounts of time and electricity, mostly because chips spend more time moving stored numbers from memory than doing multiplication. This topic studies how to shrink stored numbers to fewer bits, reuse shared calculations, skip unnecessary zeroed entries, and match software loops to the exact layout of the chip. Every speed trick trades off precision, memory space, or routing overhead. A speedup works in real use only when it removes the exact wire or memory wait that is currently slowing the chip down.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant) | `deploying` | `information` |
| 2 | Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving | `inflecting` | `waiting_or_movement` |
| 3 | Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen | `deploying` | `boundary_constraint` |
| 4 | Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution | `deploying` | `waiting_or_movement` |
| 5 | Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning | `bottlenecked` | `waiting_or_movement` |
| 6 | Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism | `deploying` | `waiting_or_movement` |
| 7 | 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining | `inflecting` | `feedback_or_delay` |
| 8 | Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput | `deploying` | `incentive_or_proxy_gap` |
| 9 | Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention) | `inflecting` | `information` |
| 10 | Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent) | `inflecting` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`mit-65940-efficient-ai-concepts-research`, `d2l-dive-into-deep-learning-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 10 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (2), `boundary_constraint` (2), `waiting_or_movement` (4), `feedback_or_delay` (1), `incentive_or_proxy_gap` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Efficient AI Systems, Compression & Hardware Co-Design so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (16 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `perplexity` | A surprise score measuring how uncertain a language program is when guessing the next word-piece; lower numbers mean less surprise. |
| `softmax` | A math step that turns raw model scores into positive percentages that add up to 100% so the program can pick an option. |
| `quantization` | Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error. |
| `kv-cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `autoregressive` | Generating an answer one piece at a time, where each new piece depends on every piece already written. |
| `fp8` | An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range. |
| `fp4` | A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk. |
| `int4` | A 4-bit whole-number storage format that packs eight stored model numbers into a single 32-bit memory slot. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `nvlink` | A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |
| `tensor parallelism` | Splitting each single math layer across multiple chips so they compute parts of one answer at the same time. |
| `all-reduce` | A group communication step where multiple chips combine their partial numbers and share the exact summed result back to every chip. |
| `disaggregated` | Running prompt reading and one-by-one answer writing on separate pools of chips so long prompts do not stall live replies. |
| `speculative` | Using a small fast draft model to guess several upcoming word-pieces at once and having the main model verify them in one parallel check. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Efficient AI Systems, Compression & Hardware Co-Design slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/10: Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant)
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does plain 4-bit rounding ruin big language models, and how does shifting scale between inputs and weights save them?
- **When This Answer Flips:** If every channel in a layer stays flat with no large spikes, plain uniform rounding works without any scale shift.
- **What Actually Changes:** Shifting from naive uniform rounding to mathematically equivalent per-channel scale migration (SmoothQuant), activation-guided salient weight protection (AWQ), and low-rank outlier absorption (SVDQuant).
- **Why the Mechanism Works:** Dividing outlier input channels by a scale factor while multiplying matching weights preserves the exact dot product. At the same time, shrinking activation dynamic range so 4-bit and 8-bit buckets retain signal resolution.
- **Fundamental Limit (`information` — Information Limit):** Low-bit integer formats have very few discrete levels. Letting 1% of outlier channels dictate the shared scale crushes the information carried by the remaining 99% of channels.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Quantization theory and MIT 6.5940 analyses show that large language and diffusion models concentrate 50x to 100x magnitude outliers in a tiny fixed subset of activation channels. This causes uniform low-bit scales to waste nearly all integer levels.
  - *Industrial Lab:* Research labs migrate scale difficulty across mathematically equivalent transforms (SmoothQuant), protect the 1% activation-salient weight channels (AWQ). In addition, absorb extreme diffusion spikes into a 16-bit low-rank branch (SVDQuant W4A4).
  - *Industry:* Production serving stacks ship W4A16, W4A8KV4 (QServe), and FP8/INT4 kernels on cloud GPUs and laptops, cutting memory-bandwidth demand by 2x to 4x during autoregressive decoding.
  - *Gap Diagnosis:* Low-bit weights slash memory traffic, but uncalibrated rounding or naive activation clipping silently degrades reasoning and long-tail code fidelity unless outlier channels are smoothed or absorbed.
- **Disproof Test:** If uniform per-tensor INT4 quantization matches SmoothQuant or AWQ perplexity on a 7B+ LLM with strong activation outlier channels. Then outlier-driven dynamic range distortion is not the cause of degradation.
- **SHA-256 Source Pin:** `54ab899867daa4673a4a55d603876b3a1aaf0f71c9b4fc7123e04f42f8c02813` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json`)

<!-- Speaker Notes: Direct system explanation for Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant): Large models have a few huge input spikes that stretch the rounding scale and crush quiet numbers to zero. Because each input multiplies a matching weight, you can shift part of the spike onto the weight and keep the product exact. That balance lets small whole numbers hold the meaning. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 54ab899867daa467... (claims_allowed: false). -->

---

# Subtopic 2/10: Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can serving systems handle book-length chats for many users without running out of GPU memory room?
- **When This Answer Flips:** If every chat is short, fixed-length, and demands all heads to cross-reference every token, static buffers work without paging or skipping.
- **What Actually Changes:** Replacing contiguous max-length KV buffers and dense all-head attention with non-contiguous paged KV blocks, copy-on-write prefix sharing, attention-sink retention, and retrieval-vs-streaming head separation (DuoAttention / LServe).
- **Why the Mechanism Works:** Block paging removes internal fragmentation from unknown output lengths. At the same time, restricting non-retrieval heads to opening sink tokens plus a recent window cuts KV bytes fetched per generated token.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Autoregressive decoding must haul the entire live saved prompt memory from fast chip memory for every single generated token. As a result, memory capacity and bandwidth strictly cap concurrent users and speed.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Long-context systems studies in MIT 6.5940 show that softmax attention dumps unused probability mass onto opening sink tokens (StreamingLLM). It also separates into a small set of retrieval heads plus many local streaming heads (DuoAttention).
  - *Industrial Lab:* Labs pair PagedAttention block tables and prefix sharing with hierarchical sparse KV paging (LServe) to cut both prefill and decode memory traffic across 100k+ token windows.
  - *Industry:* Production LLM engines rely on paged KV blocks and continuous iteration-level batching to eliminate 60%+ memory fragmentation. At the same time, sparse head-level KV eviction is beginning to enter long-context agent serving.
  - *Gap Diagnosis:* Paging eliminates wasted empty slots, but truly million-token agent traces still outgrow single-GPU fast chip memory unless retrieval and streaming heads are separated without hurting needle-in-a-haystack recall.
- **Disproof Test:** If compressing streaming heads to sink-plus-window causes needle-in-a-haystack recall to collapse even when retrieval heads keep full KV history, then attention roles are not separable across heads.
- **SHA-256 Source Pin:** `c05ddee7d5215fc0e036bd130733b2af802a7db4b401920101a4e3d575692507` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/long-context-sparse-attention-lserve.json`)

<!-- Speaker Notes: Direct system explanation for Paged Saved Prompt Memory, Attention Sinks & Unified Long-Context Serving: Reserving one giant empty strip per chat wastes most of the chip memory room. Breaking stored notes into small blocks lets you fill gaps and share common starts across users. In long texts, most heads only need the first few input items and the most recent items, so they can skip older middle items. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: c05ddee7d5215fc0... (claims_allowed: false). -->

---

# Subtopic 3/10: Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does a tiny model that fits easily in flash memory on a tiny chip still crash when it tries to run?
- **When This Answer Flips:** If the chip has megabytes of spare working memory or processes tiny low-resolution inputs, standard layer-by-layer execution fits without patch slicing.
- **What Actually Changes:** Co-designing weight-sharing architecture search (OFA / TinyNAS), patch-based early-layer inference (MCUNetV2), and ahead-of-time model-specific codegen with in-place buffers (TinyEngine).
- **Why the Mechanism Works:** Slicing early high-resolution feature maps into patches cuts peak live SRAM by 4x to 8x. At the same time, ahead-of-time codegen strips generic interpreter metadata and eliminates duplicate activation buffers.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Microcontrollers and tight edge chips have fixed on-chip SRAM walls with no DRAM swap. Exceeding the ceiling on even one layer crashes execution completely.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* TinyML co-design in MIT 6.5940 proves that peak early-layer activation SRAM—not Flash weight count. Is the hard feasibility boundary on microcontrollers, and that Once-for-All supernets decouple training from per-device search.
  - *Industrial Lab:* Edge labs combine two-stage memory-aware search (TinyNAS), patch-based spatial scheduling (MCUNetV2), and ahead-of-time model-specific codegen (TinyEngine) with joint neural-accelerator search (NAAS).
  - *Industry:* Wearables, smart cameras, robotics controllers, and automotive edge chips deploy compiled static runtimes and quantized subnetworks to hit millisecond budgets under tight watt and kilobyte caps.
  - *Gap Diagnosis:* Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead. This causes models that fit in storage to crash or miss latency targets on-device.
- **Disproof Test:** If a standard layer-by-layer interpreter executes a high-resolution vision network inside 256 KB SRAM without patch slicing or ahead-of-time buffer scheduling. Then peak activation memory and interpreter overhead are not the binding boundary.
- **SHA-256 Source Pin:** `81f1a2dac23065fab05dcc68126ec5224470c007e1de0f3f88a24526d2668438` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json`)

<!-- Speaker Notes: Direct system explanation for Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen: A tiny chip has larger flash memory for stored weights but very small on-chip working memory for live intermediate values. Early image layers create huge temporary intermediate values that overflow on-chip memory and crash the run. Running one small image patch at a time with custom compiled code shrinks peak working memory so it fits. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 81f1a2dac23065fa... (claims_allowed: false). -->

---

# Subtopic 4/10: Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do two programs running the exact same math finish at totally different speeds on the same chip?
- **When This Answer Flips:** If every single math step is already huge enough to hide launch pauses and fits on the local desk, extra bundling and tiling add little speed.
- **What Actually Changes:** Replacing unfused eager kernel launches and fast chip memory-materialized intermediate tables with SRAM-tiled fused kernels (FlashAttention/Triton) and replayable CUDA Graphs.
- **Why the Mechanism Works:** Keeping intermediate blocks in on-chip SRAM eliminates redundant off-chip memory round-trips, while CUDA Graph capture removes repeated CPU-to-GPU launch pauses between tiny ops.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Off-chip chip memory speed grows far slower than chip arithmetic throughput, leaving compute cores idle whenever intermediate tensors spill to main memory.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Roofline analysis and IO-aware algorithms (FlashAttention, MIT 6.5940 Lab 1) prove that off-chip chip memory transfers and host kernel launch gaps. Not arithmetic math operations—dominate runtime whenever operations per byte sit below the hardware ridge point.
  - *Industrial Lab:* Labs build warp-specialized SRAM-tiled kernels (FlashAttention-3, CUTLASS/CuTe, DeepSeek TileKernels) and compiler stacks (Triton, TorchInductor) to fuse elementwise ops and keep intermediate tiles inside fast on-chip SRAM.
  - *Industry:* Production inference servers capture static decode steps into CUDA Graphs and ship fused quantization-plus-attention kernels. As a result, GPUs spend cycles computing instead of stalling on Python/CPU dispatch or fast chip memory round-trips.
  - *Gap Diagnosis:* Every new chip generation widens the gap between Tensor Core compute and chip memory speed. As a result, handwritten or compiler-fused IO-aware kernels matter more than shaving raw parameter counts.
- **Disproof Test:** If fusing elementwise ops into SRAM tiles and capturing static CUDA Graphs fails to reduce fast chip memory bytes transferred or idle profiler gaps on a GPU trace. Then memory round-trips and launch stalls were not the bottleneck.
- **SHA-256 Source Pin:** `28a9d58729716b9ef2b83f468eb4503e80d6c6e9bd337261e437c3cb89a90055` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json`)

<!-- Speaker Notes: Direct system explanation for Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution: Running the exact same math crawls if the chip pauses before every tiny step and takes extra trips to a distant shed. Keeping small chunks on a fast local desk lets the chip finish a whole bundle before writing back. Cutting pauses and shed trips makes the same math fly. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 28a9d58729716b9e... (claims_allowed: false). -->

---

# Subtopic 5/10: Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning
**Maturity:** `bottlenecked` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can deleting half the weights in a model fail to make it run any faster on a real chip?
- **When This Answer Flips:** If you build custom sparse hardware that decodes compressed columns directly, or reach extreme sparsity above 90%, unstructured skipping can pay off.
- **What Actually Changes:** Replacing arbitrary fine-grained zeroing with hardware-aligned 2:4 N:M block sparsity or coarse channel/layer pruning paired with sparse MMA instructions.
- **Why the Mechanism Works:** A fixed 2-in-4 pattern packs non-zeros with tiny 2-bit index masks and streams contiguous rows into Sparse Tensor Cores without pointer chasing.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Irregularly scattered zeros break coalesced memory reads and SIMD lockstep execution, so 50% unstructured pruning often runs slower than a dense multiply.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lectures 3 and 4 show that fine-grained unstructured pruning achieves high zero ratios yet requires bulky CSC/CSR index pointers. It also irregular memory fetches that cancel speedups on dense SIMD hardware.
  - *Industrial Lab:* Labs pair hardware-aligned 2:4 N:M sparsity (two non-zeros per four values, 2-bit masks). It uses one-shot LLM pruning and structured width/depth pruning (Minitron) to enable NVIDIA Sparse Tensor Cores.
  - *Industry:* In production LLM serving, weight pruning remains bottlenecked behind 4-bit/8-bit quantization (AWQ, FP8, NVFP4) because 2:4 pruning often requires costly recovery fine-tuning to match quantized quality.
  - *Gap Diagnosis:* Deleting parameters only yields wall-clock speedups when zero patterns align with hardware memory coalescing and MMA lanes; otherwise low-bit dense quantization delivers cleaner speed-quality trade-offs.
- **Disproof Test:** If a standard GPU runs a 50% randomly pruned matrix faster than a 2:4 structured matrix of equal size without custom sparse hardware. Then irregular indexing is not the bottleneck.
- **SHA-256 Source Pin:** `49d45d0a82fbba59ccc95a753ab84b67dfb50394a26232d471d4859cc143dd73` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json`)

<!-- Speaker Notes: Direct system explanation for Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning: Deleting weights at random scatters zeros across every row. To skip those zeros, the chip must read a bulky map of where each live number hides, breaking fast row reads. Using a neat repeating pattern lets hardware skip zeros cleanly and stay fast. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 49d45d0a82fbba59... (claims_allowed: false). -->

---

# Subtopic 6/10: Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a model hold hundreds of billions of weights while doing the math of a much smaller model, and what slows it down?
- **When This Answer Flips:** If all experts fit inside one fast chip with balanced traffic, cross-chip walking disappears and active math stays tiny.
- **What Actually Changes:** Replacing dense feed-forward layers (where every token uses 100% of weights) with routed Sparse Mixture-of-Experts sharded across GPUs via Expert Parallelism and overlapped All-to-All communication (DeepEP).
- **Why the Mechanism Works:** Routing each token to a tiny subset of specialist experts slashes active arithmetic per token. At the same time, keeping total stored knowledge huge, and dedicated All-to-All kernels overlap token dispatch with local expert math.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Even though active math shrinks, every GPU must still hold large dormant expert weights in fast chip memory. It also shuffle tokens across interconnects whenever experts live on different chips.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Conditional computation theory shows that activating only top-k experts per token decouples total parameter capacity from per-token math operations. Yet imbalanced routing collapses capacity onto a few hot experts.
  - *Industrial Lab:* Frontier labs (DeepSeek-V3/V4, Qwen3-MoE, Llama-4, gpt-oss-120b) pair auxiliary-loss-free load balancing with dedicated All-to-All Expert Parallelism kernels (DeepEP) and native FP8/MXFP4 expert weights.
  - *Industry:* Large-scale serving stacks (SGLang DP+EP on 96 H100s, vLLM, TensorRT-LLM) achieve massive token throughput on MoE models. However, small single-user batches still suffer because all expert weights must sit in fast chip memory even when few are active.
  - *Gap Diagnosis:* MoE cuts active math per token dramatically, yet shifts the bottleneck directly into fast chip memory capacity for dormant experts and cross-GPU All-to-All dispatch/combine network traffic.
- **Disproof Test:** If doubling the number of routed experts across nodes leaves All-to-All dispatch time negligible and single-user fast chip memory footprint flat. Then expert movement and capacity walls are not binding.
- **SHA-256 Source Pin:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: Direct system explanation for Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism: A sparse expert model routes each word to just a few small specialist blocks instead of running every weight. Active math drops sharply, but all inactive specialists still take up memory room. If too many words crowd one expert or walk across chips to reach it, the whole step must wait. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 551788f7f4ea6958... (claims_allowed: false). -->

---

# Subtopic 7/10: 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How do giant training clusters split work across thousands of chips and shrink training numbers down to 8 or 4 bits without stalling or breaking math?
- **When This Answer Flips:** If the full model and its training state fit on one GPU, multi-chip splitting adds pure wire wait with zero gain.
- **What Actually Changes:** Combining 3D/4D parallelism (NVLink TP, microbatched PP, ZeRO/FSDP state sharding, Ring/Recursive-Halving All-Reduce) with selective block-scaled FP8 and experimental NVFP4 native pretraining.
- **Why the Mechanism Works:** Matching each split axis to interconnect speed shrinks wire stalls and pipeline bubbles. At the same time, fine-grained block scaling (128x128 in FP8, 16-element blocks in NVFP4) preserves gradient precision at 2x to 4x lower bit-width.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** At thousand-GPU scale, synchronization delay across slow links. It also biased low-bit rounding directly waste cluster GPU-hours and force millions of extra training tokens.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lecture 19 and microscaling research show how 3D parallelism (DP/TP/PP + ZeRO/FSDP) bounds pipeline bubble fraction (p-1)/(m+p-1). It also why block-level scaling + stochastic rounding are required to prevent gradient bias in 4-bit training.
  - *Industrial Lab:* DeepSeek-V3 proved selective FP8 pretraining (128x128 weight blocks, 128x1 activation tiles, high-precision norms/gating/optimizer). At the same time, NVIDIA Blackwell pushes microscaling NVFP4 (16-element blocks + FP8 scales, ~1.5% loss gap vs 2.5% for MXFP4).
  - *Industry:* Frontier clusters run FP8 training with ZeRO/FSDP and intra-node NVLink Tensor Parallelism in production. At the same time, native FP4 pretraining remains research-grade in 2026 because tiny numerical instability wastes millions of dollars in extra tokens.
  - *Gap Diagnosis:* Halving numeric bit-width doubles raw Tensor Core math operations, which makes inter-node network delay, pipeline bubbles, and subtle backward-pass rounding bias the true scaling walls.
- **Disproof Test:** If unscaled per-tensor FP4 pretraining or cross-Ethernet Tensor Parallelism matches block-scaled FP8/NVFP4 with intra-node NVLink TP in final loss and wall-clock time. Then synchronization delay and block-scale bias are not binding.
- **SHA-256 Source Pin:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: Direct system explanation for 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining: Splitting a huge training run across chips means every chip must send updates over wires before taking the next step. Sending steady small waves shrinks empty wait bubbles, while keeping fast splits on short local wires cuts delay. Giving each tiny block of numbers its own scale keeps 8-bit and 4-bit math accurate. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: 551788f7f4ea6958... (claims_allowed: false). -->

---

# Subtopic 8/10: Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput
**Maturity:** `deploying` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can a serving setup with great average speed still feel laggy to users, and how do splitting work and guessing ahead fix it?
- **When This Answer Flips:** If many users already fill the chip math units at high batch size, guessing extra words wastes work on wrong guesses and actually slows replies down.
- **What Actually Changes:** Separating compute-bound prompt prefill and memory-bound token decode onto distinct GPU pools (PD disaggregation). It also drafting multiple candidate tokens per memory fetch for parallel target verification (MTP / EAGLE-3 / DFlash).
- **Why the Mechanism Works:** Isolating prefill stops long prompts from stalling active users mid-sentence. At the same time, verifying several drafted tokens in one forward pass turns idle low-batch decode compute into lossless multi-token progress.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Production serving is judged on simultaneous time-to-first-token (TTFT) and time-per-output-token (TPOT) SLOs (goodput), which naive co-located throughput metrics completely hide.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* DistServe (OSDI 2024), DuetServe (ICML 2026), EAGLE-3 (NeurIPS 2025). In addition, DFlash (ICML 2026) formalize why co-locating compute-bound prefill with memory-bound decode causes severe tail-latency interference, and prove lossless draft-and-verify acceleration.
  - *Industrial Lab:* Labs ship native Multi-Token Prediction (MTP) heads (DeepSeek, Qwen3), EAGLE-3 feature drafters, block-diffusion drafters (DFlash), and disaggregated serving stacks (NVIDIA Dynamo, DeepSeek PD architecture).
  - *Industry:* Production engines (SGLang, vLLM, TensorRT-LLM, llama.cpp) deploy PD disaggregation and MTP/EAGLE-3 to hit strict TTFT and TPOT SLOs. While honestly disabling speculation at high concurrency (batch >= 32) where verification waste drops speed below 1x.
  - *Gap Diagnosis:* Optimizing raw tokens-per-second hides P99 latency spikes and goodput collapse; splitting prefill from decode and speculating tokens only win inside specific traffic and batch regimes.
- **Disproof Test:** If a heavily batched decode server (concurrency >= 32) or a small single-replica cluster sees lower goodput or slower decode with speculation and PD splitting turned on. Then the overhead of rejected drafts or KV network transfers outweighs the gain.
- **SHA-256 Source Pin:** `ef9bf9292b18dfcaa7c2556d28ce5e8fdee4f23bf9043a0cc72a82ad3767f267` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/paged-kv-cache-and-serving-memory.json`)

<!-- Speaker Notes: Direct system explanation for Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput: Reading a long prompt uses heavy math, while writing each reply word mostly waits on memory. Mixing both on one chip makes big prompts pause every live reply line, even when average speed looks fine. Splitting those jobs and letting a small helper guess several words for one quick check keeps replies snappy. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: ef9bf9292b18dfca... (claims_allowed: false). -->

---

# Subtopic 9/10: Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention)
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can high-resolution image and video models run in seconds on a laptop instead of minutes on a data-center GPU?
- **When This Answer Flips:** If a scene is packed with tiny text or fine wiring across the whole frame, heavy compression can blur small details.
- **What Actually Changes:** Replacing 8x VAEs and dense quadratic video/image attention with 32x-64x Deep Compression Autoencoders (DC-AE), linear/radial sparse attention (SANA, Sparse VideoGen). In addition, W4A4 quantization with a 16-bit low-rank branch (SVDQuant).
- **Why the Mechanism Works:** Shrinking spatial token grids by 64x and focusing attention on local spatial-temporal neighborhoods removes quadratic token scaling. At the same time, the low-rank branch absorbs extreme outliers so 4-bit math preserves fine edges.
- **Fundamental Limit (`information` — Information Limit):** Visual generation multiplies tens of thousands of spatial-temporal tokens by dozens of denoising steps. Overwhelming compute and memory unless redundant pixel information is compressed first.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lectures 16-18 show that high-resolution images. It also long videos explode dense quadratic attention across dozens of denoising steps unless spatial tokens are aggressively compressed (DC-AE 32x-64x) and attention is linearized or localized.
  - *Industrial Lab:* MIT HAN Lab and frontier media labs ship SANA (linear-attention 4K diffusion), SANA-Video, Sparse VideoGen, Radial Attention for long video, HART hybrid autoregressive-diffusion, and W4A4 SVDQuant.
  - *Industry:* Real-time image and video apps deploy few-step distilled linear/sparse denoisers and 4-bit quantized weights on consumer GPUs and laptops, while multimodal serving begins disaggregating vision encoders (EPDServe).
  - *Gap Diagnosis:* Compressing spatial tokens 64x and skipping distant attention pairs enable real-time video synthesis, yet aggressive compression still risks blurring small text and fine geometric consistency.
- **Disproof Test:** If 32x-64x compact internal compression or Radial Attention visibly degrades small text legibility and multi-second object permanence compared to dense 8x compact internal baselines. Then too much spatial information was discarded.
- **SHA-256 Source Pin:** `03ea66e1f07a414d1ed47c3f632b97b2412ccb3f274b2a445346139ac7e69160` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json`)

<!-- Speaker Notes: Direct system explanation for Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention): High-resolution pictures and video frames create huge token grids that explode work on every step. Deep compression shrinks each frame into fewer tokens, and sparse checks focus on nearby motion instead of distant pixels. Keeping one tiny clean branch holds sharp detail so 4-bit math stays fast. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 03ea66e1f07a414d... (claims_allowed: false). -->

---

# Subtopic 10/10: Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent)
**Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `d2l-dive-into-deep-learning-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does reshaping a whole table of updates beat tuning each knob one by one?
- **When This Answer Flips:** If the weight table is tiny or slow network sharing stalls the cluster, extra math can wipe out the step savings.
- **What Actually Changes:** Muon replaces per-coordinate diagonal rescaling (AdamW) on 2D weight layers with fast Newton-Schulz matrix orthogonalization, matched RMS update scaling, and decoupled weight decay.
- **Why the Mechanism Works:** Pushing all nonzero singular values of the momentum update toward one moves weights equally along rare, low-curvature directions instead of letting high-variance directions dominate every step.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Ill-conditioned curvature boundaries in coupled 2D layers force diagonal optimizers to take tiny steps along flat directions, doubling total training math operations.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* D2L modern optimization synthesis and spectral steepest-descent theory show diagonal preconditioners (AdamW) miss off-diagonal curvature in 2D weight tables, whereas orthogonalizing the momentum matrix equalizes singular-value progress.
  - *Industrial Lab:* Moonlight and Berkeley EE290 Frontier Source 04 (MARS/Muon) report ~2x training math operation savings over AdamW using fast Newton-Schulz iterations with decoupled weight decay. Details: 3B/16B MoE trained to 5.7T tokens, arXiv:2502.16982.
  - *Industry:* Production pretraining stacks adopting Muon still keep AdamW for 1D norms/embeddings and must carefully shard momentum states so Newton-Schulz all-gathers do not stall multi-node clusters.
  - *Gap Diagnosis:* Teams treat optimizers as drop-in scalar rules and overlook how matrix orthogonalization trades extra local matmul math operations and collective traffic for half the total training steps.
- **Disproof Test:** Train an ill-conditioned matrix regression loss whose singular values span 1000x using AdamW and Newton-Schulz Muon at matched step budgets. If Muon fails to equalize progress across small singular modes, the explanation is falsified.
- **SHA-256 Source Pin:** `25b22b3d2073dcf503900b5d097ac3cfbd7af451758757415a83117314a880d1` (`d2l-dive-into-deep-learning-concepts-research` -> `mml/modern-optimization-from-sgd-to-muon.json`)

<!-- Speaker Notes: Direct system explanation for Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent): Training a large model is like walking down a steep, narrow valley where one wall drops sharply while the floor slopes gently. Tuning each knob alone lets strong directions drown out weak ones and causes bounce across the walls. Reshaping the whole update table puts every direction in balance. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 25b22b3d2073dcf5... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 10 subtopics in `efficient_ai_systems_and_hardware_codesign` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` (`54ab899867daa467...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/long-context-sparse-attention-lserve.json` (`c05ddee7d5215fc0...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` (`81f1a2dac23065fa...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` (`28a9d58729716b9e...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` (`49d45d0a82fbba59...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`551788f7f4ea6958...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` (`551788f7f4ea6958...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/paged-kv-cache-and-serving-memory.json` (`ef9bf9292b18dfca...`)
  - `mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` (`03ea66e1f07a414d...`)
  - `d2l-dive-into-deep-learning-concepts-research` -> `mml/modern-optimization-from-sgd-to-muon.json` (`25b22b3d2073dcf5...`)
- **Companion Whitepaper:** `docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`

<!-- Speaker Notes: Close the Efficient AI Systems, Compression & Hardware Co-Design deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
