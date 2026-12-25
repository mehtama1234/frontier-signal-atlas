---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Short Physical Laws, Paired-Path Checks, and Surface Totals Beat Unreadable Curve Fitting
## Explicit term cutoffs, two-path gap drift, and locked integer sums expose structure noise hides

- How sparse term selection pulls clean physical equations out of noisy sensor readings.
- Why paired-path geometry stops models from breaking when measuring frames rotate or accelerate.
- How global shape totals verify structure that local checks miss.
- Where exact structure recovery beats unreadable curve fitting in science and engineering.

<!-- Speaker Notes: Welcome to this session on scientific discovery and structure recovery. Instead of settling for unreadable tables of millions of numbers, these three methods recover short physical formulas, true surface bending, and exact global counts. Every slide is pinned to a real source hash and stays at claims_allowed: false until human review. -->

---

# Millions of Stored Numbers Hide Physical Laws That Three Structural Checks Expose Directly

- Sensors record streams of numbers from motion, wind, or gravity.
- A large prediction program can guess the next reading using millions of stored numbers without showing the rule.
- Science needs short formulas that still hold when you change your measuring grid or bend a surface.
- Three concrete questions drive this field:
 1. Which 2 or 3 terms out of 20 actually control how a measured number changes?
 2. How do you detect true bending using 2 neighboring paths instead of 1?
 3. Which integer totals stay locked (2 on a sphere, 0 on a ring) under any smooth local change?

<!-- Speaker Notes: Start from zero background. Recording sensor numbers is easy; extracting a short rule that survives new conditions is hard. These three questions separate real physical structure from fragile curve fitting. -->

---

# 1. Dropping Weak Candidate Terms Recovers Three-Term Laws Until Slope Noise Multiplies 100x

- **Problem:** Fitting 20 candidate math terms to noisy sensor readings assigns tiny fake weights (like `0.004 * x*x*x`) to all 20 terms.
- **What Changes:** Sparse discovery tests a finite menu of simple terms and zeros out every coefficient below a cutoff (such as 0.05).
- **Why It Works:** Charging a penalty per kept term strips out random noise fits and leaves only the 2 or 3 real physical terms.
- **Hard Limit (`information`):** A 0.01 sensor error over a 0.01-second step creates a 1.0 slope error (100x), and missing menu terms cannot be recovered.
- **Disproof Test:** Add realistic sensor noise or drop 1 true term from the menu; if exact recovery still succeeds, this limit fails.
- **Source Pin:** `eigensteve-concepts-research` · `analysis/deep/sindy.json` · verified source fingerprint `ab9814673dc6f37f3bf0e6095499b1409b149fc6fca0945e8f50fb4d20d69e91`

*Visual Cue: 2.5D Isometric Cutaway — Noisy Sensor Stream → 20-Term Cutoff Filter → 3 Active Terms.*

<!-- Speaker Notes: Clean simulated data recovers exact formulas easily. Real factory sensors carry jitter. Dividing a 0.01 error by a 0.01-second step multiplies noise by 100x, tricking the fit unless you filter carefully and include the true terms in the menu. -->

---

# 2. Shrinking Gaps Between Two Straight Paths Separate True Bending From Room Acceleration

- **Problem:** Inside a room accelerating upward at 10 meters per second squared, 1 falling ball looks curved even in flat space.
- **What Changes:** Track the changing gap between 2 neighboring straight paths instead of watching 1 lone path on a grid.
- **Why It Works:** Two straight north paths starting 100 km apart on Earth shrink to 70.7 km at 45 degrees north and 0 km at the pole.
- **Hard Limit (`information`):** Over 1 meter on a 6,371 km globe, the gap shifts by under 0.000000001 meters, so you need nonzero distance to detect curvature.
- **Disproof Test:** If 2 straight north paths on a sphere stay 100 km apart across all latitudes, gap drift does not measure curvature.
- **Source Pin:** `gravity-light-course-concepts-research` · `analysis/deep/curvature-geodesic-deviation.json` · verified source fingerprint `21034f6b72b0935fec5d5319653bdd41da60093b737aa150ca965c88b812f4ed`

*Visual Cue: 2.5D Isometric Cutaway — Curved Globe Slab → Two Northbound Paths Shrinking From 100 km to 0 km.*

<!-- Speaker Notes: Training directly on raw coordinate tables mixes room acceleration with true bending. A uniform push moves two nearby balls together so their 100 km gap stays fixed. Only true curvature changes the gap between two neighboring straight paths. -->

---

# 3. Closed Surfaces Lock Calm-Spot Totals to Exact Integers That Local Edits Cannot Break

