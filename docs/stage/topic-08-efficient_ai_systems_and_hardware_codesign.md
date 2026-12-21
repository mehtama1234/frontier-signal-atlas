---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Efficient AI Systems, Compression & Hardware Co-Design
## Moving Fewer Bytes, Respecting Memory Walls, and Matching Real Silicon

- **Topic 08** | **10** source-pinned frontier subtopics
- **Hard Limits Covered:** `waiting_or_movement` (4) · `information` (2) · `boundary_constraint` (2) · `feedback_or_delay` (1) · `incentive_or_proxy_gap` (1)
- **Anchor Repositories:** `mit-65940-efficient-ai-concepts-research`, `d2l-dive-into-deep-learning-concepts-research`
- **Review Gate:** `claims_allowed: false` (human verification required before final approval)

<!-- Speaker Notes: Welcome to Topic 8 on efficient AI systems and hardware co-design. Across ten pinned subtopics, we examine why real chips stall on memory movement, hard SRAM limits, synchronization delays, and misleading throughput metrics. Every draft stays at claims_allowed: false until human review. -->

---

# Start From Zero: Why AI Speed Is Mostly About Wires and Memory

- Inside an AI chip, stored model weights sit in large off-chip memory (HBM).
- Fast math units sit inside the chip next to tiny on-chip memory (SRAM).
- Carrying billions of bytes across wires between HBM and math units often takes far longer than multiplying them.
- Cutting raw weight count alone fails if memory access patterns stay messy or temporary buffers overflow small on-chip RAM.
- Real speedups require matching model compression, attention layout, compiler kernels, and cluster splits directly to hardware limits.

<!-- Speaker Notes: Start from zero. Modern AI accelerators do arithmetic at extreme speed, so waiting for bytes to cross wires or fit inside small on-chip RAM dominates real latency. Every slide ahead addresses one exact physical bottleneck inside that pipeline. -->

---

# 1. Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant)

- **Problem:** Plain 4-bit rounding ruins large language models because a tiny 1% fraction of huge input spikes dictates the shared scale.
- **What Changes:** Shift scale cleanly from spiky inputs into matching weights (SmoothQuant), protect salient weights (AWQ), or absorb spikes in a low-rank branch (SVDQuant).
- **Why It Works:** Rescaling inputs and weights preserves exact dot products while shrinking dynamic range so 4-bit buckets keep quiet channels intact.
- **Hard Limit (`information`):** Low-bit integers offer few discrete levels; unsmoothed outlier spikes crush the remaining 99% of channels to zero.
- **Disproof Test:** Run uniform per-tensor INT4 on a 7B+ model; if perplexity matches AWQ or SmoothQuant, outlier spikes were not the cause.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` · SHA-256 `54ab899867daa4673a4a55d603876b3a1aaf0f71c9b4fc7123e04f42f8c02813`

*Visual Cue: 2.5D Isometric Cutaway — Outlier Spike Channel Rescaled Before 4-Bit Integer Rounding Gate.*

<!-- Speaker Notes: Shrinking weights from 16 bits to 4 bits cuts wire traffic by four times, but naive rounding breaks reasoning. Moving scale off the rare spiky channels preserves fine detail across the rest of the layer. -->

---

# 2. Paged KV-Cache, Attention Sinks & Unified Long-Context Serving

- **Problem:** Reserving one giant contiguous memory block per user wastes GPU RAM and stalls long chats as conversation history grows.
- **What Changes:** Split KV history into non-contiguous paged blocks with shared prefixes, and split attention heads into full-retrieval versus sink-plus-window heads (DuoAttention, LServe).
- **Why It Works:** Paging eliminates empty reserved gaps, while limiting streaming heads to opening sink tokens and recent words cuts bytes hauled per generated token.
- **Hard Limit (`waiting_or_movement`):** Every generated token must read the live KV cache from off-chip HBM, strictly capping concurrent users and word speed.
- **Disproof Test:** Restrict streaming heads to sink-plus-window while keeping retrieval heads full; if needle-in-a-haystack recall collapses, head roles are not separable.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/long-context-sparse-attention-lserve.json` · SHA-256 `c05ddee7d5215fc0e036bd130733b2af802a7db4b401920101a4e3d575692507`

