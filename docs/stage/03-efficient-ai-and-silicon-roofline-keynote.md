---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Fast AI Calculators Sit Idle Because Moving Stored Numbers Takes Longer Than Math
## Concrete silicon arithmetic across six chips, five system fixes, and stop-on-error hardware safety

- Why fast calculators sit idle while wires haul billions of stored numbers.
- Real hardware arithmetic across six chips and five silicon families.
- Five engineering fixes for live serving, smaller numbers, edge chips, clusters, and video.
- Stop-on-error safety checks before any software changes live hardware settings.

<!-- Speaker Notes: Welcome to the hardware systems track. Most people assume AI is slow because multiplying billions of numbers is hard. In reality, multiplying is the fast part. Today we trace what physically happens inside real silicon using basic arithmetic. -->

---

# Writing One Word Forces a Full 140 GB Wire Trip Across Chip Memory

- An AI text program stores billions of fixed numbers.
- A 70-billion-number program at 2 bytes per number holds **140 GB** in a large memory bank.
- A fast calculator sits next to that memory bank, connected by wires.
- Writing **1** word moves all **140 GB** across the wires, multiplies each number once, and picks one word.
- Writing the next word repeats the entire **140 GB** wire trip from scratch.

<!-- Speaker Notes: Keep this physical layout in mind for the entire talk. Memory bank, wires, fast calculator. Every single generated word forces a full 140 GB trip across the wires. -->

---

# Catalog Arithmetic Shows Single-User Word Writing Uses Just 0.34% of an H100 Calculator

| Chip | Peak Math (TRILLION MATH OPS PER SECOND/s) | Wire Speed (TB/s) | Balance Point (Ops/Byte) | Single-Word Use |
| --- | ---: | ---: | ---: | ---: |
| `h100_sxm_80gb` | 989.0 | 3.35 | 295.22 | **0.34%** |
| `b200_192gb` | 2250.0 | 8.00 | 281.25 | **0.36%** |
| `rtx_5090_32gb` | 419.0 | 1.79 | 234.08 | **0.43%** |
| `apple_m4_max_128gb` | 54.0 | 0.546 | 98.90 | **1.01%** |
| `jetson_thor_128gb` | 250.0 | 0.273 | 915.75 | **0.11%** |
| `cortex_m7_256kb` | 0.0005 | 0.002 | 0.25 | **100.0%** |

- On `h100_sxm_80gb`, wires deliver `3.35` trillion bytes per second while math needs `295` operations per byte to stay full.
- For 1 user, the calculator sits empty **99.66%** of the time; serving **64** users together reuses each wire trip `64x`.

<!-- Speaker Notes: These are exact, repeatable catalog calculations from RooflineOS, not fabricated benchmarks. On H100, single-word writing uses 0.34 percent of peak math speed. On tiny Cortex-M7, math is tiny and the 256 KB working memory cap is the real wall. -->

---

# Block Memory, Split Pools, and Traffic Cutoffs Stop Live Serving Queues From Stalling

- **Problem:** Reserving `2,048` word slots for a `50`-word chat wastes `1,998` slots (**97%**); long prompts stall other users (`ElasticServe`).
- **Physical Fix 1:** Split saved chat notes into small `16`-word blocks; a `50`-word chat uses `4` blocks (`64` slots), cutting waste to `14` slots.
- **Physical Fix 2:** Put long prompt reading and one-word writing on separate chip pools.
- **Physical Fix 3:** Guess extra words ahead only during low traffic; turn guessing off at `24` users on H100 (`28` on B200) before queues build.
- **Hard Limit:** `waiting_or_movement` and `feedback_or_delay`.

<!-- Speaker Notes: Notice the cutoff rule. Guessing extra words speeds up low traffic because the calculator is idle. Once 24 users fill the H100 calculator, extra guesses only create a line and slow everyone down. -->

---

# Outlier-Protected 4-Bit Rounding Cuts Chip Wire Traffic 4x Without Crushing Small Numbers

