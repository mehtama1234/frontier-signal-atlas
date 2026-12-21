# Representation, Geometry, and Efficient Sequence/Field Models
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in geometry, linear algebra, or chip memory.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 4, 3 subtopics), anchored across `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, and `eigensteve-concepts-research`.

---

## 1. Start From Zero

Before an AI program can calculate any answer, it must convert raw inputs—such as sentences, 3D molecules, graphs, or sensor streams—into organized lists of numbers. That numerical layout is called a **representation**.

How engineers structure those numbers controls two outcomes. It sets how fast a chip moves data and how many examples a model needs to learn the rule.

Poor representations create two opposite failures. Huge raw history tables force fast chips to sit idle waiting on slow memory wires. Ignoring physical shapes forces models to waste millions of examples re-learning that a rotated object is still the same object.

Three hard walls govern representation design across modern AI:

1. **Memory movement:** Letting every word inspect every earlier word multiplies the saved tables crossing slow chip wires.
2. **Orientation sparsity:** 3D shapes and graphs have too many angles and node orderings to learn from raw data alone.
3. **Finite truncation:** Straightening a curving physical rule into a linear table needs a finite cutoff that leaks error over time.

---

## 2. Deep First-Principles Analysis

### 2.1 Long-Context Attention & Hardware Memory-Movement Walls

- **Why It Is a Problem:** Older sequence models read text one step at a time and forgot early facts. Transformers fix fading memory by linking every token directly to every prior token, yet long documents slow down serving sharply.
- **What Physically Changes & Why It Works:** Self-attention stores key and value tables for every past token. Any new token pulls earlier facts in one direct hop. Because longer inputs expand those saved tables, modern stacks tile math inside fast on-chip scratchpad memory and compress key-value tables. Moving fewer bytes between slow main memory and fast compute units keeps arithmetic units busy.
- **Hard Limit:** **Waiting or Movement (`waiting_or_movement`).** Once a document outgrows the chip's small local scratchpad, every new word fetches the full stored history across slow memory wires. Compute units sit idle waiting for bytes to arrive.
- **What Proves It Wrong:** Suppose doubling context length leaves per-token latency flat while chip arithmetic stays near peak. Then history memory movement is no longer the binding wall.
- **Evidence Pin:** `stanford-course-concepts-research` — `analysis/lectures/cme295-01.md` | SHA-256: `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c`

### 2.2 Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields

- **Why It Is a Problem:** A 3D molecule or graph changes numbers every time you rotate it or renumber its atoms. Teaching an unconstrained network every pose and ordering takes exponentially more labeled data than exists.
- **What Physically Changes & Why It Works:** Geometric deep learning constrains every hidden layer to commute with the domain's symmetry group (**equivariance**). The final layer then outputs a rotation-independent answer (**invariance**). Removing functions that break known symmetries shrinks the search space sharply. Equivariant layers preserve relative part positions while learning from far fewer labeled examples.
- **Hard Limit:** **Sample Support (`sample_support`).** Without built-in symmetry sharing, even massive 3D datasets leave most orientations unsupported. Yet custom equivariant tensor operations often run slower on standard matrix hardware than plain Transformers. Full orientation-blindness also breaks tasks where angle matters, such as telling `b` from `q`.
- **What Proves It Wrong:** Suppose an unconstrained network with random pose augmentation matches an equivariant network on the same small labeled set. Then hard symmetry constraints are not easing the sample-support wall.
- **Evidence Pin:** `ammi-geometric-deep-learning-2022` — `analysis/lectures/session-03.md` | SHA-256: `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e`

### 2.3 Operator Lifting & State-Space Linearization of Nonlinear Systems

- **Why It Is a Problem:** Most physical systems—fluid flows, robots, and chemical reactions—follow curving nonlinear rules. Standard linearization works only near one operating point and fails once the state moves away.
- **What Physically Changes & Why It Works:** Koopman operator lifting maps the raw state into a richer list of derived measurements, such as squares, products, or learned features. It then fits one fixed linear step-ahead matrix on that lifted list. Absorbing curving terms into extra coordinates lets linear prediction and control work across a wide operating region.
- **Hard Limit:** **Boundary Constraint (`boundary_constraint`).** Exact closure of the Koopman linear operator requires an infinite function space. Real computers must truncate to a finite observable list. Missing terms leak error or instability into multi-step rollouts, especially when physical mass or friction shifts.
- **What Proves It Wrong:** Suppose expanding the lifted observable list fails to cut rollout error or diverges outside the training path. Then the finite subspace does not close under the dynamics.
- **Evidence Pin:** `eigensteve-concepts-research` — `analysis/deep/koopman-operator.json` | SHA-256: `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims (`claims_allowed: false`):** All three subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer verifies meaning and boundaries.
2. **No Hardware-Specific Throughput Guarantees:** Exact speedups from key-value compression or equivariant layers depend on specific chip memory hierarchies and kernel implementations not benchmarked live here.
3. **Pinned Anchor Repositories Only:** All evidence traces strictly to `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, and `eigensteve-concepts-research`.
