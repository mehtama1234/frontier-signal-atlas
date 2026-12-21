---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Why Fast AI Chips Sit Empty
## Hardware First Principles & The Five Real Fixes

- Grounded in MIT 6.5940 & RooflineOS (`mit-65940-efficient-ai-concepts-research`)
- Covers **6** pinned chips and **5** hardware families
- **No analogies. No unexplained acronyms. No invented benchmarks.**
- **Review Gate:** `claims_allowed: false` | `execution_authorized: false`

<!-- Speaker Notes: Welcome to the hardware systems track. Most people assume AI is slow because multiplying billions of numbers is hard for a computer. In reality, multiplying is the easy part. Today we will trace what physically happens inside real silicon, starting from zero background. -->

---

# What Physically Happens When AI Writes One Word

- An AI text program stores billions of fixed numbers (weights).
- Inside an AI chip, those numbers sit in a large storage area.
- A fast calculator sits next to it, connected by wires.
- Writing **one** word requires moving all those billions of numbers across the wires, multiplying them once, and picking one word.
- Writing the next word repeats the entire wire transfer from scratch.

<!-- Speaker Notes: Keep this physical picture in your head for the entire talk. Storage area. Wires. Fast calculator. Every single word forces a full trip across the wires. -->

---

# Real Catalog Numbers: Why the Calculator Sits Idle

| Chip | Peak Math (TFLOP/s) | Wire Speed (TB/s) | Balance Point (Ops/Byte) | Single-Word Use |
| --- | ---: | ---: | ---: | ---: |
| `h100_sxm_80gb` | 989.0 | 3.35 | 295.22 | **0.34%** |
| `b200_192gb` | 2250.0 | 8.00 | 281.25 | **0.36%** |
| `rtx_5090_32gb` | 419.0 | 1.79 | 234.08 | **0.43%** |
| `apple_m4_max_128gb` | 54.0 | 0.546 | 98.90 | **1.01%** |
| `jetson_thor_128gb` | 250.0 | 0.273 | 915.75 | **0.11%** |
| `cortex_m7_256kb` | 0.0005 | 0.002 | 0.25 | **100.0%** |

- On `h100_sxm_80gb`, the calculator sits empty **99.66%** of the time for one user.
- **What flips it:** Serving many users together reuses each wire trip across many answers.

<!-- Speaker Notes: Look at the last column. These are deterministic catalog calculations from RooflineOS, not fabricated benchmarks. On H100, single-word writing uses 0.34 percent of peak math speed. On tiny Cortex-M7, math is tiny and the 256 KB working memory cap is the real wall. -->

---

# Fix 1: Serving Live Users (`ElasticServe`)

- **Problem:** Reserving one huge memory slab per chat wastes space; long prompts freeze other users.
- **Physical Fix 1:** Split saved chat notes into small fixed 16-word blocks so free space is shared.
- **Physical Fix 2:** Put long prompt reading and one-word writing on separate chip pools.
- **Physical Fix 3:** Guess extra words ahead only when few users are active; turn guessing off at `24` users on H100 (`28` on B200) before the calculator fills up.
- **Hard Limit:** `waiting_or_movement` and `feedback_or_delay`.

<!-- Speaker Notes: Notice the cutoff rule. Guessing extra words speeds up low traffic because the calculator is idle. Once 24 users fill the H100 calculator, extra guesses only create a line and slow everyone down. -->

---

# Fix 2: Shrinking Stored Numbers (`BitSmith`)

- **Problem:** Moving 16 binary digits per weight fills the wires.
- **Why It Is Hard:** 1% of channels carry numbers 50x larger than normal; one shared 4-bit scale crushes the other 99% to zero.
- **Physical Fix 1:** Shift scale from huge inputs onto weights before rounding (`SmoothQuant` / `AWQ`).
- **Physical Fix 2:** Move the worst spikes into a tiny separate 16-bit side list (`SVDQuant`) or scale every 16 numbers separately (`NVFP4`).
- **Hard Limit:** `information` and `waiting_or_movement`.

<!-- Speaker Notes: Cutting 16 bits to 4 bits cuts wire traffic by four. The entire game is protecting the tiny fraction of giant numbers so they do not ruin the rounding grid for normal weights. -->

