---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI Speed Depends on Wire Traffic and Local Memory Ceilings More Than Raw Math
## Four-digit shrinking, small memory blocks, fused chip steps, and link-matched splits remove hardware stalls

- Why carrying stored numbers across wires decides AI speed more than raw math.
- How 4-digit storage, 4 MB prompt memory blocks, and specialist routing cut memory traffic.
- How hardware-aware compilers and edge patch search fit models onto tight chips.
- Where split prompt-and-reply pools and 4-word drafting lower live serving bills.

<!-- Speaker Notes: Welcome to this session on AI systems and hardware co-design. Across these core mechanisms, we examine why real chips stall on wire transfers, 256 KB working-memory walls, network wait times, and misleading speed averages. Every draft stays at claims_allowed: false until human review. -->

---

# Carrying Stored Numbers Across Chip Wires Takes 50 Times Longer Than Multiplying Them

- An AI program stores billions of numbers inside large main chip memory.
- Fast math units sit in another part of the chip next to tiny local working memory.
- Carrying 1,000 numbers across wires can take 50 nanoseconds while multiplying them takes 1 nanosecond.
- Deleting random numbers fails if memory reads stay scattered or temporary buffers cross a 256 KB ceiling.
- Real speedups match number shrinking, memory blocks, fused chip programs, and cable splits directly to hardware limits.

<!-- Speaker Notes: Start from zero. Modern AI chips multiply numbers far faster than wires deliver them. Waiting for bytes to cross wires or fit inside tiny local working memory dominates real wait time. Every slide ahead tackles one exact physical limit. -->

---

# 1. Rescaling Spiky Inputs Before Four-Digit Rounding Cuts Wire Traffic 4x Without Erasing Small Numbers

- **Problem:** Shrinking 16 binary digits (65,536 values) to 4 digits (16 values) cuts wire data 4x. Yet 1 spike of 50.0 makes steps 3.1 wide and rounds 99 small numbers (0.01 to 0.50) to 0.
- **What Changes:** Divide spiky inputs by 10 and multiply stored weights by 10 (`Scale-balancing rounding`), protect active weights (`AWQ`), or put spikes in a tiny 16-digit side table (`SVDQuant`).
- **Why It Works:** Basic arithmetic keeps the product exact: `(x / 10) * (w * 10) = x * w`. Shrinking 50.0 to 5.0 keeps all 16 allowed values tight so the 99 small numbers survive.
- **Hard Limit (`information`):** Four binary digits hold only 16 values (0 through 15); unsmoothed spikes erase the quiet 99% of numbers permanently.
- **Disproof Test:** Run plain uniform 4-digit rounding on a 7B+ language model; if answer quality matches `AWQ` or `SmoothQuant`, spikes were not the cause.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/llm-outlier-quantization-awq-smoothquant.json` · verified source fingerprint `54ab899867daa4673a4a55d603876b3a1aaf0f71c9b4fc7123e04f42f8c02813`

*Visual Cue: 2.5D Isometric Cutaway — 50.0 Spike Divided by 10 Before 16-Value Rounding Gate.*

<!-- Speaker Notes: Shrinking each number from 16 binary digits to 4 cuts wire traffic by 4x, but 1 huge number of 50.0 forces a 3.1 step size that erases 99 small numbers. Using (x / 10) * (w * 10) = x * w shrinks the spike before rounding while keeping exact products. -->

---

# 2. Packing Chat History Into 4 MB Blocks and Trimming 24 Reading Heads Cuts Reads 19x

- **Problem:** Reserving 100 MB per user when a chat uses 15 MB wastes 85 MB (85% empty), and reading 10,000 saved words on every reply clogs chip wires.
- **What Changes:** Split saved word history into small 4 MB blocks that share identical starts. Let 24 of 32 reading heads keep only 4 opening words plus the last 512 words (`DuoAttention`, `LServe`).
- **Why It Works:** Small blocks remove 85% empty slots, and trimming 24 streaming heads from 10,000 words to 516 cuts wire reads 19x on those heads.
- **Hard Limit (`waiting_or_movement`):** Every new word written must haul live saved history across main memory wires, strictly capping concurrent users and word speed.
- **Disproof Test:** Limit streaming heads to 4 opening words plus 512 recent words while keeping 8 full-scan heads; if buried-fact recall drops, head roles are not separable.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/long-context-sparse-attention-lserve.json` · verified source fingerprint `c05ddee7d5215fc0e036bd130733b2af802a7db4b401920101a4e3d575692507`