*Visual Cue: 2.5D Isometric Cutaway — Fragmented Contiguous Buffer vs. Packed Paged KV Blocks and Split Attention Heads.*

<!-- Speaker Notes: Long-context serving hits two walls: fragmented memory allocation and massive KV reads on every single output word. Paging fixes empty slots, while separating retrieval heads from local streaming heads slashes memory traffic without losing exact recall. -->

---

# 3. Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen

- **Problem:** A compact vision model that fits easily in microcontroller flash storage still crashes when one early image layer exceeds 256 KB SRAM.
- **What Changes:** Combine architecture search (TinyNAS), patch-based early-layer execution (MCUNetV2), and ahead-of-time model-specific code generation with in-place buffers (TinyEngine).
- **Why It Works:** Processing small image patches cuts peak live SRAM by 4x to 8x, and ahead-of-time codegen removes runtime interpreter metadata and duplicate buffers.
- **Hard Limit (`boundary_constraint`):** Edge chips have fixed on-chip SRAM with zero external DRAM swap; crossing byte 256,001 crashes the program immediately.
- **Disproof Test:** Run a high-resolution vision model layer-by-layer inside 256 KB SRAM without patching or ahead-of-time scheduling; if it fits, peak SRAM was not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` · SHA-256 `81f1a2dac23065fab05dcc68126ec5224470c007e1de0f3f88a24526d2668438`

*Visual Cue: 2.5D Isometric Cutaway — Full Image Layer Overflowing 256 KB SRAM Wall vs. Small Patch Pipeline.*

<!-- Speaker Notes: Many edge engineers prune static weight count while ignoring temporary activation size. On a microcontroller with 256 KB of RAM, one wide early layer crashes the device. Patching early layers and compiling buffers ahead of time keeps peak RAM under the ceiling. -->

---

# 4. Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution

- **Problem:** Two programs executing the exact same math finish at very different speeds when intermediate tensors spill repeatedly to slow off-chip HBM.
- **What Changes:** Replace separate eager GPU launches with SRAM-tiled fused kernels (FlashAttention, Triton) and replayable static CUDA Graphs.
- **Why It Works:** Keeping intermediate blocks inside fast on-chip SRAM removes redundant HBM round-trips, and CUDA Graphs eliminate repeated CPU-to-GPU launch gaps.
- **Hard Limit (`waiting_or_movement`):** Off-chip memory bandwidth grows far slower than chip arithmetic speed, leaving math units idle during off-chip spills.
- **Disproof Test:** Fuse elementwise ops into SRAM tiles and capture CUDA Graphs; if HBM bytes moved and idle profiler gaps stay unchanged, IO was not the wall.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` · SHA-256 `28a9d58729716b9ef2b83f468eb4503e80d6c6e9bd337261e437c3cb89a90055`

*Visual Cue: 2.5D Isometric Cutaway — Repeated Off-Chip HBM Round-Trips vs. Single On-Chip SRAM Fused Tile.*

<!-- Speaker Notes: Each new GPU generation increases arithmetic speed much faster than memory bandwidth. Fusing operations inside on-chip SRAM and replaying captured CUDA Graphs often beats cutting raw parameter counts. -->

---

# 5. Structured 2:4 N:M Sparsity & Hardware-Aligned Pruning

