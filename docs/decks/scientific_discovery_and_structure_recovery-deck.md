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

<!-- Speaker Notes: Welcome to the topic deck for Scientific Discovery & Structure Recovery. We cover 3 pinned subtopics anchored to 3 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Scientific Discovery & Structure Recovery

### Plain-English Topic Primer (Zero Background Needed)

Scientists want more than a black-box guess; they want short, exact math equations that hold across new experiments and different measurement units. This topic studies how programs extract clean physical laws from noisy sensor readings while respecting rules that stay true regardless of how you rotate or measure the system. Checking that a proposed formula stays consistent across coordinate changes prevents the program from memorizing sensor noise. Every proposed law still needs an experiment that can prove it wrong.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Sparse Symbolic & Equation Discovery from Noisy Measurements | `deploying` | `information` |
| 2 | Coordinate-Free Geometric Invariants in Physics & Scientific ML | `emerging` | `information` |
| 3 | Topological Bookkeeping & Formal Invariant Verification | `inflecting` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`eigensteve-concepts-research`, `gravity-light-course-concepts-research`, `topology-geometry-course-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 3 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (2), `boundary_constraint` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Scientific Discovery & Structure Recovery so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (2 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `topological` | Describing global shape properties—such as holes or disconnected loops—that stay unchanged even when you stretch or bend coordinates smoothly. |
| `formal verification` | Using machine-checked mathematical proofs to guarantee that critical code satisfies its safety rules for every allowed input. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Scientific Discovery & Structure Recovery slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/3: Sparse Symbolic & Equation Discovery from Noisy Measurements
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `eigensteve-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can you pull a short, readable physical rule out of raw measurements instead of a black box you cannot inspect?
- **When This Answer Flips:** If the true block is missing from your menu, you can never find it. If measurements are too noisy or too slow to judge how fast things change, fake blocks sneak into the rule.
- **What Actually Changes:** Replace dense black-box next-step predictors with sparse regression over a curated menu of candidate basis terms. Charging a penalty for every nonzero term kept in the rate-of-change equation.
- **Why the Mechanism Works:** Penalizing extra candidate terms prevents the fit from absorbing measurement noise into spurious coefficients. This leaves only the small set of active terms that actually drive each state's rate of change.
- **Fundamental Limit (`information` — Information Limit):** It confronts an information limit: raw trajectories carry finite signal-to-noise information, so estimating rates of change from noisy or slow samples. Or omitting the true basis function from the menu—destroys identifiability of the underlying law.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (SINDy), control extensions (SINDYc). In addition, weak-form integral formulations to recover compact governing equations from measured trajectories without black-box neural weights.
  - *Industrial Lab:* Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs). Testing whether integral weak forms and ensembled thresholding can survive sensor noise, slow sampling, and unobserved actuation.
  - *Industry:* Engineering teams in fluid dynamics, chemical reactors, structural vibration. In addition, model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection, parameter studies, and trajectory optimization.
  - *Gap Diagnosis:* Clean simulated runs like the Lorenz system recover exact equations. Yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that easily inject false terms into the sparse fit.
- **Disproof Test:** If adding realistic sensor noise or omitting a required nonlinear term from the candidate library causes sparse regression to drop true terms or select fake ones. Even when training error stays small—then sparse library recovery fails without cleaner rates or a better library.
- **SHA-256 Source Pin:** `ab9814673dc6f37f3bf0e6095499b1409b149fc6fca0945e8f50fb4d20d69e91` (`eigensteve-concepts-research` -> `analysis/deep/sindy.json`)

<!-- Speaker Notes: Direct system explanation for Sparse Symbolic & Equation Discovery from Noisy Measurements: First measure how fast each quantity changes over time. Then write a fixed menu of simple building blocks and charge a fee for every block you keep. Because real rules are short, charging for each block strips away noise and leaves the true rule behind. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: ab9814673dc6f37f... (claims_allowed: false). -->

---

