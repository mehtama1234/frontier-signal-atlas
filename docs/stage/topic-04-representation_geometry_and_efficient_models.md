---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Representation, Geometry & Efficient Sequence/Field Models
## A Zero-Background, First-Principles Stage Keynote

- **Topic 04** | **3** source-pinned frontier subtopics
- **Hard Limits Hit:** Waiting/Movement (1) · Sample Support (1) · Boundary Constraint (1)
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 4: Representation, Geometry, and Efficient Sequence and Field Models. Before any AI program can calculate an answer, it must turn words, 3D molecules, or curved motion into lists of numbers. How we structure those numbers decides whether the system stalls on wires, starves for examples, or drifts off course. -->

---

# Start From Zero: Turning the World Into Lists of Numbers

- Every AI program converts text, 3D shapes, or moving systems into stored lists of numbers.
- Choosing the wrong number layout wastes memory bandwidth, training examples, or prediction steps.
- Letting every word read every earlier word stops fading memory, yet expands memory traffic on long text.
- Ignoring 3D rotation rules forces a program to re-learn the same molecule from thousands of angles.
- Tracking derived combinations of raw measurements can turn curved motion into straight-line updates.
- Every representation trades off wire speed, data requirements, and finite cutoff limits.

<!-- Speaker Notes: Start from zero background. Representation is not a cosmetic choice. The coordinate layout you choose directly determines which of the six hard walls—memory wires, missing samples, or finite truncation boundaries—will stop your system first. -->

---

# 1. Long-Context Attention & Hardware Memory-Movement Walls

- **Problem:** Why did letting every word read every earlier word fix fading memory yet slow down long documents?
- **What Changes:** Transformers replaced one-step sequential summaries with all-pairs lookup tables, then added tiling and shared history tables.
- **Why It Works:** Direct lookup fetches distant facts in one hop, while tiling and sharing cut slow memory transfers to fast chip cores.
- **Hard Limit:** `waiting_or_movement` — Longer text expands stored history fetched per generated word, leaving calculators idle waiting on wires.
- **Disproof Test:** Doubling context length leaves per-token decode time flat while chip math utilization stays near hardware peak.
- **Evidence Pin:** `stanford-course-concepts-research :: analysis/lectures/cme295-01.md` · SHA-256 `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Expanding Key-Value History Bank → Narrow Memory Bus → Tiled Fast On-Chip Scratchpad.*

<!-- Speaker Notes: All-pairs attention eliminated sequential memory decay by connecting every token directly. The physical price shows up at long context: every new word requires hauling the full stored history across slow chip wires unless tiling or sharing shrinks that traffic. -->

---

# 2. Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields

- **Problem:** How can a program recognize a 3D molecule from any angle without training on thousands of rotated copies?
- **What Changes:** Designers restrict every hidden layer to rotate and reorder cleanly with the input shape before producing the final label.
- **Why It Works:** Blocking functions that break known geometric symmetries shrinks the search space while keeping relative part positions intact.
- **Hard Limit:** `sample_support` — Orientations and node orderings grow exponentially, leaving most 3D poses unsupported without built-in symmetry sharing.
- **Disproof Test:** An unconstrained network with random pose augmentation matches an equivariant network on the same small labeled dataset.
- **Evidence Pin:** `ammi-geometric-deep-learning-2022 :: analysis/lectures/session-03.md` · SHA-256 `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Rotated 3D Molecular Graph → Symmetry-Preserving Layer Stack → Consistent Physical Output.*

<!-- Speaker Notes: Built-in symmetry rules stop a network from wasting data re-learning rotated versions of the same object. Note the boundary condition: if orientation itself changes the true answer, such as distinguishing the letter b from q, full rotation blindness breaks the task. -->

---

# 3. Operator Lifting & State-Space Linearization of Nonlinear Systems

- **Problem:** Can a bending, hard-to-predict system follow a straight-line rule simply by tracking a richer list of measurements?
- **What Changes:** Models lift raw states into derived measurements—such as squares, products, or learned features—and fit a linear step rule.
- **Why It Works:** Tracking derived combinations absorbs curved interaction terms so linear prediction and control work across wide operating regions.
- **Hard Limit:** `boundary_constraint` — Exact linear closure requires infinite functions, so any finite list leaks truncation error into long rollouts.
- **Disproof Test:** Expanding the lifted measurement list fails to cut multi-step rollout error or causes linear updates to diverge.
- **Evidence Pin:** `eigensteve-concepts-research :: analysis/deep/koopman-operator.json` · SHA-256 `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Curved Raw State Trajectory → Lifted Measurement Vector → Fixed Linear Matrix Step.*

<!-- Speaker Notes: Operator lifting replaces local straight-line approximations with global linear updates on a richer measurement set. Real computers must always choose a finite cutoff, however, and missing observables leak error whenever the dynamics leave that finite subspace. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Live Hardware Kernel Benchmarks:** Memory-movement and attention trade-offs come from pinned lecture analyses, not custom GPU profiling runs.
- **No Universal Symmetry or Closure Guarantee:** Rotation invariance fails on orientation-sensitive tasks, and finite lifted lists fail when physics shifts.
- **Pinned Anchor Repositories:** `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, and `eigensteve-concepts-research`.

<!-- Speaker Notes: We end with the honest boundary of the evidence. Representation design can cut memory traffic, shrink sample needs, and linearize dynamics, yet every claim stays gated at claims_allowed: false until independent human review. Thank you. -->