*Visual Cue: 2.5D Isometric Cutaway — 85% Empty Reserved Block vs. Packed 4 MB Blocks and Split Reading Heads.*

<!-- Speaker Notes: Long chats hit two walls: empty reserved memory and massive wire reads on every single output word. Small 4 MB blocks remove empty gaps, while trimming streaming heads from 10,000 words to 516 slashes wire traffic without losing exact recall. -->

---

# 3. Slicing Early Vision Layers Into Small Patches Fits Models Inside 256 KB Edge Memory

- **Problem:** A vision model fits in 1 MB of storage yet crashes a chip with 256 KB working memory when a 224x224x16 early image layer needs 802,816 bytes (784 KB).
- **What Changes:** Search small shapes under memory caps (`TinyNAS`), slice early layers into small image patches (`MCUNetV2`), and compile ahead-of-time in-place buffers (`TinyEngine`).
- **Why It Works:** Processing small patches cuts peak working memory 4x to 8x (below 200 KB), and ahead-of-time code removes runtime overhead and duplicate buffers.
- **Hard Limit (`boundary_constraint`):** Edge chips have fixed 256 KB working memory with zero backup swap; touching byte 256,001 crashes the chip immediately.
- **Disproof Test:** Run a 224x224 vision model layer by layer inside 256 KB working memory without patching or ahead-of-time code; if it runs, peak memory was not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/mcunet-sram-peak-activation-budgeting.json` · verified source fingerprint `81f1a2dac23065fab05dcc68126ec5224470c007e1de0f3f88a24526d2668438`

*Visual Cue: 2.5D Isometric Cutaway — 784 KB Layer Crashing 256 KB Wall vs. Sub-200 KB Patch Workflow.*

<!-- Speaker Notes: Small edge chips have 256 KB of working memory and zero backup swap. One 224 by 224 layer across 16 channels needs 802,816 bytes and crashes at byte 256,001. Patching early layers cuts peak memory 4x to 8x so the program fits cleanly. -->

---

# 4. Keeping Temporary Math Inside Fast Local Chip Memory Cuts Wire Waits Fourfold

- **Problem:** If 4 math steps take 1 nanosecond each but each writes back to main memory for 50 nanoseconds, wires burn 200 nanoseconds for 4 nanoseconds of math.
- **What Changes:** Fuse consecutive steps into small blocks inside fast local chip memory (`Tiled fast-memory attention`, `Triton`) and replay 100 captured chip steps together (`CUDA Graphs`).
- **Why It Works:** Keeping temporary blocks in fast local memory cuts 4 main-wire trips down to 1 (4x less wait), and static replay removes 100 repeated CPU start pauses.
- **Hard Limit (`waiting_or_movement`):** Main memory wire speed grows far slower than chip math speed, leaving fast math units idle during off-chip round-trips.
- **Disproof Test:** Fuse steps into local chip blocks and capture static replay graphs; if main-memory bytes moved and idle gaps stay unchanged, wire traffic was not the wall.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/gpu-profiling-cuda-graphs-flashattention.json` · verified source fingerprint `28a9d58729716b9ef2b83f468eb4503e80d6c6e9bd337261e437c3cb89a90055`

*Visual Cue: 2.5D Isometric Cutaway — 4 Off-Chip Wire Trips (200 ns) vs. 1 Local Fused Tile (50 ns).*

<!-- Speaker Notes: Each new chip generation speeds up math much faster than memory wires. Keeping temporary blocks inside fast local chip memory cuts 200 nanoseconds of wire wait down to 50, often beating reductions in stored number count. -->

---

# 5. Enforcing Two Zeros Per Four Adjacent Numbers Reaches 2x Chip Speed Over Random Pruning

