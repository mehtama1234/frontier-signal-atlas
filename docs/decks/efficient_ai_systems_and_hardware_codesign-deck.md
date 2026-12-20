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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Efficient AI Systems, Compression & Hardware Co-Design. We cover 10 pinned subtopics anchored to 2 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Efficient AI Systems, Compression & Hardware Co-Design

In everyday terms, **Efficient AI Systems, Compression & Hardware Co-Design** asks where real systems hit hard physical, data, time, or rule walls across **10 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant) | `deploying` | `information` |
| 2 | Paged KV-Cache, Attention Sinks & Unified Long-Context Serving | `inflecting` | `waiting_or_movement` |
| 3 | Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen | `deploying` | `boundary_constraint` |
| 4 | Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution | `deploying` | `waiting_or_movement` |
| 5 | Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning | `bottlenecked` | `waiting_or_movement` |
| 6 | Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism | `deploying` | `waiting_or_movement` |
| 7 | 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining | `inflecting` | `feedback_or_delay` |
| 8 | Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput | `deploying` | `incentive_or_proxy_gap` |
| 9 | Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention) | `inflecting` | `information` |
| 10 | Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent) | `inflecting` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`mit-65940-efficient-ai-concepts-research`, `d2l-dive-into-deep-learning-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 10 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (2), `boundary_constraint` (2), `waiting_or_movement` (4), `feedback_or_delay` (1), `incentive_or_proxy_gap` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Efficient AI Systems, Compression & Hardware Co-Design in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/10: Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant)
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does plain 4-bit rounding ruin big language models, and how does shifting scale between inputs and weights save them?
- **Why It Is Hard:** If every channel in a layer stays flat with no large spikes, plain uniform rounding works without any scale shift.
- **Why the Mechanism Works:** Dividing outlier input channels by a scale factor while multiplying matching weights preserves the exact dot product while shrinking activation dynamic range so 4-bit and 8-bit buckets retain signal resolution.
- **Fundamental Limit (`information`):** Low-bit integer formats have very few discrete levels; letting 1% of outlier channels dictate the shared scale crushes the information carried by the remaining 99% of channels.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Quantization theory and MIT 6.5940 analyses show that large language and diffusion models concentrate 50x to 100x magnitude outliers in a tiny fixed subset of activation channels, causing uniform low-bit scales to waste nearly all integer levels.
  - *Industrial Lab:* Research labs migrate scale difficulty across mathematically equivalent transforms (SmoothQuant), protect the 1% activation-salient weight channels (AWQ), and absorb extreme diffusion spikes into a 16-bit low-rank branch (SVDQuant W4A4).
  - *Industry:* Production serving stacks ship W4A16, W4A8KV4 (QServe), and FP8/INT4 kernels on cloud GPUs and laptops, cutting memory-bandwidth demand by 2x to 4x during autoregressive decoding.
  - *Gap Diagnosis:* Low-bit weights slash memory traffic, but uncalibrated rounding or naive activation clipping silently degrades reasoning and long-tail code fidelity unless outlier channels are smoothed or absorbed.
- **Disproof Test:** If uniform per-tensor INT4 quantization matches SmoothQuant or AWQ perplexity on a 7B+ LLM with strong activation outlier channels, then outlier-driven dynamic range distortion is not the cause of degradation.
- **SHA-256 Source Pin:** `54ab899867daa4673a4a55d603876b3a1aaf0f71c9b4fc7123e04f42f8c02813` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json`)

<!-- Speaker Notes: Everyday picture for Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant): Picture splitting a heavy trunk between two hikers crossing a narrow bridge: moving part of the load from the overloaded hiker onto the light hiker keeps total weight identical while letting both cross cleanly. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 54ab899867daa467... (claims_allowed: false). -->

---

