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

<!-- Speaker Notes: Welcome to the topic deck for Representation, Geometry & Efficient Sequence/Field Models. We cover 3 pinned subtopics anchored to 3 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Representation, Geometry & Efficient Sequence/Field Models

### Plain-English Topic Primer (Zero Background Needed)

Before an AI program can calculate an answer, it must store text, shapes, molecules, or motion as lists of numbers. This topic studies how the layout of those numbers affects both computer speed and physical accuracy. Reading very long inputs stalls when the chip has to move too many saved numbers back and forth from memory. Building physical symmetry rules (such as knowing a rotated molecule is still the same molecule) directly into the math lets the program learn from far fewer examples.

**Binding Limits Here:** Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`); Sample Support Limit (`sample_support`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Long-Context Attention & Hardware Memory-Movement Walls | `deploying` | `waiting_or_movement` |
| 2 | Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields | `inflecting` | `sample_support` |
| 3 | Operator Lifting & State-Space Linearization of Nonlinear Systems | `emerging` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, `eigensteve-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 3 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `boundary_constraint` (1), `waiting_or_movement` (1), `sample_support` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Representation, Geometry & Efficient Sequence/Field Models so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (3 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `equivariance` | A math symmetry rule where rotating or shifting an input rotates or shifts the output in the exact same predictable way. |
| `koopman` | A coordinate change that turns curved, hard-to-predict physical motion into straight linear steps in a larger list of measured features. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Representation, Geometry & Efficient Sequence/Field Models slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/3: Long-Context Attention & Hardware Memory-Movement Walls
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `stanford-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why did letting every word look directly at every other word fix fading memory, yet make very long documents slow to serve?
- **When This Answer Flips:** If a document is short enough for all its notes to fit inside the chip's fast local scratchpad. The waiting disappears and direct lookup runs at full speed.
- **What Actually Changes:** Transformers replaced sequential one-summary-at-a-time recurrent reading with direct all-pairs self-attention using query, key. In addition, value tables, and modern long-context stacks now tile, compress, or share those key-value tables to keep them inside fast on-chip memory.
- **Why the Mechanism Works:** Direct links let any token pull information from any earlier token in a single hop without fading through dozens of sequential hand-offs. At the same time, tiling and key-value sharing cut the number of bytes shuttled between slow main memory and fast compute units.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Every extra token multiplies the pairwise lookup table and expands the stored history that must be fetched at every generated word. As a result, compute units sit idle waiting on data movement once context grows long.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every token compare its query directly against every key in one hop. Yet that all-pairs score table grows quadratically with token count.
  - *Industrial Lab:* Systems and architecture labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention kernels, grouped-query sharing. In addition, hybrid recurrent-attention blocks so accelerators spend cycles computing rather than hauling data from main memory.
  - *Industry:* Cloud inference providers deploy paged key-value caches, prefix caching. In addition, quantized context windows to serve long-document coding and agent workloads, where time-to-first-token and per-token decode latency are dominated by memory bandwidth rather than raw arithmetic throughput.
  - *Gap Diagnosis:* Direct all-to-all links solved sequential fading and enabled parallel training. However, as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory tiers becomes the primary bottleneck.
- **Disproof Test:** If doubling the context length of a decoder model leaves per-token decode latency flat. At the same time, arithmetic utilization stays near hardware peak, then memory movement of the stored history is no longer the limiting wall.
- **SHA-256 Source Pin:** `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c` (`stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md`)

<!-- Speaker Notes: Direct system explanation for Long-Context Attention & Hardware Memory-Movement Walls: Older readers passed a sentence down a single chain, one word at a time, so early details faded before the end. Direct lookup lets every word check every earlier word in one hop, keeping meaning sharp. The catch is that each new word must check the whole growing pile of earlier words. For long pages, the chip spends most of its time carrying old notes from storage and waiting rather than thinking. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 715a9984f5decbb8... (claims_allowed: false). -->

---

# Subtopic 2/3: Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields
**Maturity:** `inflecting` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `ammi-geometric-deep-learning-2022` | `claims_allowed: false`

- **Why It Is a Problem:** How can a learner recognize a 3D shape or molecule from any angle without seeing thousands of rotated examples of every single one?
- **When This Answer Flips:** If the true task actually depends on orientation—like telling the letter b from the letter q—baking in full turn-blindness throws away the right answer.
- **What Actually Changes:** Instead of letting a neural network search over arbitrary functions and hope data augmentation teaches every rotation or node reordering. Designers restrict every hidden layer to commute with the domain's symmetry group before producing an invariant final answer.
- **Why the Mechanism Works:** Removing candidate functions that violate known domain symmetries shrinks the search space so far fewer labeled examples are needed to pin down the right rule. At the same time, keeping intermediate layers equivariant preserves how object parts sit relative to one another.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** In high-dimensional domains like 3D molecules and graphs, the number of samples needed to cover every pose and node ordering grows exponentially. Without symmetry sharing, even huge datasets leave most orientations unsupported.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be equivariant. So transforming input before a layer matches transforming output after it—shrinks the hypothesis space without discarding the true function while preserving relative part pose.
  - *Industrial Lab:* Scientific AI labs debate hard-wired rotational and permutation equivariance against scale-heavy data augmentation and canonicalized transformers. This shows that exact geometric priors shine when labeled 3D data is scarce while unconstrained architectures catch up when massive simulation corpora exist.
  - *Industry:* Drug-discovery, materials-screening, and molecular-dynamics teams deploy equivariant graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation by brute-force sampling.
  - *Gap Diagnosis:* Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains. Yet custom equivariant tensor operations often run slower on standard matrix-multiply hardware than plain transformers, creating an ongoing trade-off between data scarcity and hardware throughput.
- **Disproof Test:** If an unconstrained network trained with random pose augmentation matches the out-of-orientation generalization of an equivariant network using the exact same small labeled dataset. Then hard symmetry constraints are not reducing the sample-support bottleneck.
- **SHA-256 Source Pin:** `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e` (`ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md`)

<!-- Speaker Notes: Direct system explanation for Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields: Build the learner so every inner rule respects a known turn or shift of the world. Turning the input first and then running the rule must give the same answer as running the rule first and then turning the output. That choice shrinks the set of allowed rules without throwing away the true one, so much less data is needed. Keeping each part's pose intact inside the middle layers stops a scrambled pile of parts from looking like the real whole. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: 805b40547d5a278c... (claims_allowed: false). -->

---

# Subtopic 3/3: Operator Lifting & State-Space Linearization of Nonlinear Systems
**Maturity:** `emerging` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `eigensteve-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Can you turn a bending, hard-to-predict system into a simple straight-line rule just by tracking a smarter list of measurements?
- **When This Answer Flips:** A real computer must pick a finite cutoff for the list. If the bending rule never closes inside that cutoff, or if the system's mass or friction changes, the straight-line fit drifts.
- **What Actually Changes:** Instead of linearizing a bending nonlinear system only near one operating point, the model lifts the raw state into a richer list of derived measurements. Such as squares, products, or learned features—and fits a fixed linear step-ahead rule on that lifted list.
- **Why the Mechanism Works:** Tracking derived combinations alongside raw variables absorbs the bending interaction terms into the lifted coordinates. This allows global linear prediction, filtering, and control tools to operate across a wide region. It avoids failing the moment the state moves away from one point.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Exact closure of the linear operator requires an infinite function space. As a result, any finite computer model faces a hard truncation boundary. Here, missing observables leak approximation error or instability back into long-horizon rollouts.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Koopman operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned lifting dictionaries. As a result, global linear control tools can replace brittle local tangent approximations.
  - *Industrial Lab:* Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots. In addition, physical simulators advance by fixed linear updates.
  - *Industry:* Real-world adoption remains exploratory in robotics and fluid-control pilots. This happens because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when payloads or friction shift.
  - *Gap Diagnosis:* The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables. Finding a small finite dictionary that closes accurately across the whole operating region remains the central unsolved boundary.
- **Disproof Test:** If expanding the lifted coordinate dictionary fails to reduce multi-step rollout error or causes fitted linear updates to diverge outside the narrow training trajectory. Then the chosen finite subspace does not approximately close under the dynamics.
- **SHA-256 Source Pin:** `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936` (`eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json`)

<!-- Speaker Notes: Direct system explanation for Operator Lifting & State-Space Linearization of Nonlinear Systems: Most real systems bend, so doubling a push does not double the result. Straight-line rules are much easier because every next value is a fixed weighted sum of current ones. By lifting the problem—tracking extra derived quantities like squares and products alongside raw readings—the bend can get absorbed into the longer list. If every item in that list advances by fixed weights of the others, the list closes and straight-line tools work globally. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: cc62eb7ebcab8ab1... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `representation_geometry_and_efficient_models` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md` (`715a9984f5decbb8...`)
  - `ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md` (`805b40547d5a278c...`)
  - `eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json` (`cc62eb7ebcab8ab1...`)
- **Companion Whitepaper:** `docs/whitepapers/representation_geometry_and_efficient_models.md`

<!-- Speaker Notes: Close the Representation, Geometry & Efficient Sequence/Field Models deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