- **Problem:** Zeroing out half the weights at random rarely speeds up a real GPU and can even run slower than dense multiplication.
- **What Changes:** Replace scattered random pruning with hardware-aligned 2:4 block sparsity or coarse channel pruning matched to Sparse Tensor Core instructions.
- **Why It Works:** A fixed 2-in-4 rule packs nonzero weights with tiny 2-bit masks and streams contiguous rows cleanly without scattered pointer lookups.
- **Hard Limit (`waiting_or_movement`):** Irregular zeros break coalesced memory reads and lockstep SIMD lanes, wasting hardware cycles on index decoding.
- **Disproof Test:** Time a 50% randomly pruned matrix against a 2:4 structured matrix on a standard GPU; if random pruning wins, irregular indexing was not the wall.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` · SHA-256 `49d45d0a82fbba59ccc95a753ab84b67dfb50394a26232d471d4859cc143dd73`

*Visual Cue: 2.5D Isometric Cutaway — Scattered Zero Matrix Stalling Lanes vs. Packed 2:4 Contiguous Sparse Blocks.*

<!-- Speaker Notes: Deleting weights only saves wall-clock time when the remaining weights match the chip's memory and math layout. Without 2:4 alignment, dense low-bit quantization delivers cleaner real-world speedups. -->

---

# 6. Sparse Mixture-of-Experts Routing & All-to-All Expert Parallelism

- **Problem:** Dense models multiply every token by 100% of stored weights, inflating compute cost as total model knowledge grows.
- **What Changes:** Route each token to a few specialist experts sharded across GPUs via Expert Parallelism with overlapped All-to-All dispatch kernels (DeepEP).
- **Why It Works:** Activating only selected experts slashes arithmetic per token, while overlapped network kernels hide cross-GPU token routing behind local math.
- **Hard Limit (`waiting_or_movement`):** GPUs must still store huge dormant expert weights in HBM and shuffle tokens across links whenever experts sit on other chips.
- **Disproof Test:** Double routed experts across nodes; if All-to-All dispatch time stays near zero and HBM footprint stays flat, expert movement is not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` · SHA-256 `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b`

*Visual Cue: 2.5D Isometric Cutaway — Token Router Dispatching Across Sharded Expert GPUs Over All-to-All Links.*

<!-- Speaker Notes: Mixture-of-Experts trades active math for memory capacity and network routing. You do far fewer multiplications per word, yet every dormant expert still occupies precious HBM and requires careful All-to-All scheduling across chips. -->

---

# 7. 3D/4D Distributed Parallelism & Native FP8/FP4 Pretraining

- **Problem:** Splitting training across thousands of GPUs stalls on slow inter-node wires, while naive 8-bit or 4-bit rounding corrupts backward gradients.
- **What Changes:** Match split axes to link speed (NVLink TP, microbatched PP, ZeRO/FSDP) and apply fine-grained block scaling in native FP8 and experimental NVFP4.
- **Why It Works:** Localizing heavy sync to fast NVLink cuts wire stalls, and 128x128 FP8 or 16-element NVFP4 scaling blocks preserve gradient accuracy at lower bit-width.
- **Hard Limit (`feedback_or_delay`):** Synchronization waits across slow links and biased low-bit rounding waste cluster hours and force millions of extra training steps.
- **Disproof Test:** Run unscaled per-tensor FP4 or cross-Ethernet Tensor Parallelism; if final loss and wall-clock time match block-scaled NVLink runs, delay and bias are not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` · SHA-256 `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b`

*Visual Cue: 2.5D Isometric Cutaway — Fast Intra-Node NVLink Mesh + Block-Scaled FP8/FP4 Tile Avoiding Slow Wire Stalls.*

<!-- Speaker Notes: Halving numeric bit-width doubles raw math throughput, which immediately exposes network sync stalls, pipeline bubbles, and subtle backward-pass rounding bias. Block scaling and link-matched parallelism keep thousand-GPU clusters productive. -->

---

# 8. Speculative Decoding, Prefill/Decode Disaggregation & Serving Goodput

- **Problem:** Servers with strong average tokens-per-second still feel laggy when long incoming prompts freeze active users mid-sentence.
- **What Changes:** Split prompt prefill and token decode onto separate GPU pools, and draft several candidate tokens for parallel verification in one pass (MTP, EAGLE-3, DFlash).
- **Why It Works:** Isolating prefill stops tail-latency spikes, while verifying multiple drafted words together uses idle low-batch math to advance several tokens per memory fetch.
- **Hard Limit (`incentive_or_proxy_gap`):** Raw throughput hides time-to-first-token (TTFT) and per-token latency (TPOT) failures that determine true user goodput.
- **Disproof Test:** Enable speculation at high concurrency (batch >= 32) or split a tiny single-replica server; if goodput drops, rejected drafts or KV transfer overhead dominate.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/paged-kv-cache-and-serving-memory.json` · SHA-256 `ef9bf9292b18dfcaa7c2556d28ce5e8fdee4f23bf9043a0cc72a82ad3767f267`

*Visual Cue: 2.5D Isometric Cutaway — Separated Prefill Pool and Decode Pool With Parallel Multi-Token Verification.*