- **Problem:** Setting 50% of 1,000,000 stored numbers to 0 at random rarely speeds up a chip and often runs slower than dense math.
- **What Changes:** Replace scattered random zeros with hardware-aligned 2:4 pruning (exact 2 zeros in every 4 adjacent numbers) or remove whole rows and channels.
- **Why It Works:** A fixed 2-in-4 rule packs the 2 nonzero numbers with tiny 2-bit position tags and streams clean rows at up to 2x hardware speed.
- **Hard Limit (`waiting_or_movement`):** Scattered zeros break clean contiguous memory reads and force parallel chip lanes to waste cycles chasing random address lists.
- **Disproof Test:** Time a 50% randomly zeroed table against a 2:4 structured table on a standard GPU; if random zeros win, irregular indexing was not the wall.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/structured-nm-pruning-sparse-hardware.json` · verified source fingerprint `49d45d0a82fbba59ccc95a753ab84b67dfb50394a26232d471d4859cc143dd73`

*Visual Cue: 2.5D Isometric Cutaway — Scattered Random Zeros Stalling Lanes vs. Packed 2-in-4 Contiguous Blocks.*

<!-- Speaker Notes: Deleting half the numbers only saves clock time when the remaining numbers match the chip's memory layout. Forcing 2 zeros in every 4 adjacent numbers lets special chip instructions run up to twice as fast. -->

---

# 6. Routing Each Word to Two of 64 Specialists Cuts Math 32x While Cables Still Bind

- **Problem:** A dense 64-billion-number model multiplies every input word by all 64 billion numbers, inflating compute cost as knowledge grows.
- **What Changes:** Split weights into 64 specialist sub-programs of 1 billion numbers each across chips, routing each word to only 2 specialists with overlapped shipping (`DeepEP`).
- **Why It Works:** Running 2 of 64 specialists uses 2 billion numbers instead of 64 billion (32x less math), while overlapped shipping hides cross-chip travel behind local math.
- **Hard Limit (`waiting_or_movement`):** Chips must still store all 64 billion numbers in memory and ship words across cables whenever a chosen specialist sits on another chip.
- **Disproof Test:** Double routed specialists across machines; if cross-chip shipping time stays near 0 and memory size stays flat, movement is not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` · verified source fingerprint `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b`

*Visual Cue: 2.5D Isometric Cutaway — Word Router Picking 2 of 64 Specialists Across Linked Chips.*

<!-- Speaker Notes: Specialist routing trades active math for memory capacity and network shipping. Running 2 of 64 specialists cuts active math by 32x, yet every dormant specialist still fills chip memory and requires overlapped cross-chip delivery. -->

---

# 7. Matching Layer Splits to 900 GB/s Links and Block Scaling Prevents 18x Cluster Stalls

- **Problem:** Fast intra-machine chip links move 900 GB/s while Ethernet moves roughly 50 GB/s (18x slower). Naive 8-digit or 4-digit rounding also biases training updates.
- **What Changes:** Keep tight layer splits on 900 GB/s intra-machine links, overlap staged batches across machines, and scale small blocks separately (128x128 in 8-digit, 16 numbers in 4-digit).
- **Why It Works:** Matching splits to link speed avoids 18x cable stalls, and fine block scaling keeps small training updates accurate at 2x to 4x fewer binary digits.
- **Hard Limit (`feedback_or_delay`):** Sync waits across slow cables and biased rounding waste cluster hours and force millions of extra training steps.
- **Disproof Test:** Run unscaled global 4-digit training or split tight layers across 50 GB/s Ethernet. If final error and clock time match block-scaled fast-link runs, delay is not binding.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/distributed-parallelism-dp-tp-pp-zero.json` · verified source fingerprint `551788f7f4ea695893415ace1acdaeeb48d0bcc601661f5f84787a9b40f7b72b`

*Visual Cue: 2.5D Isometric Cutaway — 900 GB/s Local Mesh + 16-Number Scaled Blocks Avoiding 50 GB/s Stalls.*

<!-- Speaker Notes: Cutting binary digits in half doubles raw math speed, which immediately exposes 18x slower cross-machine links and rounding bias in small updates. Block scaling and link-matched splits keep large clusters moving. -->

---

# 8. Splitting Prompt-Reading and Reply-Writing Pools Stops Two-Second Freezes While Drafting Speeds Low Load

- **Problem:** Mixing 1 huge 4,000-word prompt with 20 active readers on the same chips freezes all 20 readers for 2 seconds even when average words-per-second looks high.
- **What Changes:** Separate prompt-reading chips from reply-writing chips, and let a tiny helper draft 4 next words for 1 parallel check pass (`MTP`, `EAGLE-3`, `DFlash`).
- **Why It Works:** Separate chip pools stop 2-second freezes, while checking 4 drafted words together uses idle low-load math to write up to 4 words per memory trip.
- **Hard Limit (`incentive_or_proxy_gap`):** Average cluster speed hides first-word wait and mid-sentence freezes that decide true user experience.
- **Disproof Test:** Turn on 4-word drafting at high load (32+ concurrent users) or split a tiny 1-chip server; if steady user smoothness drops, wrong guesses or transfer time dominate.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/paged-kv-cache-and-serving-memory.json` · verified source fingerprint `ef9bf9292b18dfcaa7c2556d28ce5e8fdee4f23bf9043a0cc72a82ad3767f267`

