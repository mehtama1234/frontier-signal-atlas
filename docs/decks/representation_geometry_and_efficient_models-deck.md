---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Representation, Geometry & Efficient Sequence/Field Models
## A plain-words slide deck on one frontier topic (`representation_geometry_and_efficient_models`)

This deck explains how the way an AI program stores data as numbers shapes its speed and its accuracy. It is for anyone who wants to follow these choices without a technical background. You will learn what each method does, where it stops working, and which test would show that it stops working.

- **Subtopics in this deck:** 3 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Boundary Constraint (`boundary_constraint`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Sample Support Limit (`sample_support`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Representation, Geometry & Efficient Sequence/Field Models. It holds 3 subtopics (Measured). They draw on 3 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Representation, Geometry & Efficient Sequence/Field Models

### Plain-English Topic Primer (Zero Background Needed)

Before an AI program can calculate anything, it stores text, shapes, molecules or motion as lists of numbers. This topic studies how the layout of those numbers affects both computer speed and physical accuracy. Long inputs are slow to read for one main reason. The chip must move many saved numbers back and forth from memory. A symmetry rule says, for example, that a turned molecule is still the same molecule. Building such rules into the maths lets a program learn from far fewer examples.

**The most common limit here is the Boundary Constraint.** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Long-Context Attention & Hardware Memory-Movement Walls | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields | `inflecting` | Sample Support Limit (`sample_support`) |
| 3 | Operator Lifting & State-Space Linearization of Nonlinear Systems | `emerging` | Boundary Constraint (`boundary_constraint`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`stanford-course-concepts-research`, `ammi-geometric-deep-learning-2022`, `eigensteve-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 3 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (2 terms)

| Word or term | What it means |
| --- | --- |
| `equivariance` | A math symmetry rule where rotating or shifting an input rotates or shifts the output in the exact same predictable way. |
| `koopman` | A coordinate change that turns curved, hard-to-predict physical motion into straight linear steps in a larger list of measured features. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 3: Long-Context Attention & Hardware Memory-Movement Walls
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `stanford-course-concepts-research` | `claims_allowed: false`

- **What this is:** Attention is the step in a modern language model where each word looks back at earlier words to decide what it means. This subtopic is about why that step makes long documents slow. The slowness comes from moving stored data inside the chip, not from the arithmetic.
- **Why It Is a Problem:** Older language models read one word at a time and passed a single running summary along. Early details faded before the end of a long sentence. Letting every word look directly at every earlier word fixed the fading. But it made long documents slow to serve.
- **When This Answer Flips:** The waiting goes away when a document is short. Then all its stored notes fit inside the chip's small, fast local memory. The direct lookup then runs at full speed.
- **What teams change:** The old way was a recurrent model: it read words in order and kept one summary at a time. The transformer replaced it. A transformer lets every word compare itself with every other word at once, which is called self-attention. Each word gets three lists of numbers, called its query, key and value. Long-document systems now split, compress or share the stored keys and values. The goal is to keep them inside the chip's fast memory.
- **Why the Mechanism Works:** A token is a word or a piece of a word. A direct link lets any token pull information from any earlier token in one step. So nothing fades through dozens of hand-offs. Tiling means working on small blocks that fit in fast memory. Key-value sharing means several parts of the model reuse one stored copy. Both cut the number of bytes moved between slow main memory and the fast calculating units.
- **The limit underneath (Waiting or Movement Limit):** Every extra token adds a row and a column to the table of token-to-token scores. It also adds to the stored history that must be fetched for every new word the model writes. Once the input is long, the calculating units sit idle. They wait for data to arrive from memory.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Course material on sequence models shows two facts. First, self-attention removes the long chain of hand-offs that made the training signal fade in older models. Each token compares its query directly with every key in one step. Second, the table of all token pairs grows with the square of the number of tokens.
  - *Research labs:* Systems research labs attack the score table and the growing store of keys and values, called the key-value cache. They write attention code that works on small tiles and keeps data movement low. They share one set of keys across groups of queries. They also mix attention layers with recurrent layers. The aim is for the chip to spend its time calculating, not fetching data.
  - *Companies:* Cloud companies that run models for customers store the key-value cache in fixed-size pages. They reuse the cache when many requests start with the same text. They also store context in fewer bits. This serves long coding documents and agent tasks, where a program acts over many steps and keeps a long log. There, the wait for the first word and the time per later word depend mostly on memory speed.
  - *The gap between them:* Direct links between all tokens fixed the fading and let training run in parallel. Now inputs stretch across whole codebases and long agent logs. Moving the stored keys and values between the chip's memory levels has become the main thing the chip waits on.
- **Disproof Test:** how to prove it wrong. Take a model that writes text one token at a time and double its input length. Then measure the time per new token. If that time stays flat, and the arithmetic units stay near full use, memory movement is no longer the limit.
- **Source file and its SHA-256 fingerprint:** `715a9984f5decbb8c64dc4384d484aad26edb825f5707fa9be5b11fe9c9e3b5c` (`stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md`)

<!-- Speaker Notes: Long-Context Attention & Hardware Memory-Movement Walls. Older models passed a sentence along a chain, one word at a time, so early details faded. Direct lookup lets every word check every earlier word in one step. The cost is that each new word must check the whole growing history. For long pages, the chip spends most of its time fetching stored data and waiting. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 715a9984f5decbb8 (claims_allowed: false). -->

---

# Subtopic 2 of 3: Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `ammi-geometric-deep-learning-2022` | `claims_allowed: false`

- **What this is:** A symmetry rule says that turning or reordering the input must change the answer only in a known way. A turned molecule is still the same molecule. This subtopic is about building such rules into the model itself, so it needs fewer training examples.
- **Why It Is a Problem:** A model should recognise a 3D shape or a molecule from any angle. Without built-in rules, it needs thousands of turned copies of every example. Lab measurements of molecules are costly, so those copies often do not exist.
- **When This Answer Flips:** The rule hurts when the right answer depends on direction. The letters b and q differ only by a turn. A model that cannot see turns cannot tell them apart.
- **What teams change:** The old way let a neural network search over any rule it liked. Teams added turned or reordered copies of the data, called data augmentation, and hoped it learned every case. The new way limits every hidden layer to rules that respect the known symmetry. A layer respects it when turning the input first gives the same result as turning the output after. This property is called equivariance. The last layer then gives an answer that does not change with the turn.
- **Why the Mechanism Works:** Removing every rule that breaks a known symmetry leaves fewer rules to choose between. A labelled example is an input with its correct answer attached. With fewer rules to choose from, far fewer labelled examples pin down the right one. Equivariant middle layers also keep track of where each part sits next to the others. That stops a scrambled pile of parts from matching the real whole.
- **The limit underneath (Sample Support Limit):** A graph is a set of points joined by links, such as atoms joined by bonds. 3D molecules and graphs can sit in a huge number of poses and orderings. The number of examples needed to cover every pose multiplies with each added part. Without shared symmetry rules, even huge datasets leave most poses with no examples.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Geometric deep learning is a field that writes a task's symmetries in exact mathematics. It proves that equivariant layers shrink the set of possible rules. They do this without throwing away the true rule. They also keep the relative position of parts.
  - *Research labs:* Scientific AI labs debate two options. One hard-wires turn and reorder rules into the model. The other trains a general model, such as a transformer, on many extra turned copies of the data. Labs find that exact symmetry rules help most when labelled 3D data is scarce. General models catch up when huge sets of simulated data exist.
  - *Companies:* Teams in drug discovery, materials screening and molecular simulation use equivariant networks on graphs and 3D fields. Lab tests and quantum-chemistry calculations cost too much to cover every 3D orientation one by one. So these teams rely on the built-in rules instead.
  - *The gap between them:* Exact symmetry rules cut the number of examples needed in 3D tasks. But the special maths these models use often runs slower on standard chips. Standard chips are built for plain matrix multiplication, which transformers use. So teams must trade scarce data against chip speed.
- **Disproof Test:** how to prove it wrong. Train a plain network on random turned copies of a small labelled dataset. Train an equivariant network on the same data. Test both on new orientations. If the plain network does as well, hard symmetry rules are not reducing the need for examples.
- **Source file and its SHA-256 fingerprint:** `805b40547d5a278c831c169e71ab01c0819fce90e381c107b240b1f86d5f121e` (`ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md`)

<!-- Speaker Notes: Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields. Build the model so every inner rule respects a known turn or shift. Turning the input and then running the rule must give the same answer as running the rule and then turning the output. This leaves fewer allowed rules but keeps the true one. So much less data is needed. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 805b40547d5a278c (claims_allowed: false). -->

---

# Subtopic 3 of 3: Operator Lifting & State-Space Linearization of Nonlinear Systems
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `eigensteve-concepts-research` | `claims_allowed: false`

- **What this is:** Many real systems are nonlinear: doubling a push does not double the result. This subtopic asks whether tracking a longer list of measurements can turn such a system into a straight-line rule. Koopman operator theory is the mathematics behind this idea.
- **Why It Is a Problem:** Straight-line rules, called linear rules, are easy to predict and control. Each next value is a fixed weighted sum of the current values. Real systems, such as fluid flows and soft robots, bend away from such rules. The question is whether a smarter list of measurements can remove the bend.
- **When This Answer Flips:** A real computer must stop the list at some finite length. If the bending rule never closes inside that length, the straight-line fit drifts. It also drifts if the system itself changes, for example its mass or friction.
- **What teams change:** The old way made a straight-line copy of the system around one working point. That copy fails once the system moves away from that point. The new way lifts the raw readings into a longer list. The list adds derived values, such as squares, products or features a model learns. Then one fixed linear rule steps that whole list forward.
- **Why the Mechanism Works:** The derived values hold the terms where variables interact. Once those terms are on the list, one fixed linear rule can step the list forward. Standard linear tools for prediction, filtering and control then work over a wide region. Filtering means estimating the true state from noisy readings. The tools no longer fail as soon as the system leaves one working point.
- **The limit underneath (Boundary Constraint):** An exact linear rule needs an infinitely long list of measurements. Any computer model must cut the list short. The missing items add error, or make long step-by-step runs unstable.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Koopman operator theory proves that a nonlinear system acts linearly on an infinitely long list of measurement functions. This motivates dynamic mode decomposition, a method that finds the main repeating patterns in measured data. It also motivates learned lists of measurements. With them, global linear control tools can replace fragile copies that hold only near one point.
  - *Research labs:* Control and scientific machine-learning labs train neural autoencoders. These are networks that squeeze data into a short code and rebuild it. Labs also train structured state-space lifts. Both search for a short list of coordinates where the system steps forward by a fixed linear rule. Targets include fluid flows, soft robots and physics simulators.
  - *Companies:* Use in real products is still at the trial stage, in robotics and fluid-control pilots. Engineers must check that a finite list stays closed and stable across all working conditions. A fit can blow up when a robot's load or friction changes.
  - *The gap between them:* The exact linear rule lives in an infinitely large space of functions. Computers must cut that down to a finite list of measurements. Finding a short list that stays accurate across the whole working range is still unsolved.
- **Disproof Test:** how to prove it wrong. Add more items to the lifted list and test long multi-step predictions. If the error does not fall, the idea fails. It also fails if the fitted rule blows up outside the narrow training path. Either result means the chosen list does not close under the system's motion.
- **Source file and its SHA-256 fingerprint:** `cc62eb7ebcab8ab18919d8955397e2e8d3848fcbdb8879c2a590ce486e889936` (`eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json`)

<!-- Speaker Notes: Operator Lifting & State-Space Linearization of Nonlinear Systems. Most real systems bend, so doubling a push does not double the result. Linear rules are easier because each next value is a fixed weighted sum of current ones. Tracking extra values, such as squares and products, can absorb the bend into a longer list. If every item on that list steps forward by fixed weights, linear tools work everywhere. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: cc62eb7ebcab8ab1 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 3 subtopics in `representation_geometry_and_efficient_models` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `stanford-course-concepts-research` -> `analysis/lectures/cme295-01.md` (fingerprint starts `715a9984f5decbb8`)
  - `ammi-geometric-deep-learning-2022` -> `analysis/lectures/session-03.md` (fingerprint starts `805b40547d5a278c`)
  - `eigensteve-concepts-research` -> `analysis/deep/koopman-operator.json` (fingerprint starts `cc62eb7ebcab8ab1`)
- **The longer write-up of this topic:** `docs/whitepapers/representation_geometry_and_efficient_models.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
