# DECK-02: FabricOS: Breaking the Memory Wall in Live AI Serving

> **Roofline Physics, Quantization, Paged KV Memory & Disaggregated Compute**
> **Audience:** ML Systems, Kernel & Infrastructure Architects · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: FabricOS: Breaking the Memory Wall in Live AI Serving
*Conference Track Talk · 25 Minutes · DECK-02 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:memory-bandwidth-serving-and-hardware-codesign`*

**Roofline Physics, Quantization, Paged KV Memory & Disaggregated Compute**

- Binding Fundamental Limit: Waiting Or Movement
- Covers 2 SOTA themes & 16 evidence-pinned trends
- Backed by Zero-GPU lab `lab02_memory_bandwidth_roofline` & 6 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce FabricOS: Breaking the Memory Wall in Live AI Serving for ML Systems, Kernel & Infrastructure Architects. State the plain question immediately.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:waiting_or_movement`*

**Why do fast computer chips spend most of their time waiting when writing one word at a time?**

- Modern chips can finish billions of math steps in a blink, yet live text generation still feels slow and costly per user. Most of the chip's math units sit idle during single-user token generation.
- Each new output word forces the chip to haul gigabytes of model weights and past conversation memory across narrow wires from off-chip RAM. Buying faster math circuits does not speed up a system that spends its time waiting for bytes to arrive.
- Everyday words: kitchen, shelf, trip, batch, wait

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Wall
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:memory-bandwidth-serving-and-hardware-codesign`*

**Five causal steps with zero circular words.**

- Why 1: Why does generating one word at a time leave expensive chips mostly idle? -> The chip reads the entire model from slow memory just to compute a tiny vector for one word.
- Why 2: Why is reading memory slower than doing the math on the chip? -> Moving electrical charges across chip pins and memory stacks takes far more time and energy than multiplying numbers already in local registers.
- Why 3: Why do long conversations make this slowdown much worse? -> Every earlier word leaves behind a stored key-value record that must also be fetched on every new step.
- Why 4: Why does mixing prompt reading and word generation on one machine cause latency spikes? -> Long prompt reads hog compute while word-by-word users wait in line for memory lanes.

> **Speaker Notes:** Land on Why 5: The Waiting and Movement Wall: physical memory bandwidth and data movement—not raw arithmetic speed—cap live serving until bytes per token shrink.

---
## Slide 4: Why the Modern SOTA Mechanism Works
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:memory-bandwidth-serving-and-hardware-codesign`*

**Shrinking weights to fewer bits, paging conversation memory tightly, splitting prompt reading from word generation, and batching many users together cuts bytes moved per word. Once fewer bytes cross the wire per math step, the chip's math units stay busy.**

- What changed: Modern serving stacks fuse memory-bound kernels, compress weights to low bit-widths, separate prompt reading from word-by-word writing, and reuse shared prefix caches.
- Causal mechanism: Fusing operations keeps intermediate values in fast on-chip memory, and sharing prefix caches eliminates repeated reads of the same long prompt across parallel workers.
- Physical picture: A chef who walks to a basement freezer for one pea at a time wastes the whole shift walking, even if chopping takes a fraction of a second.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*3-Lens SOTA Triangulation · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:memory-bandwidth-serving-and-hardware-codesign`*

**Key signals across 16 pinned trends in this pillar.**

- Outlier-Aware Low-Bit Quantization (AWQ, SmoothQuant & SVDQuant): Low-bit weights slash memory traffic, but uncalibrated rounding or naive activation clipping silently degrades reasoning and long-
- Paged KV-Cache, Attention Sinks & Unified Long-Context Serving: Paging eliminates wasted empty slots, but truly million-token agent traces still outgrow single-GPU HBM unless retrieval and strea
- Hardware-Co-Designed Edge Search, Patch SRAM & Ahead-of-Time Codegen: Many edge teams still prune static weight count while ignoring peak live activation buffers and runtime interpreter overhead, caus
- Kernel Compilers, CUDA Graphs & IO-Aware Hardware Execution: Every new chip generation widens the gap between Tensor Core compute and HBM bandwidth, so handwritten or compiler-fused IO-aware 

> **Speaker Notes:** Contrast what theorems prove with what labs ship and where production teams currently hit walls.

---
## Slide 6: Measured Verification: lab02_memory_bandwidth_roofline
*Deterministic Zero-GPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Single-user decode is strictly memory-bound: INT4 compression cuts latency ~4x and batching 32 users multiplies throughput ~32x before hitting compute saturation.**

- batch1 fp16 ms: 41.79
- batch1 int4 ms: 10.45
- batch32 fp16 ms: 41.79
- int4 decode speedup: 4.0

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: FabricOS — Roofline-Native Serving, KV Fabric & Quorum State
*Platform North Star Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:memory-bandwidth-serving-and-hardware-codesign`*

**Co-designs memory-bandwidth-aware serving (disaggregated prefill/decode, shared prefix KV fabric, low-bit quantization, regime-aware routing) with idempotent Raft state so agent fleets scale without stalling or duplicating side effects.**

- Studio routes: /fabric, /labs, /operations
- signal-desk-ui modules: @mehtama1234/signal-desk-ui/charts (Pareto & Roofline plots), @mehtama1234/signal-desk-ui/boards (Chips, Crate, Seesaw, Payoff)
- Anti-pattern avoided: Buying faster FLOPs while single-user decode remains memory-bandwidth bound on off-chip HBM.

> **Speaker Notes:** Connect the research findings directly to the production platform architecture and Signal-Desk UI boards.

---
## Slide 8: Everyday Mental Model — And Where It Stops
*Analogy & Honest Boundary · ~2.0 min · Layout: `before_after` · Visual: `before_after:memory-bandwidth-serving-and-hardware-codesign`*

**Every analogy illuminates a mechanism and hides a limit.**

- Familiar situation: Bringing a full tray of ingredients to the counter once instead of walking back to the pantry for every single spoonful.
- What the analogy does NOT preserve: Chip memory has strict byte capacities, so overflowing on-chip scratchpad forces extra trips that a kitchen counter rarely punishes as sharply.
- Linked Collision Bets: 4 measured bets

> **Speaker Notes:** Explicitly call out what the analogy does not preserve—this prevents audience over-generalization.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:memory-bandwidth-serving-and-hardware-codesign`*

**If doubling arithmetic speed while holding memory bandwidth fixed cuts single-user token latency by nearly half, memory movement is not the bottleneck.**

- Kill gate: K
- Kill gate: i
- Kill gate: l
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** State the exact falsification criterion clearly.

---
## Slide 10: Next Steps & Q&A (WP-02)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:waiting_or_movement`*

**Full whitepaper: whitepapers/wp-02-memory-bandwidth-serving-and-hardware-codesign.md**

- Read WP-02: Why Moving Data Costs More Time Than Doing the Math on Modern Chips
- Inspect all 16 trend packets and 6 pinned papers
- Run Zero-GPU lab `lab02_memory_bandwidth_roofline` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