- **Problem:** Normally each stored number uses 16 binary digits (`65,536` values). Shrinking to 4 binary digits (`16` values) cuts wire data **4x** (`BitSmith`).
- **Why It Is Hard:** Suppose 99 numbers sit in `0.01..0.50` and 1 spike hits `50.0`. Stretching `16` values across `0..50` makes steps `3.1` wide, rounding all 99 to `0`.
- **Physical Fix 1:** Use `(x / 10) * (w * 10) = x * w` to shrink `50.0` down to `5.0` before rounding (`Scale-balancing rounding` / `AWQ`).
- **Physical Fix 2:** Move the worst spikes into a tiny 16-bit side list (`SVDQuant`) or scale every `16` numbers separately (`NVFP4`).
- **Hard Limit:** `information` and `waiting_or_movement`.

<!-- Speaker Notes: Cutting 16 binary digits to 4 cuts wire traffic by four. The entire game is protecting the rare giant numbers so they do not ruin the 16-step rounding grid for normal stored numbers. -->

---

# Tiling Images Into 4x4 Squares Keeps Sensor Vision Inside 256 KB Without Crashing

- **Problem:** A sensor chip (`cortex_m7_256kb`) has **1 MB** storage, only **256 KB** working memory, and no backup disk (`TinyForge`).
- **Why It Is Hard:** One early `128 x 128` image layer with `16` channels needs `128 * 128 * 16 = 262,144` bytes and crashes at byte `256,001`.
- **Physical Fix 1:** Process early image layers in `4 x 4` pixel squares (`4 * 4 * 16 = 256` bytes at a time) instead of the whole image.
- **Physical Fix 2:** Compile fixed machine code that reuses the same small scratch memory in place.
- **Hard Limit:** `boundary_constraint`.

<!-- Speaker Notes: On a bare-metal microcontroller there is no swap disk. One byte over 256 KB is an instant crash. Slicing early image layers into 4x4 squares cuts peak working memory enough to fit. -->

---

# Fast 900 GB/s Intra-Server Wires Must Hold Layer Sums While Slow Cables Carry Stage Handoffs

- **Problem:** Training stores each fixed number, its step correction, and update history (~`16` bytes per number, or `16 GB` per billion numbers), overflowing one chip (`ClusterCoPilot`).
- **Why It Is Hard:** Wires inside one server (`900 GB/s` on H100, `1800 GB/s` on B200) run **18x–36x faster** than cables between servers (`50 GB/s`).
- **Physical Fix 1:** Keep frequent layer-by-layer sums strictly inside one server's fast `900 GB/s` wires.
- **Physical Fix 2:** Send only slower stage handoffs and split update tables across `50 GB/s` inter-server cables.
- **Hard Limit:** `waiting_or_movement` and `boundary_constraint`.

<!-- Speaker Notes: Placement follows wire speed. If you put frequent per-layer sums over 50 GB per second cross-server cables, every chip in the cluster sits idle waiting for network packets. -->

---

# Higher Frame Compression Cuts All-Pairs Image Checks 256x to Fit 32 GB Consumer GPUs

- **Problem:** Comparing every piece of an image to every other piece grows as `N * N`; `4,096` pieces require `16,777,216` pair checks (`FastGen`).
- **Why It Is Hard:** Simply shrinking resolution or dropping frames blurs sharp edges and creates video flicker.
- **Physical Fix 1:** Compress each frame `32x` instead of `8x` before running the generator, cutting `4,096` pieces down to `256` and pairs to `65,536` (**256x** fewer).
- **Physical Fix 2:** Replace all-pairs checks with linear-time or distance-decaying sparse checks.
- **Hard Limit:** `waiting_or_movement`.

<!-- Speaker Notes: Cutting piece count by 16x cuts quadratic pair checks by 256x because 16 times 16 equals 256. That is what lets high-resolution generation fit inside a 32 GB consumer GPU like the RTX 5090. -->

---

# Seven Stop-on-error Pre-launch Gates and Automatic Small-test undo Protect Live Hardware