# Subtopic 2/10: Paged KV-Cache, Attention Sinks & Unified Long-Context Serving
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can serving systems handle book-length chats for many users without running out of GPU memory room?
- **Why It Is Hard:** If every chat is short, fixed-length, and demands all heads to cross-reference every token, static buffers work without paging or skipping.
- **Why the Mechanism Works:** Block paging removes internal fragmentation from unknown output lengths, while restricting non-retrieval heads to opening sink tokens plus a recent window cuts KV bytes fetched per generated token.
- **Fundamental Limit (`waiting_or_movement`):** Autoregressive decoding must haul the entire live KV cache from HBM for every single generated token, so memory capacity and bandwidth strictly cap concurrent users and speed.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Long-context systems studies in MIT 6.5940 show that softmax attention dumps unused probability mass onto opening sink tokens (StreamingLLM) and separates into a small set of retrieval heads plus many local streaming heads (DuoAttention).
  - *Industrial Lab:* Labs pair PagedAttention block tables and prefix sharing with hierarchical sparse KV paging (LServe) to cut both prefill and decode memory traffic across 100k+ token windows.
  - *Industry:* Production LLM engines rely on paged KV blocks and continuous iteration-level batching to eliminate 60%+ memory fragmentation, while sparse head-level KV eviction is beginning to enter long-context agent serving.
  - *Gap Diagnosis:* Paging eliminates wasted empty slots, but truly million-token agent traces still outgrow single-GPU HBM unless retrieval and streaming heads are separated without hurting needle-in-a-haystack recall.
- **Disproof Test:** If compressing streaming heads to sink-plus-window causes needle-in-a-haystack recall to collapse even when retrieval heads keep full KV history, then attention roles are not separable across heads.
- **SHA-256 Source Pin:** `c05ddee7d5215fc0e036bd130733b2af802a7db4b401920101a4e3d575692507` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/long-context-sparse-attention-lserve.json`)

<!-- Speaker Notes: Everyday picture for Paged KV-Cache, Attention Sinks & Unified Long-Context Serving: Picture a research team reading a 1,000-page binder: two archivists keep the full binder indexed in neat loose-leaf folders, while everyone else only holds the cover page and the last two pages. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: c05ddee7d5215fc0... (claims_allowed: false). -->

---

# Subtopic 3/10: Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does a tiny model that fits easily in a chip storage shelf still crash when it tries to run?
- **Why It Is Hard:** If the chip has megabytes of spare working memory or processes tiny low-resolution inputs, standard layer-by-layer execution fits without patch slicing.
- **Why the Mechanism Works:** Slicing early high-resolution feature maps into patches cuts peak live SRAM by 4x to 8x, while ahead-of-time codegen strips generic interpreter metadata and eliminates duplicate activation buffers.
- **Fundamental Limit (`boundary_constraint`):** Microcontrollers and tight edge chips have fixed on-chip SRAM walls with no DRAM swap; exceeding the ceiling on even one layer crashes execution completely.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* TinyML co-design in MIT 6.5940 proves that peak early-layer activation SRAM—not Flash weight count—is the hard feasibility boundary on microcontrollers, and that Once-for-All supernets decouple training from per-device search.
  - *Industrial Lab:* Edge labs combine two-stage memory-aware search (TinyNAS), patch-based spatial scheduling (MCUNetV2), and ahead-of-time model-specific codegen (TinyEngine) with joint neural-accelerator search (NAAS).
  - *Industry:* Wearables, smart cameras, robotics controllers, and automotive edge chips deploy compiled static runtimes and quantized subnetworks to hit millisecond budgets under tight watt and kilobyte caps.
  - *Gap Diagnosis:* Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead, causing models that fit in storage to crash or miss latency targets on-device.
- **Disproof Test:** If a standard layer-by-layer interpreter executes a high-resolution vision network inside 256 KB SRAM without patch slicing or ahead-of-time buffer scheduling, then peak activation memory and interpreter overhead are not the binding boundary.
- **SHA-256 Source Pin:** `81f1a2dac23065fab05dcc68126ec5224470c007e1de0f3f88a24526d2668438` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json`)

<!-- Speaker Notes: Everyday picture for Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen: Picture painting a giant mural on a tiny desk by unrolling one small square patch at a time with custom stencils instead of spreading the whole canvas and a 200-page generic manual across the floor. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 81f1a2dac23065fa... (claims_allowed: false). -->

---

