# Representation, Geometry, and Efficient Sequence/Field Models
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in geometry, linear algebra, or chip memory.
> **Writing Standard:** Direct everyday words, concrete arithmetic, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 4, 3 subtopics), anchored across `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, and `eigensteve-concepts-research`.

---

## 1. Start From Zero

Before an AI program computes any answer, it turns sentences, 3D molecules, graphs, or sensor streams into organized lists of numbers. That numerical layout is called a **representation**.

How engineers arrange those numbers controls two outcomes. It sets how many bytes cross chip wires per answer and how many examples the program needs to learn.

Bad layouts cause two opposite failures. Saving `100 KB` per past word forces a chip to haul `10 GB` across slow wires for every new word in a `100,000`-word file. Ignoring 3D rotation forces a program to re-learn `1` molecule across `1,000` separate angles.

Three hard walls govern number layouts across modern AI:

1. **Memory movement:** Letting every word inspect every earlier word multiplies the saved tables crossing slow chip wires.
2. **Orientation sparsity:** 3D shapes and graphs have too many angles and atom orderings to learn from raw copies alone.
3. **Finite truncation:** Straightening a curving physical rule into a flat table requires a finite cutoff that leaks error over time.

---

## 2. Deep First-Principles Analysis

### 2.1 Long-Context Attention & Hardware Memory-Movement Walls

- **Why It Is a Problem:** Older text programs read one word at a time into a fixed summary and forgot early facts. Transformers fix fading memory by letting every word read every earlier word directly, yet long documents slow down serving sharply.
- **What Physically Changes & Why It Works:** Each past word saves a lookup entry in memory—say `100 KB` per word. At `1,000` words, writing `1` new word reads `100 MB` across chip wires. At `100,000` words, writing `1` new word reads `10 GB`—`100x` more wire traffic. Modern systems tile calculations inside small fast on-chip memory and share lookup entries across groups, cutting slow memory trips so calculators stay busy.
- **Hard Limit:** **Waiting or Movement (`waiting_or_movement`).** Once saved history outgrows fast local chip memory, every new word hauls the full history across slow wires. Calculators sit idle waiting for bytes to arrive.
- **What Proves It Wrong:** Suppose doubling document length leaves per-word writing time flat while chip math use stays near peak. Then history wire movement is no longer the binding wall.
- **Evidence Pin:** `stanford-course-concepts-research` — `analysis/lectures/cme295-01.md` | SHA-256: `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c`

### 2.2 Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields

- **Why It Is a Problem:** A 3D molecule's coordinate numbers change every time you rotate it or renumber its atoms. Teaching an unconstrained program `1,000` rotated poses and millions of atom orderings demands far more labeled data than exists.
- **What Physically Changes & Why It Works:** Geometric networks constrain every inner layer so rotating the input shape by `90` degrees rotates the inner numbers by `90` degrees automatically. The final layer then outputs one angle-independent answer, such as molecule energy. Blocking rules that break 3D symmetry lets `1` labeled molecule teach all `1,000` angles at once while preserving relative atom positions.
- **Hard Limit:** **Sample Support (`sample_support`).** Without built-in symmetry sharing, even large 3D datasets leave most angles unsupported. Yet custom symmetry math often runs slower on standard matrix chips than plain networks. Full angle-blindness also breaks tasks where orientation matters, such as telling `b` from `q`.
- **What Proves It Wrong:** Suppose an unconstrained network trained with random pose copies matches a symmetry-locked network on the same small labeled set. Then hard symmetry rules are not easing the sample-support wall.
- **Evidence Pin:** `ammi-geometric-deep-learning-2022` — `analysis/lectures/session-03.md` | SHA-256: `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e`

### 2.3 Operator Lifting & State-Space Linearization of Nonlinear Systems

- **Why It Is a Problem:** Fluid flows, robots, and chemical reactions follow curving rules, such as `x_next = 0.5 * x + x^2`. Straight-line guesses work only near `1` starting point and break once the state moves away.
- **What Physically Changes & Why It Works:** Koopman lifting expands raw state `x` into a richer list such as `[x, x^2, x^3]`. It then fits `1` fixed multiplication table on that lifted list. Because `x^2` now sits explicitly in the list, the next-step rule becomes flat addition and multiplication across a wide operating region.
- **Hard Limit:** **Boundary Constraint (`boundary_constraint`).** Exact flat closure requires an infinite list of derived numbers. Real computers must stop at a finite cutoff (like `x^3`), omitting `x^4` and higher terms. Missing terms leak error or blow-ups into multi-step rollouts, especially when mass or friction shifts.
- **What Proves It Wrong:** Suppose expanding the lifted list fails to cut multi-step rollout error or blows up outside the training path. Then the finite list does not close under the physics.
- **Evidence Pin:** `eigensteve-concepts-research` — `analysis/deep/koopman-operator.json` | SHA-256: `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims (`claims_allowed: false`):** All three subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer verifies meaning and boundaries.
2. **No Hardware-Specific Throughput Guarantees:** Exact speedups from lookup compression or symmetry layers depend on specific chip memory layouts and code not benchmarked live here.
3. **Pinned Anchor Repositories Only:** All evidence traces strictly to `stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, and `eigensteve-concepts-research`.