*Visual Cue: 2.5D Isometric Cutaway — Separate Prompt-Reading Pool and Reply-Writing Pool Checking 4 Drafted Words at Once.*

<!-- Speaker Notes: Average total speed hides painful 2-second freezes when a 4,000-word prompt arrives. Separating prompt reading from reply writing protects smoothness, and 4-word drafting speeds up low-load replies—until 32 or more users fill the chip. -->

---

# 9. Shrinking Image Grids 32x Cuts Pairwise Comparisons 256x Until Tiny Eight-Pixel Text Blurs

- **Problem:** Compressing a 1024x1024 image 8x per side leaves `128 * 128 = 16,384` squares, requiring `16,384 * 16,384 = 268 million` pairwise checks per step across 30 steps.
- **What Changes:** Compress 32x per side (`32 * 32 = 1,024` squares) or 64x per side (`256` squares) with `DC-AE`, skip distant pairs (`SANA`, `Radial Attention`), and use 4-digit `SVDQuant`.
- **Why It Works:** Moving from 8x to 32x compression gives 16x fewer squares and `16 * 16 = 256x` fewer pairwise comparisons. 64x cuts comparisons 4,096x. Meanwhile, a 16-digit side table keeps sharp edges.
- **Hard Limit (`information`):** Heavy 32x–64x spatial shrinking drops redundant background pixels cleanly, yet can blur tiny 8-pixel text or thin wires across frames.
- **Disproof Test:** Compare 32x–64x shrinking and local-window checks against dense 8x baselines on small text; if tiny letters blur, too much spatial detail was discarded.
- **Source Pin:** `mit-65940-efficient-ai-concepts-research` · `analysis/why-ladder/efficient-vit-and-diffusion-acceleration.json` · verified source fingerprint `03ea66e1f07a414d1ed47c3f632b97b2412ccb3f274b2a445346139ac7e69160`

*Visual Cue: 2.5D Isometric Cutaway — 32x Compressed Grid (256x Fewer Comparisons) + Local Window + 16-Digit Side Table.*

<!-- Speaker Notes: Pairwise comparison count grows with the square of grid size. Going from 8x to 32x compression cuts squares by 16x and pairwise comparisons by 256x, bringing generation down to seconds—though tiny 8-pixel text still exposes the detail limit. -->

---

# 10. Balancing Entire 2D Weight Tables at Once Cuts Training Steps Roughly in Half

- **Problem:** When a 2D weight table has a 1,000x spread between steep (1,000) and flat (1) directions, per-number updaters (`AdamW`) bounce on steep walls while flat directions crawl.
- **What Changes:** Replace per-number updates on 2D weight tables with fast matrix balancing (`Muon` via `Newton-Schulz` steps), matched step sizing, and weight decay.
- **Why It Works:** Balancing the whole 2D update table moves steep and flat directions at equal strength (near 1.0), cutting total training steps roughly in half.
- **Hard Limit (`boundary_constraint`):** Coupled 2D tables create steep-vs-flat walls that single-number scaling cannot equalize without balancing the whole table together.
- **Disproof Test:** Run `AdamW` and `Muon` on a 2D table problem with a 1,000x steep-to-flat spread; if `Muon` fails to equalize flat-direction progress, this mechanism fails.
- **Source Pin:** `d2l-dive-into-deep-learning-concepts-research` · `mml/modern-optimization-from-sgd-to-muon.json` · verified source fingerprint `25b22b3d2073dcf503900b5d097ac3cfbd7af451758757415a83117314a880d1`