# Subtopic 2/3: Coordinate-Free Geometric Invariants in Physics & Scientific ML
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `gravity-light-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can you tell whether the ground or space you live in is curved without ever stepping outside to look at it?
- **When This Answer Flips:** If you only check a tiny patch or a uniform pull that moves everything alike, the gap shows no drift and the space looks flat. You need enough distance or travel time for the drift to show.
- **What Actually Changes:** Measure curvature through the relative convergence or divergence of two neighboring straightest paths rather than inspecting a single trajectory or relying on an outside coordinate grid.
- **Why the Mechanism Works:** A uniform field or accelerated coordinate frame shifts every nearby object together and disappears in free fall. In contrast, the changing gap between two separated free-fall paths isolates genuine intrinsic curvature that cannot be transformed away.
- **Fundamental Limit (`information` — Information Limit):** It reflects an information limit. At a single point or across a tiny patch, local flatness hides curvature completely. As a result, extracting curvature information requires a nonzero spatial baseline or long enough travel for relative drift to accumulate.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X). This shows that tidal relative acceleration between neighboring free-fall paths is coordinate-free and observable without leaving the space.
  - *Industrial Lab:* Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators. As a result, models do not confuse arbitrary coordinate grids with real physical fields.
  - *Industry:* Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation. Rely on differential measurements across separated baselines because a single local point looks flat.
  - *Gap Diagnosis:* Physics formalizes coordinate-free curvature cleanly via Riemann tidal components. At the same time, many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with intrinsic curvature.
- **Disproof Test:** If two neighboring straightest paths on a curved sphere keep a constant separation regardless of latitude. Or if a uniform field produces nonzero relative convergence between side-by-side falling objects—then the geodesic-deviation measure of curvature is falsified.
- **SHA-256 Source Pin:** `21034f6b72b0935fec5d5319653bdd41da60093b737aa150ca965c88b812f4ed` (`gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json`)

<!-- Speaker Notes: Direct system explanation for Coordinate-Free Geometric Invariants in Physics & Scientific ML: Send two walkers side by side and have both move straight ahead without turning. On flat ground, the gap between them stays fixed forever. On a curved surface, that gap drifts closer or wider on its own, letting you measure the curve from inside. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 21034f6b72b0935f... (claims_allowed: false). -->

---

# Subtopic 3/3: Topological Bookkeeping & Formal Invariant Verification
**Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `topology-geometry-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can you move a swirl around on a round globe, yet never comb the whole globe smooth with no calm spots?
- **When This Answer Flips:** Change the shape to a donut and the locked count drops to zero, so a smooth pattern with no calm spots becomes possible. Also, the locked count never tells you where on the globe a calm spot sits.
- **What Actually Changes:** Replace brute-force searching for a defect-free global flow with integer index bookkeeping around isolated zeros, summing their signed winding numbers against the surface's Euler characteristic.
- **Why the Mechanism Works:** Because every smooth deformation preserves the total signed spin sum. Checking whether the surface's Euler characteristic is nonzero immediately proves whether a zero-free field is forbidden without testing any specific formula.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** It enforces a boundary_constraint limit. The closed global shape locks the sum of all local stagnation indices to a fixed integer. Details: 2 on a sphere, 0 on a torus. As a result, no local tweaking can erase the last defect when the invariant is nonzero.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic. Details: 2 for a sphere, 0 for a torus. This gives exact impossibility proofs invariant under smooth deformation.
  - *Industrial Lab:* Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks. As a result, automated conjecture generators must satisfy global integer constraints before spending search compute on impossible constructions.
  - *Industry:* Mesh generation, graphics shading, fluid simulation. In addition, liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary conditions without inspecting every cell.
  - *Gap Diagnosis:* Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field assumptions.
- **Disproof Test:** If a smooth tangent arrow field on a closed sphere has zero stagnation points everywhere. Or if the signed winding counts around all isolated zeros sum to any integer other than 2—then the Poincare-Hopf invariant bookkeeping law is refuted.
- **SHA-256 Source Pin:** `e7cdb820926e3bcd4aed4390abdd0b99aaad040990dc8b99b0070d5fdbcb526a` (`topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json`)

<!-- Speaker Notes: Direct system explanation for Topological Bookkeeping & Formal Invariant Verification: Walk a tiny circle around each calm spot and count how many times the arrows spin around. When you add every swirl count across a closed shape, the total is locked by the shape itself. A globe locks that count to two, so a zero-free pattern cannot exist. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: e7cdb820926e3bcd... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `scientific_discovery_and_structure_recovery` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `eigensteve-concepts-research` -> `analysis/deep/sindy.json` (`ab9814673dc6f37f...`)
  - `gravity-light-course-concepts-research` -> `analysis/deep/curvature-geodesic-deviation.json` (`21034f6b72b0935f...`)
  - `topology-geometry-course-concepts-research` -> `analysis/deep/poincare-hopf.json` (`e7cdb820926e3bcd...`)
- **Companion Whitepaper:** `docs/whitepapers/scientific_discovery_and_structure_recovery.md`

<!-- Speaker Notes: Close the Scientific Discovery & Structure Recovery deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