# Subtopic 4/10: Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do two programs running the exact same math finish at totally different speeds on the same chip?
- **Why It Is Hard:** If every single math step is already huge enough to hide launch pauses and fits on the local desk, extra bundling and tiling add little speed.
- **Why the Mechanism Works:** Keeping intermediate blocks in on-chip SRAM eliminates redundant off-chip memory round-trips, while CUDA Graph capture removes repeated CPU-to-GPU launch pauses between tiny ops.
- **Fundamental Limit (`waiting_or_movement`):** Off-chip HBM bandwidth grows far slower than chip arithmetic throughput, leaving compute cores idle whenever intermediate tensors spill to main memory.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Roofline analysis and IO-aware algorithms (FlashAttention, MIT 6.5940 Lab 1) prove that off-chip HBM transfers and host kernel launch gaps—not arithmetic FLOPs—dominate runtime whenever operations per byte sit below the hardware ridge point.
  - *Industrial Lab:* Labs build warp-specialized SRAM-tiled kernels (FlashAttention-3, CUTLASS/CuTe, DeepSeek TileKernels) and compiler stacks (Triton, TorchInductor) to fuse elementwise ops and keep intermediate tiles inside fast on-chip SRAM.
  - *Industry:* Production inference servers capture static decode steps into CUDA Graphs and ship fused quantization-plus-attention kernels so GPUs spend cycles computing instead of stalling on Python/CPU dispatch or HBM round-trips.
  - *Gap Diagnosis:* Every new chip generation widens the gap between Tensor Core compute and HBM bandwidth, so handwritten or compiler-fused IO-aware kernels matter more than shaving raw parameter counts.
- **Disproof Test:** If fusing elementwise ops into SRAM tiles and capturing static CUDA Graphs fails to reduce HBM bytes transferred or idle profiler gaps on a GPU trace, then memory round-trips and launch stalls were not the bottleneck.
- **SHA-256 Source Pin:** `28a9d58729716b9ef2b83f468eb4503e80d6c6e9bd337261e437c3cb89a90055` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json`)

<!-- Speaker Notes: Everyday picture for Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution: Picture a carpenter who stops after every single nail waiting for instructions and walks half-built chairs back to a distant shed between screws, versus keeping all parts on one workbench and following one printed blueprint. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 28a9d58729716b9e... (claims_allowed: false). -->

---

# Subtopic 5/10: Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning
**Maturity:** `bottlenecked` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can deleting half the weights in a model fail to make it run any faster on a real chip?
- **Why It Is Hard:** If you build custom sparse hardware that decodes compressed columns directly, or reach extreme sparsity above 90%, unstructured skipping can pay off.
- **Why the Mechanism Works:** A fixed 2-in-4 pattern packs non-zeros with tiny 2-bit index masks and streams contiguous rows into Sparse Tensor Cores without pointer chasing.
- **Fundamental Limit (`waiting_or_movement`):** Irregularly scattered zeros break coalesced memory reads and SIMD lockstep execution, so 50% unstructured pruning often runs slower than a dense multiply.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lectures 3 and 4 show that fine-grained unstructured pruning achieves high zero ratios yet requires bulky CSC/CSR index pointers and irregular memory fetches that cancel speedups on dense SIMD hardware.
  - *Industrial Lab:* Labs pair hardware-aligned 2:4 N:M sparsity (two non-zeros per four values, 2-bit masks) with one-shot LLM pruning and structured width/depth pruning (Minitron) to unlock NVIDIA Sparse Tensor Cores.
  - *Industry:* In production LLM serving, weight pruning remains bottlenecked behind 4-bit/8-bit quantization (AWQ, FP8, NVFP4) because 2:4 pruning often requires costly recovery fine-tuning to match quantized quality.
  - *Gap Diagnosis:* Deleting parameters only yields wall-clock speedups when zero patterns align with hardware memory coalescing and MMA lanes; otherwise low-bit dense quantization delivers cleaner speed-quality trade-offs.
- **Disproof Test:** If a standard GPU runs a 50% randomly pruned matrix faster than a 2:4 structured matrix of equal size without custom sparse hardware, then irregular indexing is not the bottleneck.
- **SHA-256 Source Pin:** `49d45d0a82fbba59ccc95a753ab84b67dfb50394a26232d471d4859cc143dd73` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json`)