*Visual Cue: 2.5D Isometric Cutaway — 1,000x Steep-vs-Flat 2D Table Balanced to Equal Step Strength.*

<!-- Speaker Notes: Muon balances the entire 2D update table at once instead of scaling each cell alone. You spend extra local matrix multiplications per step, and in return you cut total training steps roughly in half on large 2D layers while keeping AdamW for 1D lists. -->

---

# Next 3–5 Years: Native Four-Digit Block Silicon Shifts the Slowest step to Cross-Rack Cables and Power

- **Engineering Milestones:** Native 4-digit block-scaled training, split prompt-and-reply serving pools, fused chip compilers, and 2D matrix balancing will become standard defaults across AI clusters.
- **Walls That Move Next:** Four-digit math and fused local blocks ease raw wire transfers (`waiting_or_movement`), shifting the main limit to cross-machine cable speed, power, and cooling (`boundary_constraint`).
- **Measurable Debate Test:** Track cost per million verified live words under strict 20-word-per-second user smoothness; real hardware-software wins cut cost 3x without rising wait spikes.
- **What Stalls:** Random unstructured pruning without custom chips, naive 4-word drafting above 32 concurrent users, and 64x image shrinking on tiny 8-pixel text all hit hard ceilings.

*Visual Cue: 2.5D Isometric Cutaway — Native 4-Digit Block Silicon + Split Serving Pools → Power & Cross-Rack Cable Wall.*

<!-- Speaker Notes: Over the next three to five years, four-digit block scaling, split serving pools, and fused chip compilers move from research papers into default serving stacks. As raw single-chip math gets faster, the real ceiling shifts to cross-rack cables, power density, and user-facing smoothness under heavy load. -->

---

# Cutting Wire Traffic 2.5x Saves $1,200,000 Annually on a $2,000,000 Serving Chip Fleet

- **Who Pays:** Cloud providers, large AI application operators, and edge device makers (cameras, cars, industrial sensors) pay directly for lower chip bills and sub-256 KB fit.
- **Plain Unit Economics:** Suppose an operator spends $2,000,000 per year renting serving GPUs. Cutting wire traffic 2.5x via 4-digit rounding and 4 MB memory blocks saves $1,200,000 per year.
- **Where Durable Value Sits:** Open serving engines handle standard models for free; durable advantage sits in chip-specific compilers, fleet-wide load splitters, and certified sub-256 KB edge toolchains.
- **Concrete Product Wedges:** Most app teams should buy managed serving engines, while high-volume operators buy automated compiler tuning, smoothness-first routers, and edge patch-memory compilers.

*Visual Cue: 2.5D Isometric Cutaway — $2M Annual GPU Fleet → 4-Digit + Split-Pool Optimizer → $1.2M Yearly Savings.*

<!-- Speaker Notes: Every two-to-four-times reduction in wire traffic translates straight into fewer rented chips or battery-powered edge devices that previously could not run at all. Open serving stacks turn into cheap look-alikes basic setups, so durable value sits in automated hardware compilers, multi-node smoothness schedulers, and tight edge memory toolchains. -->

---

# Scope Boundary: Draft Hardware Ratios Hold Only Inside Strict Load, Memory, and Detail Regimes

- **No Human-Approved Production Claims (`claims_allowed: false`):** All sections remain in draft awaiting human review pending independent human verification.
- **No Attached Live Cluster Runs:** Speedup ratios, the 256 KB working-memory wall, and step savings come from pinned course analyses and cited papers, not live runs here.
- **No Universal Win Across All Loads:** Four-word drafting slows down at high load (`32+` users), and `Muon` requires careful multi-machine sharding.
- **Pinned Anchor Repositories:**
 - `mit-65940-efficient-ai-concepts-research` (9 pinned Why-Ladder briefs)
 - `d2l-dive-into-deep-learning-concepts-research` (`mml/modern-optimization-from-sgd-to-muon.json`)

<!-- Speaker Notes: Every tuning has a strict operating regime. Drafting loses at 32 or more users, random pruning loses on standard GPUs, and heavy 64x compression blurs tiny text. All ten subtopics remain gated at claims_allowed: false until human sign-off. Thank you. -->
