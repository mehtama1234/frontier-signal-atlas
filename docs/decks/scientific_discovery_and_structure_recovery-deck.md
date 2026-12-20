---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Scientific Discovery & Structure Recovery
## Frontier Topic Conference Deck (`scientific_discovery_and_structure_recovery`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (2), `boundary_constraint` (1)
- **Maturity Distribution:** `deploying` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Scientific Discovery & Structure Recovery. We cover 3 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Scientific Discovery & Structure Recovery

In everyday terms, **Scientific Discovery & Structure Recovery** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Sparse Symbolic & Equation Discovery from Noisy Measurements | `deploying` | `information` |
| 2 | Coordinate-Free Geometric Invariants in Physics & Scientific ML | `emerging` | `information` |
| 3 | Topological Bookkeeping & Formal Invariant Verification | `inflecting` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`eigensteve-concepts-research`, `gravity-light-course-concepts-research`, `topology-geometry-course-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (2), `boundary_constraint` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Scientific Discovery & Structure Recovery in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Sparse Symbolic & Equation Discovery from Noisy Measurements
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `eigensteve-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can you pull a short, readable physical rule out of raw measurements instead of a black box you cannot inspect?
- **Why It Is Hard:** If the true block is missing from your menu, you can never find it. If measurements are too noisy or too slow to judge how fast things change, fake blocks sneak into the rule.
- **Why the Mechanism Works:** Penalizing extra candidate terms prevents the fit from absorbing measurement noise into spurious coefficients, leaving only the small set of active terms that actually drive each state's rate of change.
- **Fundamental Limit (`information`):** It confronts an information limit: raw trajectories carry finite signal-to-noise information, so estimating rates of change from noisy or slow samples—or omitting the true basis function from the menu—destroys identifiability of the underlying law.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (SINDy), control extensions (SINDYc), and weak-form integral formulations to recover compact governing equations from measured trajectories without black-box neural weights.
  - *Industrial Lab:* Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise, slow sampling, and unobserved actuation.
  - *Industry:* Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection, parameter studies, and trajectory optimization.
  - *Gap Diagnosis:* Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that easily inject false terms into the sparse fit.
- **Disproof Test:** If adding realistic sensor noise or omitting a required nonlinear term from the candidate library causes sparse regression to drop true terms or select fake ones—even when training error stays small—then sparse library recovery fails without cleaner rates or a better library.
- **SHA-256 Source Pin:** `ab9814673dc6f37f3bf0e6095499b1409b149fc6fca0945e8f50fb4d20d69e91` (`eigensteve-concepts-research` -> `analysis/deep/sindy.json`)

<!-- Speaker Notes: Everyday picture for Sparse Symbolic & Equation Discovery from Noisy Measurements: Imagine listening to a kitchen recipe only by tasting samples over time: instead of writing a ten-page essay about every crumb, you keep a spice rack of candidate ingredients and charge yourself a fee for each spice until only the three real ingredients remain. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: ab9814673dc6f37f... (claims_allowed: false). -->

---

# Subtopic 2/3: Coordinate-Free Geometric Invariants in Physics & Scientific ML
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `gravity-light-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can you tell whether the ground or space you live in is curved without ever stepping outside to look at it?
- **Why It Is Hard:** If you only check a tiny patch or a uniform pull that moves everything alike, the gap shows no drift and the space looks flat. You need enough distance or travel time for the drift to show.
- **Why the Mechanism Works:** A uniform field or accelerated coordinate frame shifts every nearby object together and disappears in free fall, whereas the changing gap between two separated free-fall paths isolates genuine intrinsic curvature that cannot be transformed away.
- **Fundamental Limit (`information`):** It reflects an information limit: at a single point or across a tiny patch, local flatness hides curvature completely, so extracting curvature information requires a nonzero spatial baseline or long enough travel for relative drift to accumulate.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X), showing that tidal relative acceleration between neighboring free-fall paths is coordinate-free and observable without leaving the space.
  - *Industrial Lab:* Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators so models do not confuse arbitrary coordinate grids with real physical fields.
  - *Industry:* Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across separated baselines because a single local point looks flat.
  - *Gap Diagnosis:* Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with intrinsic curvature.
- **Disproof Test:** If two neighboring straightest paths on a curved sphere keep a constant separation regardless of latitude—or if a uniform field produces nonzero relative convergence between side-by-side falling objects—then the geodesic-deviation measure of curvature is falsified.
- **SHA-256 Source Pin:** `21034f6b72b0935fec5d5319653bdd41da60093b737aa150ca965c88b812f4ed` (`gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json`)

<!-- Speaker Notes: Everyday picture for Coordinate-Free Geometric Invariants in Physics & Scientific ML: Two hikers start side by side on the equator and walk straight north without ever turning: on a round globe their gap shrinks from 100 kilometers to zero at the pole, revealing the Earth's curve from the ground alone. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 21034f6b72b0935f... (claims_allowed: false). -->

---

# Subtopic 3/3: Topological Bookkeeping & Formal Invariant Verification
**Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `topology-geometry-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can you move a swirl around on a round globe, yet never comb the whole globe smooth with no calm spots?
- **Why It Is Hard:** Change the shape to a donut and the locked count drops to zero, so a smooth pattern with no calm spots becomes possible. Also, the locked count never tells you where on the globe a calm spot sits.
- **Why the Mechanism Works:** Because every smooth deformation preserves the total signed spin sum, checking whether the surface's Euler characteristic is nonzero immediately proves whether a zero-free field is forbidden without testing any specific formula.
- **Fundamental Limit (`boundary_constraint`):** It enforces a boundary_constraint limit: the closed global shape locks the sum of all local stagnation indices to a fixed integer (2 on a sphere, 0 on a torus), so no local tweaking can erase the last defect when the invariant is nonzero.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus), giving exact impossibility proofs invariant under smooth deformation.
  - *Industrial Lab:* Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on impossible constructions.
  - *Industry:* Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary conditions without inspecting every cell.
  - *Gap Diagnosis:* Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field assumptions.
- **Disproof Test:** If a smooth tangent arrow field on a closed sphere has zero stagnation points everywhere—or if the signed winding counts around all isolated zeros sum to any integer other than 2—then the Poincare-Hopf invariant bookkeeping law is refuted.
- **SHA-256 Source Pin:** `e7cdb820926e3bcd4aed4390abdd0b99aaad040990dc8b99b0070d5fdbcb526a` (`topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json`)

<!-- Speaker Notes: Everyday picture for Topological Bookkeeping & Formal Invariant Verification: Try combing all the hair on a round tennis ball flat with no cowlicks or swirls: you can push a swirl to the other side, but the round ball always forces at least one calm or swirling spot to remain. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: e7cdb820926e3bcd... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `scientific_discovery_and_structure_recovery` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `eigensteve-concepts-research` -> `analysis/deep/sindy.json` (`ab9814673dc6f37f...`)
  - `gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json` (`21034f6b72b0935f...`)
  - `topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json` (`e7cdb820926e3bcd...`)
- **Companion Whitepaper:** `docs/whitepapers/scientific_discovery_and_structure_recovery.md`

<!-- Speaker Notes: Close the Scientific Discovery & Structure Recovery deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