<!-- Speaker Notes: Everyday picture for Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning: Picture leaving half the seats empty at random on ten buses versus canceling five full buses: random empty seats still force drivers to haul all ten heavy buses down the highway. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 49d45d0a82fbba59... (claims_allowed: false). -->

---

# Subtopic 6/10: Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a model hold hundreds of billions of weights while doing the math of a much smaller model, and what slows it down?
- **Why It Is Hard:** If all experts fit inside one fast chip with balanced traffic, cross-chip walking disappears and active math stays tiny.
- **Why the Mechanism Works:** Routing each token to a tiny subset of specialist experts slashes active arithmetic per token while keeping total stored knowledge huge, and dedicated All-to-All kernels overlap token dispatch with local expert math.
- **Fundamental Limit (`waiting_or_movement`):** Even though active math shrinks, every GPU must still hold large dormant expert weights in HBM and shuffle tokens across interconnects whenever experts live on different chips.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Conditional computation theory shows that activating only top-k experts per token decouples total parameter capacity from per-token FLOPs, yet imbalanced routing collapses capacity onto a few hot experts.
  - *Industrial Lab:* Frontier labs (DeepSeek-V3/V4, Qwen3-MoE, Llama-4, gpt-oss-120b) pair auxiliary-loss-free load balancing with dedicated All-to-All Expert Parallelism kernels (DeepEP) and native FP8/MXFP4 expert weights.
  - *Industry:* Large-scale serving stacks (SGLang DP+EP on 96 H100s, vLLM, TensorRT-LLM) achieve massive token throughput on MoE models, but small single-user batches still suffer because all expert weights must sit in HBM even when few are active.
  - *Gap Diagnosis:* MoE cuts active math per token dramatically, yet shifts the bottleneck directly into HBM capacity for dormant experts and cross-GPU All-to-All dispatch/combine network traffic.
- **Disproof Test:** If doubling the number of routed experts across nodes leaves All-to-All dispatch time negligible and single-user HBM footprint flat, then expert movement and capacity walls are not binding.
- **SHA-256 Source Pin:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: Everyday picture for Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism: Picture a giant clinic with sixty specialist doctors where each patient only sees two doctors: each visit is fast, unless everyone lines up at one overloaded doctor or wastes twenty minutes walking between buildings. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 551788f7f4ea6958... (claims_allowed: false). -->

---

# Subtopic 7/10: 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How do giant training clusters split work across thousands of chips and shrink training numbers down to 8 or 4 bits without stalling or breaking math?
- **Why It Is Hard:** If the full model and its training state fit on one GPU, multi-chip splitting adds pure wire wait with zero gain.
- **Why the Mechanism Works:** Matching each split axis to interconnect speed shrinks wire stalls and pipeline bubbles, while fine-grained block scaling (128x128 in FP8, 16-element blocks in NVFP4) preserves gradient precision at 2x to 4x lower bit-width.
- **Fundamental Limit (`feedback_or_delay`):** At thousand-GPU scale, synchronization delay across slow links and biased low-bit rounding directly waste cluster GPU-hours and force millions of extra training tokens.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lecture 19 and microscaling research show how 3D parallelism (DP/TP/PP + ZeRO/FSDP) bounds pipeline bubble fraction (p-1)/(m+p-1) and why block-level scaling + stochastic rounding are required to prevent gradient bias in 4-bit training.
  - *Industrial Lab:* DeepSeek-V3 proved selective FP8 pretraining (128x128 weight blocks, 128x1 activation tiles, high-precision norms/gating/optimizer), while NVIDIA Blackwell pushes microscaling NVFP4 (16-element blocks + FP8 scales, ~1.5% loss gap vs 2.5% for MXFP4).
  - *Industry:* Frontier clusters run FP8 training with ZeRO/FSDP and intra-node NVLink Tensor Parallelism in production, while native FP4 pretraining remains research-grade in 2026 because tiny numerical instability wastes millions of dollars in extra tokens.
  - *Gap Diagnosis:* Halving numeric bit-width doubles raw Tensor Core FLOPs, which makes inter-node network delay, pipeline bubbles, and subtle backward-pass rounding bias the true scaling walls.