- **Problem:** Searching by trial and error for a smooth wind pattern on a globe with 0 calm spots wastes work when shape forbids it.
- **What Changes:** Count full arrow turns around each calm spot (+1 for a swirl, -1 for a saddle) and check their sum against the surface total.
- **Why It Works:** Every smooth local edit preserves the total sum, so a sphere stays locked at `1 + 1 = 2` (or `1 + 1 + 1 - 1 = 2`).
- **Hard Limit (`boundary_constraint`):** A closed sphere locks the signed total to 2, while a donut ring locks it to 0, so no local edit can erase the last sphere calm spot.
- **Disproof Test:** Draw a smooth arrow field on a closed sphere with 0 calm spots; doing so refutes the locked surface-sum rule.
- **Source Pin:** `topology-geometry-course-concepts-research` · `analysis/deep/poincare-hopf.json` · verified source fingerprint `e7cdb820926e3bcd4aed4390abdd0b99aaad040990dc8b99b0070d5fdbcb526a`

*Visual Cue: 2.5D Isometric Cutaway — Closed Sphere Flow → Locked Calm Points Summing to +2.*

<!-- Speaker Notes: Global shape sets hard integer rules that local edits cannot break. On a sphere, signed calm-spot counts always sum to 2, whereas on a donut ring they sum to 0. This gives instant impossibility proofs, though it never gives the exact coordinates of a calm spot. -->

---

# Next 3–5 Years: Summed Time Windows Cut 100x Slope Noise and Shift Focus to Term Menus

- **Engineering Milestones:** Equation finders will pair noisy sensor filtering with automatic term expansion, while geometry checks run inside live physics simulators.
- **Walls That Move Next:** Summed time-window equations cut the 100x slope-noise blowup, shifting the main `information` limit from raw jitter to missing candidate terms.
- **Measurable Debate Test:** Feed raw factory sensor streams into an equation finder with 1 hidden term; exact recovery without manual cleaning settles the debate.
- **What Stalls:** Unreadable curve fitters stall on out-of-range physics, and global shape counts still cannot point to the exact coordinates of a defect.

*Visual Cue: 2.5D Isometric Cutaway — Summed-Window Noise Filter → Expanding Term Menu → Verified 3-Term Physical Law.*

<!-- Speaker Notes: Over the next three to five years, equation discovery moves from clean simulations to noisy factory sensors by switching from raw slopes to summed time windows. The test that settles progress is recovering a short law from unfiltered industrial logs without manual tuning. Global shape counts remain fast impossibility checks rather than coordinate finders. -->

---

# Auditable Three-Term Plant Rules Return 4x by Preventing One $200,000 Shutdown Day

- **Who Pays:** Chemical plants, aerospace test labs, grid operators, and medical-device makers pay to replace opaque models with auditable 3-term rules.
- **Plain Unit Economics:** Suppose 1 plant outage costs $200,000 per day and a sensor-rule audit software license costs $50,000 per year. Preventing 1 outage pays back 4x in year one.
- **Where Durable Value Sits:** Open math solvers are free; durable advantage sits in curated industrial sensor libraries, verified physical term menus, and safety sign-off workflows.
- **Concrete Product Wedges:** Build-versus-buy favors buying an add-on rule checker for existing plant logs, plus geometry-safe sensor accuracy check tools for navigation teams.

*Visual Cue: 2.5D Isometric Cutaway — Plant Sensor Logs → Paid Rule-Audit Layer → $200,000 Outage Prevention Gate.*

<!-- Speaker Notes: Regulated industries cannot certify an unreadable table of millions of numbers. Buyers pay for short, auditable formulas that engineers can inspect by hand. Open math code is easy to copy, so durable business value sits in clean domain term menus, noisy sensor connectors, and compliance audit trails. -->

---

# Scope Boundary: Draft Rules Need Clean Menus and Prove Defects Exist Without Coordinates

- **No Human-Approved Production Claims (`claims_allowed: false`):** All sections remain in draft awaiting human review pending independent human verification.
- **No Unfiltered Factory Sensor Benchmarks:** Sparse recovery works cleanly on simulated data; noisy factory sensors still need custom filtering and domain menus.
- **No Exact Calm-Spot Coordinates:** Shape totals prove how many defects must exist on smooth surfaces, not where messy real-world defects sit.
- **Pinned Anchor Repositories:**
 - `eigensteve-concepts-research` (`analysis/deep/sindy.json`)
 - `gravity-light-course-concepts-research` (`analysis/deep/curvature-geodesic-deviation.json`)
 - `topology-geometry-course-concepts-research` (`analysis/deep/poincare-hopf.json`)

<!-- Speaker Notes: Always close by naming what the evidence does not cover. These three methods give sharp structural checks under clear mathematical rules, while noisy sensors and unreviewed drafts remain explicitly gated at claims_allowed: false. Thank you. -->