- **Stop-on-error Pre-launch:** Checks 7 safety oversight gates before authorizing production execution; any missing gate returns `BLOCKED_FOR_PRODUCTION_ACCEPTANCE`.
- **Governed Small live tests:** Snapshots live serving state, applies candidate thresholds, and probes real wait time.
- **Automatic Rollback:** If wait time breaches the cap, RooflineOS immediately restores the prior policy and logs a verified source fingerprint receipt.
- **Cross-Plane Loop:** Atlas sends `?handoff_b64=` plans to RooflineOS; RooflineOS sends `?drift_b64=` breach proposals back to Atlas `/blind`.

<!-- Speaker Notes: Planning math is never allowed to silently modify production traffic. Every policy change snapshots first, probes wait time, rolls back automatically on breach, and routes drift to a human reviewer. -->

---

# Over 2027–2031, Wider 8 TB/s Wires and Block 4-Bit Silicon Outpace Raw Calculator Gains

- **Wire Speed & 4-Bit Native Chips:** Memory wires jump from `3.35 TB/s` (`h100_sxm_80gb`) to `8.00 TB/s` (`b200_192gb`), pairing with native 4-bit scaling per `16` numbers.
- **Inter-Server Links:** Fast intra-server buses (`1,800 GB/s`) outpace cross-server cables (`50 GB/s`), forcing multi-chip placement compilers to become mandatory.
- **Edge & Sensor Silicon:** Fixed-memory compilers push `256 KB` microcontrollers into `4 x 4` tiled vision and audio on battery power.
- **What Stalls:** Pure calculator speedups without matching wire width leave single-user word speed stuck near `0.34%` to `0.36%` chip use.
- **Settling Test:** Measure single-user words per second and 99th-percentile wait time at `24+` live users; flat speed under faster math proves wire saturation.

<!-- Speaker Notes: Over the next three to five years, silicon gains come from wider memory wires, per-block four-bit number formats, and smarter placement across fast and slow cables. Faster raw math alone cannot lift single-user speed. -->

---

# Hardware Compilers That Cut Serving Fleets 3x Pay Back Software Fees in Weeks

- **Who Pays:** Cloud serving fleets, private company clusters, consumer GPU developers, and battery-powered industrial sensor makers.
- **Plain Unit Economics:** Suppose a `100`-chip cluster rents at `$3` per chip-hour (`$300` per hour, or `$216,000` per month). Cutting wire data `4x` and separating prompt pools can serve `3x` more users per chip, saving `$144,000` monthly.
- **Build vs. Buy:** Buying raw chips is table stakes; durable value sits in placement compilers, safe small live test rollbacks, and outlier-protected 4-bit workflows.
- **Open vs. Proprietary Lasting Advantages:** Open chip specs are public; proprietary lasting advantages hold in cross-chip live readings, verified pre-launch gates, and automated rollback logs.
- **Concrete Product Wedges:** Hardware-aware serving routers (`ElasticServe`), 4-bit conversion kits (`BitSmith`), `256 KB` edge compilers (`TinyForge`), and multi-server cluster planners (`ClusterCoPilot`).

<!-- Speaker Notes: Hardware teams pay directly for measurable chip savings. Any tool that turns a 100-chip serving bill into a 35-chip serving bill with automated wait-time rollback pays for itself in weeks. -->

---

# What This Hardware Track Does Not Prove Yet — And Which Live Gates Stay on Hold

- **No Live GPU Cluster Acceptance Yet (`claims_allowed: false`):** All catalog math and small live tests are verified in local local laptop rehearsal; live NVIDIA hardware accuracy check remains on `HOLD`.
- **No Production OIDC Identity Provider Connected:** External operator/reviewer sign-in remains on `HOLD` (ready via `verify_oidc_readiness.py`).
- **No Auto-Promoted Claims:** Only independent human review in `/blind` may flip `claims_allowed` to `true`.

<!-- Speaker Notes: Everything in software—the physics models, SQLite WAL signed record book, security headers, Prometheus metrics, and live Chromium E2E—is verified. Live external silicon, identity, and human sign-off stay honestly marked HOLD until attached. Thank you. -->