- **Disproof Test:** If unscaled per-tensor FP4 pretraining or cross-Ethernet Tensor Parallelism matches block-scaled FP8/NVFP4 with intra-node NVLink TP in final loss and wall-clock time, then synchronization delay and block-scale bias are not binding.
- **SHA-256 Source Pin:** `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json`)

<!-- Speaker Notes: Everyday picture for 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining: Picture an assembly line across two buildings where workers at the same table pass parts every second, shipments across the street move in steady crates, and every ruler is checked so tiny rounding slips never pile up across a million parts. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 551788f7f4ea6958... (claims_allowed: false). -->

---

# Subtopic 8/10: Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput
**Maturity:** `deploying` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can a serving setup with great average speed still feel laggy to users, and how do splitting work and guessing ahead fix it?
- **Why It Is Hard:** If many users already fill the chip math units at high batch size, guessing extra words wastes work on wrong guesses and actually slows replies down.
- **Why the Mechanism Works:** Isolating prefill stops long prompts from stalling active users mid-sentence, while verifying several drafted tokens in one forward pass turns idle low-batch decode compute into lossless multi-token progress.
- **Fundamental Limit (`incentive_or_proxy_gap`):** Production serving is judged on simultaneous time-to-first-token (TTFT) and time-per-output-token (TPOT) SLOs (goodput), which naive co-located throughput metrics completely hide.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* DistServe (OSDI 2024), DuetServe (ICML 2026), EAGLE-3 (NeurIPS 2025), and DFlash (ICML 2026) formalize why co-locating compute-bound prefill with memory-bound decode causes severe tail-latency interference, and prove lossless draft-and-verify acceleration.
  - *Industrial Lab:* Labs ship native Multi-Token Prediction (MTP) heads (DeepSeek, Qwen3), EAGLE-3 feature drafters, block-diffusion drafters (DFlash), and disaggregated serving stacks (NVIDIA Dynamo, DeepSeek PD architecture).
  - *Industry:* Production engines (SGLang, vLLM, TensorRT-LLM, llama.cpp) deploy PD disaggregation and MTP/EAGLE-3 to hit strict TTFT and TPOT SLOs—while honestly disabling speculation at high concurrency (batch >= 32) where verification waste drops speed below 1x.
  - *Gap Diagnosis:* Optimizing raw tokens-per-second hides P99 latency spikes and goodput collapse; splitting prefill from decode and speculating tokens only win inside specific traffic and batch regimes.