---

# Fix 3: Tiny Edge & Sensor Chips (`TinyForge`)

- **Problem:** A sensor chip (`cortex_m7_256kb`) has **1 MB** storage but only **256 KB** working memory.
- **Why It Is Hard:** Early image layers build huge temporary pixel tables that crash the chip at byte 256,001.
- **Physical Fix 1:** Process the first image layers in small `4x4` pixel squares instead of the whole image at once.
- **Physical Fix 2:** Compile fixed machine code that overwrites temporary buffers in place.
- **Hard Limit:** `boundary_constraint`.

<!-- Speaker Notes: On a bare-metal microcontroller there is no swap disk. One byte over 256 KB is an instant crash. Slicing early image layers into 4x4 squares cuts peak working memory enough to fit. -->

---

# Fix 4: Multi-Chip Training Clusters (`ClusterCoPilot`)

- **Problem:** Training stores weights, gradients, and optimizer tables (~16 GB per billion numbers), overflowing one chip.
- **Why It Is Hard:** Wires inside one server (`900 GB/s` on H100, `1800 GB/s` on B200) are **18x–36x faster** than cables between servers (`50 GB/s`).
- **Physical Fix 1:** Keep frequent layer-by-layer sums strictly inside one server's fast wires.
- **Physical Fix 2:** Send only slower stage handoffs and split optimizer storage across inter-server cables.
- **Hard Limit:** `waiting_or_movement` and `boundary_constraint`.

<!-- Speaker Notes: Placement follows wire speed. If you put frequent per-layer synchronization over 50 GB per second cross-server cables, every GPU in the cluster sits idle waiting for network packets. -->

---

# Fix 5: Fast Image & Video Generation (`FastGen`)

- **Problem:** High-resolution images and video create tens of thousands of pieces; comparing every piece to every other piece grows as `N^2`.
- **Why It Is Hard:** Simply shrinking resolution or dropping frames blurs edges and causes flicker.
- **Physical Fix 1:** Compress each frame `32x` instead of `8x` before running the generator, cutting pairs by **256x**.
- **Physical Fix 2:** Replace all-to-all comparisons with linear-time or distance-decaying sparse comparisons.
- **Hard Limit:** `waiting_or_movement`.

<!-- Speaker Notes: Cutting token count by 16x cuts quadratic pair comparisons by 256x. That is what lets high-resolution generation fit inside a 32 GB consumer GPU like the RTX 5090. -->

---

# Safety Before Actuation: Fail-Closed Preflight & Rollback

- **Fail-Closed Preflight:** Checks 7 governance gates before authorizing production execution; any missing gate returns `BLOCKED_FOR_PRODUCTION_ACCEPTANCE`.
- **Governed Canary Rollout:** Snapshots live serving state, applies candidate thresholds, and probes real latency.
- **Automatic Rollback:** If latency breaches the cap, RooflineOS immediately restores the prior policy and logs a SHA-256 receipt.
- **Cross-Plane Loop:** Atlas sends `?handoff_b64=` plans to RooflineOS; RooflineOS sends `?drift_b64=` breach proposals back to Atlas `/blind`.

<!-- Speaker Notes: Planning math is never allowed to silently modify production traffic. Every policy change snapshots first, probes latency, rolls back automatically on breach, and routes drift to a human reviewer. -->

---

# What This Hardware Keynote Does Not Show

- **No Live GPU Cluster Acceptance Yet (`claims_allowed: false`):** All catalog math and canary rollouts are verified in local Zero-GPU rehearsal; live NVIDIA hardware calibration remains on `HOLD`.
- **No Production OIDC Identity Provider Connected:** External operator/reviewer sign-in remains on `HOLD` (ready via `verify_oidc_readiness.py`).
- **No Auto-Promoted Claims:** Only independent human review in `/blind` may flip `claims_allowed` to `true`.

<!-- Speaker Notes: Everything in software—the physics models, SQLite WAL ledger, security headers, Prometheus metrics, and live Chromium E2E—is verified. Live external silicon, identity, and human sign-off stay honestly marked HOLD until attached. Thank you. -->
