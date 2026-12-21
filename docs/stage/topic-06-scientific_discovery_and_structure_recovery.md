---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Scientific Discovery & Structure Recovery
## Finding Exact Rules, True Curvature, and Unbreakable Counts

- **Topic 06** | **3** source-pinned frontier subtopics
- **Hard Limits Covered:** `information` (2) · `boundary_constraint` (1)
- **Anchor Repositories:** `eigensteve-concepts-research`, `gravity-light-course-concepts-research`, `topology-geometry-course-concepts-research`
- **Review Gate:** `claims_allowed: false` (human verification required before final approval)

<!-- Speaker Notes: Welcome to Topic 6 on scientific discovery and structure recovery. Instead of settling for opaque prediction models, these three methods recover short physical formulas, intrinsic surface curvature, and exact global counts. Every slide is pinned to a real source hash and stays at claims_allowed: false until human review. -->

---

# Start From Zero: Finding Structure Inside Raw Data

- Sensors record streams of numbers from motion, wind, or gravity.
- A dense prediction model can forecast the next reading without explaining why it happens.
- Science needs compact rules that hold even when you change measuring grids or bend a surface smoothly.
- Three questions drive this field:
  1. Which few terms actually control how a measured quantity changes?
  2. How do you detect true bending without stepping outside the space?
  3. Which global totals stay locked no matter how you smooth a local flow?

<!-- Speaker Notes: Let us start from zero background. Recording sensor data is easy; extracting a short law that survives new conditions is hard. These three questions separate real physical structure from fragile curve fitting. -->

---

# 1. Sparse Symbolic & Equation Discovery from Noisy Measurements

- **Problem:** Dense prediction models fit sensor streams well, yet hide the exact physical rule inside millions of weights.
- **What Changes:** Sparse regression tests a menu of simple math terms and penalizes every extra term kept in the rate equation.
- **Why It Works:** Charging a cost for each active term stops the fit from absorbing random sensor noise into fake coefficients.
- **Hard Limit (`information`):** Noisy time derivatives or a missing true term in the candidate menu destroy rule recovery.
- **Disproof Test:** Add realistic sensor noise or drop one true nonlinear term; if the fit still recovers the exact law, this limit fails.
- **Source Pin:** `eigensteve-concepts-research` · `analysis/deep/sindy.json` · SHA-256 `ab9814673dc6f37f3bf0e6095499b1409b149fc6fca0945e8f50fb4d20d69e91`

*Visual Cue: 2.5D Isometric Cutaway — Noisy Sensor Stream → Candidate Term Filter → Three Active Terms.*

<!-- Speaker Notes: Clean simulated systems recover exact formulas easily. Real factory and lab sensors carry noise and unmeasured disturbances. When you take slopes of noisy numbers, noise amplifies fast and tricks sparse regression into picking wrong terms unless you filter carefully and build the right term menu. -->

---

# 2. Coordinate-Free Geometric Invariants in Physics & Scientific ML

- **Problem:** Raw grid numbers mix true surface bending with arbitrary choices of how you drew the grid or accelerated your frame.
- **What Changes:** Track whether two neighboring straightest paths drift closer together or farther apart instead of watching one lone path.
- **Why It Works:** A uniform push moves nearby free-falling objects together, while changing spacing between two paths isolates true intrinsic curvature.
- **Hard Limit (`information`):** A single point looks flat, so detecting curvature requires a nonzero distance or travel span for drift to grow.
- **Disproof Test:** If two neighboring straightest paths on a sphere stay equally spaced across latitudes, geodesic deviation does not measure curvature.
- **Source Pin:** `gravity-light-course-concepts-research` · `analysis/deep/curvature-geodesic-deviation.json` · SHA-256 `21034f6b72b0935fec5d5319653bdd41da60093b737aa150ca965c88b812f4ed`

*Visual Cue: 2.5D Isometric Cutaway — Curved Surface Slab → Two Neighboring Paths Converging Over Distance.*

<!-- Speaker Notes: Many scientific machine learning models train directly on raw coordinate tables. That mixes frame acceleration with true geometry. Tracking the relative drift between two nearby free-falling paths strips away coordinate artifacts and measures only intrinsic curvature. -->

---

# 3. Topological Bookkeeping & Formal Invariant Verification

- **Problem:** Searching by trial and error for a smooth global flow with zero calm spots wastes work when the shape forbids it.
- **What Changes:** Count the signed spin number around each isolated zero and compare their total against the closed surface invariant.
- **Why It Works:** Every smooth local change leaves the total signed spin sum fixed, proving impossibility directly without testing formulas.
- **Hard Limit (`boundary_constraint`):** A closed sphere locks the signed spin total to 2, so no local edit can erase the last calm spot.
- **Disproof Test:** Construct a smooth tangent arrow field on a closed sphere with zero calm spots; doing so refutes the Poincare-Hopf law.
- **Source Pin:** `topology-geometry-course-concepts-research` · `analysis/deep/poincare-hopf.json` · SHA-256 `e7cdb820926e3bcd4aed4390abdd0b99aaad040990dc8b99b0070d5fdbcb526a`

*Visual Cue: 2.5D Isometric Cutaway — Closed Sphere Flow → Locked Calm Points Summing to Two.*

<!-- Speaker Notes: Global shape sets hard arithmetic rules that local edits cannot break. On a sphere, the signed counts of calm spots must sum to two, whereas on a donut surface they sum to zero. This bookkeeping gives instant impossibility proofs, though it never tells you the exact coordinates of a defect. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics remain in `draft_awaiting_meaning_review` pending independent human verification.
- **No Unfiltered Industrial Telemetry Benchmarks:** Sparse recovery works cleanly on simulated data; noisy factory sensors still require custom filtering and domain libraries.
- **No Exact Defect Localization:** Topological invariants prove total defect counts on smooth surfaces, not where messy real-world defects appear.
- **Pinned Anchor Repositories:**
  - `eigensteve-concepts-research` (`analysis/deep/sindy.json`)
  - `gravity-light-course-concepts-research` (`analysis/deep/curvature-geodesic-deviation.json`)
  - `topology-geometry-course-concepts-research` (`analysis/deep/poincare-hopf.json`)

<!-- Speaker Notes: Always close by naming what the evidence does not cover. These three methods give sharp structural checks under clear mathematical assumptions, while real noisy sensors and unreviewed drafts remain explicitly gated at claims_allowed: false. Thank you. -->