- **Disproof Test:** If a heavily batched decode server (concurrency >= 32) or a small single-replica cluster sees lower goodput or slower decode with speculation and PD splitting turned on, then the overhead of rejected drafts or KV network transfers outweighs the gain.
- **SHA-256 Source Pin:** `ef9bf9292b18dfcaa7c2556d28ce5e8fdee4f23bf9043a0cc72a82ad3767f267` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/paged-kv-cache-and-serving-memory.json`)

<!-- Speaker Notes: Everyday picture for Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput: Picture a bakery that used to bake giant wedding cakes and hand out single coffees at the same counter (stalling every coffee line), splitting into a cake kitchen and an express coffee bar where baristas prep two likely next drinks in parallel. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: ef9bf9292b18dfca... (claims_allowed: false). -->

---

# Subtopic 9/10: Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention)
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-65940-efficient-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can high-resolution image and video models run in seconds on a laptop instead of minutes on a data-center GPU?
- **Why It Is Hard:** If a scene is packed with tiny text or fine wiring across the whole frame, heavy compression can blur small details.
- **Why the Mechanism Works:** Shrinking spatial token grids by 64x and focusing attention on local spatial-temporal neighborhoods removes quadratic token scaling, while the low-rank branch absorbs extreme outliers so 4-bit math preserves fine edges.
- **Fundamental Limit (`information`):** Visual generation multiplies tens of thousands of spatial-temporal tokens by dozens of denoising steps, overwhelming compute and memory unless redundant pixel information is compressed first.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.5940 Lectures 16-18 show that high-resolution images and long videos explode dense quadratic attention across dozens of denoising steps unless spatial tokens are aggressively compressed (DC-AE 32x-64x) and attention is linearized or localized.
  - *Industrial Lab:* MIT HAN Lab and frontier media labs ship SANA (linear-attention 4K diffusion), SANA-Video, Sparse VideoGen, Radial Attention for long video, HART hybrid autoregressive-diffusion, and W4A4 SVDQuant.
  - *Industry:* Real-time image and video apps deploy few-step distilled linear/sparse denoisers and 4-bit quantized weights on consumer GPUs and laptops, while multimodal serving begins disaggregating vision encoders (EPDServe).
  - *Gap Diagnosis:* Compressing spatial tokens 64x and skipping distant attention pairs unlock real-time video synthesis, yet aggressive compression still risks blurring small text and fine geometric consistency.
- **Disproof Test:** If 32x-64x latent compression or Radial Attention visibly degrades small text legibility and multi-second object permanence compared to dense 8x latent baselines, then too much spatial information was discarded.
- **SHA-256 Source Pin:** `03ea66e1f07a414d1ed47c3f632b97b2412ccb3f274b2a445346139ac7e69160` (`mit-65940-efficient-ai-concepts-research` -> `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json`)

<!-- Speaker Notes: Everyday picture for Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention): Picture sketching an animated storyboard by shrinking each frame to compact visual shorthand, checking only nearby frames for motion, and keeping one sharp ink pen for tiny crisp lettering. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 03ea66e1f07a414d... (claims_allowed: false). -->

---

# Subtopic 10/10: Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent)
**Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `d2l-dive-into-deep-learning-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does reshaping a whole table of updates beat tuning each knob one by one?
- **Why It Is Hard:** If the weight table is tiny or slow network sharing stalls the cluster, extra math can wipe out the step savings.
- **Why the Mechanism Works:** Pushing all nonzero singular values of the momentum update toward one moves weights equally along rare, low-curvature directions instead of letting high-variance directions dominate every step.
- **Fundamental Limit (`boundary_constraint`):** Ill-conditioned curvature boundaries in coupled 2D layers force diagonal optimizers to take tiny steps along flat directions, doubling total training FLOPs.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* D2L modern optimization synthesis and spectral steepest-descent theory show diagonal preconditioners (AdamW) miss off-diagonal curvature in 2D weight tables, whereas orthogonalizing the momentum matrix equalizes singular-value progress.
  - *Industrial Lab:* Moonlight (3B/16B MoE trained to 5.7T tokens, arXiv:2502.16982) and Berkeley EE290 Frontier Source 04 (MARS/Muon) report ~2x training FLOP savings over AdamW using fast Newton-Schulz iterations with decoupled weight decay.
  - *Industry:* Production pretraining stacks adopting Muon still keep AdamW for 1D norms/embeddings and must carefully shard momentum states so Newton-Schulz all-gathers do not stall multi-node clusters.
  - *Gap Diagnosis:* Teams treat optimizers as drop-in scalar rules and overlook how matrix orthogonalization trades extra local matmul FLOPs and collective traffic for half the total training steps.
- **Disproof Test:** Optimize an ill-conditioned matrix regression loss whose singular values span 1000x using AdamW and Newton-Schulz Muon at matched step budgets; if Muon fails to equalize progress across small singular modes, the explanation is falsified.
- **SHA-256 Source Pin:** `25b22b3d2073dcf503900b5d097ac3cfbd7af451758757415a83117314a880d1` (`d2l-dive-into-deep-learning-concepts-research` -> `mml/modern-optimization-from-sgd-to-muon.json`)

<!-- Speaker Notes: Everyday picture for Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent): Stepping down a slanted canyon where your compass equalizes stride length across both steep canyon walls and the gentle floor at once, instead of taking giant leaps sideways and tiny shuffles forward. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 25b22b3d2073dcf5... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 10 subtopics in `efficient_ai_systems_and_hardware_codesign` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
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

<!-- Speaker Notes: Close the Efficient AI Systems, Compression & Hardware Co-Design deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
