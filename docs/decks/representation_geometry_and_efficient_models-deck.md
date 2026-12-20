---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Representation, Geometry & Efficient Sequence/Field Models
## Frontier Topic Conference Deck (`representation_geometry_and_efficient_models`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `boundary_constraint` (1), `waiting_or_movement` (1), `sample_support` (1)
- **Maturity Distribution:** `deploying` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Representation, Geometry & Efficient Sequence/Field Models. We cover 3 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Representation, Geometry & Efficient Sequence/Field Models

In everyday terms, **Representation, Geometry & Efficient Sequence/Field Models** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`); Sample Support Limit (`sample_support`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules forbid solutions outside a strict safe region.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Long-Context Attention & Hardware Memory-Movement Walls | `deploying` | `waiting_or_movement` |
| 2 | Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields | `inflecting` | `sample_support` |
| 3 | Operator Lifting & State-Space Linearization of Nonlinear Systems | `emerging` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, `eigensteve-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `boundary_constraint` (1), `waiting_or_movement` (1), `sample_support` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Representation, Geometry & Efficient Sequence/Field Models in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Long-Context Attention & Hardware Memory-Movement Walls
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `stanford-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why did letting every word look directly at every other word fix fading memory, yet make very long documents slow to serve?
- **Why It Is Hard:** If a document is short enough for all its notes to fit inside the chip's fast local scratchpad, the waiting disappears and direct lookup runs at full speed.
- **Why the Mechanism Works:** Direct links let any token pull information from any earlier token in a single hop without fading through dozens of sequential hand-offs, while tiling and key-value sharing cut the number of bytes shuttled between slow main memory and fast compute units.
- **Fundamental Limit (`waiting_or_movement`):** Every extra token multiplies the pairwise lookup table and expands the stored history that must be fetched at every generated word, so compute units sit idle waiting on data movement once context grows long.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every token compare its query directly against every key in one hop, yet that all-pairs score table grows quadratically with token count.
  - *Industrial Lab:* Systems and architecture labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention kernels, grouped-query sharing, and hybrid recurrent-attention blocks so accelerators spend cycles computing rather than hauling data from main memory.
  - *Industry:* Cloud inference providers deploy paged key-value caches, prefix caching, and quantized context windows to serve long-document coding and agent workloads, where time-to-first-token and per-token decode latency are dominated by memory bandwidth rather than raw arithmetic throughput.
  - *Gap Diagnosis:* Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory tiers becomes the primary bottleneck.
- **Disproof Test:** If doubling the context length of a decoder model leaves per-token decode latency flat while arithmetic utilization stays near hardware peak, then memory movement of the stored history is no longer the limiting wall.
- **SHA-256 Source Pin:** `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c` (`stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md`)

<!-- Speaker Notes: Everyday picture for Long-Context Attention & Hardware Memory-Movement Walls: Picture a librarian answering a question by pulling every single book from a distant warehouse onto a tiny desk for each new sentence: having direct access to every book prevents telephone-game memory loss, but walking back and forth to the warehouse eats all the time. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 715a9984f5decbb8... (claims_allowed: false). -->

---

# Subtopic 2/3: Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields
**Maturity:** `inflecting` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `ammi-geometric-deep-learning-2022` | `claims_allowed: false`

- **Why It Is a Problem:** How can a learner recognize a 3D shape or molecule from any angle without seeing thousands of rotated examples of every single one?
- **Why It Is Hard:** If the true task actually depends on orientation—like telling the letter b from the letter q—baking in full turn-blindness throws away the right answer.
- **Why the Mechanism Works:** Removing candidate functions that violate known domain symmetries shrinks the search space so far fewer labeled examples are needed to pin down the right rule, while keeping intermediate layers equivariant preserves how object parts sit relative to one another.
- **Fundamental Limit (`sample_support`):** In high-dimensional domains like 3D molecules and graphs, the number of samples needed to cover every pose and node ordering grows exponentially; without symmetry sharing, even huge datasets leave most orientations unsupported.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be equivariant—so transforming input before a layer matches transforming output after it—shrinks the hypothesis space without discarding the true function while preserving relative part pose.
  - *Industrial Lab:* Scientific AI labs debate hard-wired rotational and permutation equivariance against scale-heavy data augmentation and canonicalized transformers, finding that exact geometric priors shine when labeled 3D data is scarce while unconstrained architectures catch up when massive simulation corpora exist.
  - *Industry:* Drug-discovery, materials-screening, and molecular-dynamics teams deploy equivariant graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation by brute-force sampling.
  - *Gap Diagnosis:* Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations often run slower on standard matrix-multiply hardware than plain transformers, creating an ongoing trade-off between data scarcity and hardware throughput.
- **Disproof Test:** If an unconstrained network trained with random pose augmentation matches the out-of-orientation generalization of an equivariant network using the exact same small labeled dataset, then hard symmetry constraints are not reducing the sample-support bottleneck.
- **SHA-256 Source Pin:** `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e` (`ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md`)

<!-- Speaker Notes: Everyday picture for Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields: Picture teaching a child to recognize a wooden chair: if you build the rule so turning the chair simply turns the mental picture of its legs and back together, one view teaches every angle, whereas throwing away part positions early makes a pile of loose chair parts look like a whole chair. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 805b40547d5a278c... (claims_allowed: false). -->

---

# Subtopic 3/3: Operator Lifting & State-Space Linearization of Nonlinear Systems
**Maturity:** `emerging` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `eigensteve-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Can you turn a bending, hard-to-predict system into a simple straight-line rule just by tracking a smarter list of measurements?
- **Why It Is Hard:** A real computer must pick a finite cutoff for the list; if the bending rule never closes inside that cutoff, or if the system's mass or friction changes, the straight-line fit drifts.
- **Why the Mechanism Works:** Tracking derived combinations alongside raw variables absorbs the bending interaction terms into the lifted coordinates, allowing global linear prediction, filtering, and control tools to operate across a wide region rather than failing the moment the state moves away from one point.
- **Fundamental Limit (`boundary_constraint`):** Exact closure of the linear operator requires an infinite function space, so any finite computer model faces a hard truncation boundary where missing observables leak approximation error or instability back into long-horizon rollouts.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Koopman operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned lifting dictionaries so global linear control tools can replace brittle local tangent approximations.
  - *Industrial Lab:* Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators advance by fixed linear updates.
  - *Industry:* Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when payloads or friction shift.
  - *Gap Diagnosis:* The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the whole operating region remains the central unsolved boundary.
- **Disproof Test:** If expanding the lifted coordinate dictionary fails to reduce multi-step rollout error or causes fitted linear updates to diverge outside the narrow training trajectory, then the chosen finite subspace does not approximately close under the dynamics.
- **SHA-256 Source Pin:** `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936` (`eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json`)

<!-- Speaker Notes: Everyday picture for Operator Lifting & State-Space Linearization of Nonlinear Systems: Picture a curved roller-coaster track painted on a flat sheet of paper: if you lift the sheet into three dimensions and tilt it just right, the curving path can look like a straight ruler line, but only if you added enough extra dimensions to capture every twist. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: cc62eb7ebcab8ab1... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `representation_geometry_and_efficient_models` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md` (`715a9984f5decbb8...`)
  - `ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md` (`805b40547d5a278c...`)
  - `eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json` (`cc62eb7ebcab8ab1...`)
- **Companion Whitepaper:** `docs/whitepapers/representation_geometry_and_efficient_models.md`

<!-- Speaker Notes: Close the Representation, Geometry & Efficient Sequence/Field Models deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