<!-- Speaker Notes: Raw tokens-per-second is a misleading proxy. Users feel both wait time for the first word and smoothness between words. Splitting prefill from decode protects latency, and speculation speeds up low-batch replies—as long as you disable it when high batch sizes already saturate compute. -->

---

# 9. Efficient Multimodal, Video & Diffusion Generation (DC-AE, SANA & Radial Attention)

- **Problem:** High-resolution image and video generators create huge token grids multiplied across dozens of denoising steps, stalling laptops and GPUs.
- **What Changes:** Replace 8x encoders and dense attention with 32x–64x Deep Compression Autoencoders (DC-AE), linear or radial sparse attention (SANA), and W4A4 SVDQuant.
- **Why It Works:** Shrinking spatial token grids 64x and focusing attention on local motion removes quadratic scaling, while a 16-bit low-rank branch keeps sharp edges in 4-bit math.
- **Hard Limit (`information`):** Aggressive spatial compression removes redundant pixels well, yet risks discarding tiny text or fine geometric structure across frames.
- **Disproof Test:** Compare 64x latent compression and Radial Attention against dense 8x baselines on small text legibility; if fine text blurs, too much spatial detail was lost.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` · SHA-256 `03ea66e1f07a414d1ed47c3f632b97b2412ccb3f274b2a445346139ac7e69160`

*Visual Cue: 2.5D Isometric Cutaway — 64x Compressed Frame Grid → Local Radial Attention Window + Clean Low-Rank Branch.*

<!-- Speaker Notes: Video generation multiplies tens of thousands of tokens by dozens of steps. Compressing frames 64x and skipping distant pixel pairs brings generation down to seconds, though scenes packed with tiny text still expose the information ceiling. -->

---

# 10. Matrix-Orthogonalized Optimization (Muon & Spectral Steepest Descent)

- **Problem:** Diagonal optimizers (AdamW) tune each weight alone, letting steep high-variance directions dominate while flat directions crawl slowly.
- **What Changes:** Replace diagonal updates on 2D weight tables with fast Newton-Schulz matrix orthogonalization (Muon), matched RMS scaling, and decoupled weight decay.
- **Why It Works:** Pushing all nonzero singular values of the momentum matrix toward one moves weights equally along rare flat directions, cutting training FLOPs roughly in half.
- **Hard Limit (`boundary_constraint`):** Coupled curvature in 2D weight tables forces per-coordinate steps to bounce across steep walls unless the whole update matrix is balanced.
- **Disproof Test:** Run AdamW and Muon on an ill-conditioned matrix regression with 1000x singular-value spread; if Muon fails to equalize small-mode progress, the mechanism fails.
- **Source Pin:** `d2l-dive-into-deep-learning-concepts-research` · `mml/modern-optimization-from-sgd-to-muon.json` · SHA-256 `25b22b3d2073dcf503900b5d097ac3cfbd7af451758757415a83117314a880d1`

*Visual Cue: 2.5D Isometric Cutaway — Coupled 2D Weight Table Balancing Steep and Flat Curvature Axes Equally.*

<!-- Speaker Notes: Muon shows that optimization is also a hardware-aware systems trade-off. You spend extra local matrix multiplies and careful sharding for Newton-Schulz orthogonalization, and in return you cut total pretraining steps roughly in half on large 2D layers while keeping AdamW for 1D layers. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All ten subtopics remain in `draft_awaiting_meaning_review` pending independent human verification.
- **No Attached Live GPU Cluster Measurements:** Speedup ratios, SRAM ceilings (256 KB), and FLOP savings come from pinned course analyses and cited papers, not live cluster runs here.
- **No Universal Win Across All Regimes:** Speculative decoding slows down at high batch sizes (`batch >= 32`), and Muon requires careful multi-node sharding.
- **Pinned Anchor Repositories:**
  - `mit-65940-efficient-ai-concepts-research` (9 pinned Why-Ladder briefs)
  - `d2l-dive-into-deep-learning-concepts-research` (`mml/modern-optimization-from-sgd-to-muon.json`)

<!-- Speaker Notes: Every optimization has a strict operating regime. Speculation loses at high batch, unstructured pruning loses on standard GPUs, and heavy video compression blurs fine text. All ten subtopics remain gated at claims_allowed: false until human sign-off. Thank you. -->
