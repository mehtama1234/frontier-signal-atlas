---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Information Theory, Convex Duality & Causal-Bayesian Rigor
## A plain-words slide deck on one frontier topic (`information_limits_convexity_and_causal_rigor`)

This deck explains the math and statistics limits that hold for every AI system, however much computing power it has. It is for anyone who sets targets for a data or AI project, with or without a technical background. You will learn how to check these limits first, so a team does not chase a target that cannot be reached.

- **Subtopics in this deck:** 4 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Boundary Constraint (`boundary_constraint`): 1
  - Sample Support Limit (`sample_support`): 2
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 3
  - `emerging`, an active research area with open failures: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers Information Theory, Convex Duality & Causal-Bayesian Rigor. It holds 4 subtopics (Measured). They draw on 3 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Information Theory, Convex Duality & Causal-Bayesian Rigor

### Plain-English Topic Primer (Zero Background Needed)

Before anyone builds a complex AI system, math and statistics set hard lower limits on what a program can learn from a dataset. This topic covers the fewest bits needed to compress data. It covers exact proofs that an optimization reached the best possible answer. It also covers how hidden causes and noisy sensors bend raw averages. Extra computing power cannot recover information that was never measured. It cannot fix a wrong cause-and-effect assumption either. Checking these limits first saves teams from chasing impossible targets.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Shannon Coding Floors, KL Mismatch & Subword Token Compression | `deploying` | Information Limit (`information`) |
| 2 | Convex Duality Certificates, KKT Slackness & Log-Barrier Paths | `deploying` | Boundary Constraint (`boundary_constraint`) |
| 3 | Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling | `deploying` | Sample Support Limit (`sample_support`) |
| 4 | Marginal-Evidence Occam's Razor & Sensor Attenuation Correction | `emerging` | Sample Support Limit (`sample_support`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`david-mackay-information-theory-concepts-research`, `stanford-ee364a-convex-optimization-concepts-research`, `statistical-rethinking-2026-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 4 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (5 terms)

| Word or term | What it means |
| --- | --- |
| `kl divergence` | A directional score measuring how far one probability distribution drifts away from a chosen reference distribution. |
| `convex duality` | A math pairing that turns a hard constrained optimization problem into a companion problem whose value certifies how close any answer is to optimal. |
| `interior-point` | A solver method that walks strictly inside the safe region of all constraints toward the best answer instead of hopping along sharp boundary corners. |
| `bayesian` | A probability framework that updates beliefs systematically whenever new data arrives and tracks uncertainty instead of a single point guess. |
| `collider` | A variable caused by two separate factors; filtering on it creates a false statistical link between those two independent causes. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 4: Shannon Coding Floors, KL Mismatch & Subword Token Compression
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **What this is:** Information theory measures how many bits a message needs. Entropy is the lowest average number of bits per symbol that any lossless code can reach for a data source. A tokenizer splits text into word-pieces, called tokens, before a language model reads it.
- **Why It Is a Problem:** Training a language model is the same problem as building the shortest possible lossless code. A lossless code can be decoded back to the exact original. Seeing this link tells teams where extra cost comes from.
- **When This Answer Flips:** A stream of pure uniform random noise has no repeating structure. No code or model can shrink it below its raw length.
- **What teams change:** Analysis from information theory treats two steps as one coding problem. BPE tokenization merges common letter pairs into word-pieces. Cross-entropy pretraining teaches the model to predict the next piece. Both are codes of varying length that approach the entropy limit of the source.
- **Why the Mechanism Works:** Common patterns get short codes and rare patterns get long ones. When symbol lengths and predicted chances match the true frequencies, two costs fall. Sequences get shorter, which matters because attention cost grows with the square of the length. Fewer bits are also wasted on wrong predictions.
- **The limit underneath (Information Limit):** No lossless code can go below the true entropy of the source. Every gap between the model's guesses and reality costs extra bits. That cost is never negative. KL divergence measures it.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* David MacKay's book ITILA and Stanford CS336 (Spring 2026) prove a direct link. The cross-entropy loss for the next token equals the average compressed message length. Shannon entropy sets the lowest possible length. KL divergence measures the exact extra bits wasted when the model's guesses differ from reality.
  - *Research labs:* Pretraining labs judge tokenizers by how many bytes each token covers. They treat language modelling as general lossless compression across text, code and streams that mix several kinds of data.
  - *Companies:* Production teams running large language models often miss tokenizer mismatch on non-English languages, JSON and field-specific logs. They pay 2x–4x more tokens and waiting time when the model runs (Assumed: the source reports it, not checked here). The only cause is poor coding.
  - *The gap between them:* Teams treat cross-entropy as an abstract training score, and tokenization as a minor clean-up step. MacKay's coding theorem shows that every extra bit of mismatch turns into sequence length, memory and money.
- **Disproof Test:** how to prove it wrong. Take bytes that are uniformly random. The idea fails if any lossless tokenizer or language model compresses them below their raw fixed-width length without mixing up two inputs.
- **Source file and its SHA-256 fingerprint:** `8e304f73bfaea6006f0d2b5e4482a2ef8ffed38fc1fae3c9815632fa529fa2a4` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json`)

<!-- Speaker Notes: Shannon Coding Floors, KL Mismatch & Subword Token Compression. Giving common patterns short labels and rare patterns longer labels shrinks messages toward a lower limit set by surprise. Whenever the model's guess disagrees with reality, each symbol costs an exact number of extra bits. Prediction that matches reality more closely means shorter messages and lower computing bills. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 8e304f73bfaea600 (claims_allowed: false). -->

---

# Subtopic 2 of 4: Convex Duality Certificates, KKT Slackness & Log-Barrier Paths
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `stanford-ee364a-convex-optimization-concepts-research` | `claims_allowed: false`

- **What this is:** A convex problem is an optimization problem where every local best answer is also the overall best answer. Convex duality pairs it with a second problem that gives a proven lower limit on the best cost. An interior-point solver walks inside the allowed region toward the best answer.
- **Why It Is a Problem:** Most optimizers search for a good answer and hope they did not get stuck. Teams need to know when an optimizer can prove it found the exact best answer. For safety limits and resource plans, that proof matters.
- **When This Answer Flips:** Some problems have discrete yes-or-no choices or extra hills. Then a lasting gap can remain between the proven lower limit and the true answer.
- **What teams change:** Teams used to solve these sub-problems with general search methods and no proof. Now they write resource, control and safety sub-problems as convex programs. A log-barrier solver adds a cost that rises sharply near each limit, so it stays inside the allowed region. These fast solvers use curvature. They also return exact proofs of the best answer.
- **Why the Mechanism Works:** In a convex problem, every local low point is the overall lowest point. A rule called complementary slackness, part of the KKT conditions, shows which limits hold the answer back. The duality gap is the distance between a valid plan's cost and the proven lower limit. It bounds the remaining error and reaches zero at the best answer.
- **The limit underneath (Boundary Constraint):** Search methods on non-convex problems can stop early at a poor local low point. They never learn how much cost or safety margin they left behind. Without a lower limit, that missing information stays hidden.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Stanford EE364A, by Boyd and Vandenberghe, proves three results. Convex formulations remove false local low points. They give exact proofs of the best answer under Slater's condition, a check that a strictly allowed point exists. Log-barrier paths solve hard limits in polynomial time, so the work grows at a controlled rate with problem size.
  - *Research labs:* Control, robotics and computer-systems labs build fast convex solvers into real-time safety filters, resource schedulers and motion planners. The source names OSQP, Clarabel and GCS. In these places, formal proofs of the best answer are required.
  - *Companies:* Cloud routing, power-grid dispatch and investment portfolio software use convex versions of their problems. KKT shadow prices give the cost of each limit. They prove the overall best answer and show the exact active limits in milliseconds.
  - *The gap between them:* Deep-learning engineers often use trial-and-error gradient search even on sub-problems with exact convex forms. Examples are routing, safety checks and resource sharing. Those convex forms come with proofs that show a zero gap.
- **Disproof Test:** how to prove it wrong. Add discrete whole-number choices or non-convex ripples to the problem. If the one-low-point guarantee then breaks and a gap above zero opens, the proof no longer applies.
- **Source file and its SHA-256 fingerprint:** `b54fe9279b31423cd8b3c65098defc8cbfbed20672db2c7f2d17ca0122f28776` (`stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json`)

<!-- Speaker Notes: Convex Duality Certificates, KKT Slackness & Log-Barrier Paths. In a convex problem, every downhill step heads toward the one true lowest point, with no false low points. Turning hard limits into prices gives a guaranteed lower limit on the best cost. Any valid plan gives an upper limit. When the two meet, the plan is proven best, and the prices show which limits hold it back. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: b54fe9279b31423c (claims_allowed: false). -->

---

# Subtopic 3 of 4: Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `statistical-rethinking-2026-concepts-research` | `claims_allowed: false`

- **What this is:** A causal DAG is a drawing of arrows that shows which factors cause which. A collider is a factor caused by two separate factors. Partial pooling pulls the estimates of small groups part of the way toward the overall average.
- **Why It Is a Problem:** Adding more control columns to a study can create fake patterns. Small groups also top raw rankings, because their averages swing widely by chance. Both errors lead to wrong decisions.
- **When This Answer Flips:** When a third factor is a shared cause, not a shared effect, controlling for it removes bias. And when a group has a lot of data, pooling barely moves its estimate.
- **What teams change:** Analysts used to add every available column as a control, and rank groups by raw averages. Now they draw the arrows of cause and effect before choosing controls. They fit multilevel models that pull noisy small groups toward the learned spread of the whole population.
- **Why the Mechanism Works:** Leaving colliders out stops the analysis from creating false links through selection. Partial pooling shrinks extreme results from small groups. It leaves large, well-measured groups almost as they are.
- **The limit underneath (Sample Support Limit):** A table of observations looks the same whether a third factor is a shared cause or a shared effect. Only the arrows supply that missing information. Averages from small groups on their own are mostly chance.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Statistical Rethinking (2026 Edition) shows that adding every available column invents fake links whenever a shared effect is used as a control. It also shows that multilevel partial pooling cuts the squared error for small groups.
  - *Research labs:* Labs for testing, model evaluation and clinical AI now draw explicit cause-and-effect maps before fitting models. They use multilevel shrinkage when results are split across sites or test sets.
  - *Companies:* An A/B test compares two versions on randomly split users. Data-science and product-analytics teams keep shipping broken rankings and flawed reviews of A/B tests. They filter on outcomes that happen after the change, which are colliders. They also overreact to extreme results from small stores or user groups.
  - *The gap between them:* Standard machine-learning pipelines choose inputs by adding every column that raises correlation. That breaks the rules of the causal drawing. It causes serious bias when the model is used to decide on an action.
- **Disproof Test:** how to prove it wrong. Assign the treatment at random, which breaks hidden links in observational data. Give every group thousands of samples. Raw averages then come out close to the partial-pooling estimates.
- **Source file and its SHA-256 fingerprint:** `a074cbcf5f037cef34f396b4071eee259cddccb397c7487545319e77dc810ae7` (`statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json`)

<!-- Speaker Notes: Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling. Filtering on a shared effect creates a fake link between two separate causes. So adding the wrong control column makes answers worse. Small groups also hit extreme scores by luck. Drawing cause-and-effect arrows first, and pulling small groups toward the overall average, prevents both traps. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: a074cbcf5f037cef (claims_allowed: false). -->

---

# Subtopic 4 of 4: Marginal-Evidence Occam's Razor & Sensor Attenuation Correction
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **What this is:** Marginal evidence scores a model by averaging how well it fits over all its plausible settings. This favours simpler models that predict the data cleanly. Measurement error means a sensor's reading differs from the true value by random noise.
- **Why It Is a Problem:** Noisy measuring tools shrink real trends toward zero. This happens even with millions of readings. Teams then underrate real effects.
- **When This Answer Flips:** Sometimes sensor noise is tiny next to the real spread in the data. Then plain slopes stay sharp. When data clearly breaks a simple model, a richer model earns more credit.
- **What teams change:** Teams used to score a model by its best single fit, and to treat noisy inputs as exact. Now they average the fit over all plausible settings, called marginal evidence. They also model each noisy input as a measurement of a hidden true value.
- **Why the Mechanism Works:** Total probability across all possible data must add up to one. So a vague, flexible model spreads its probability thin and scores low on any one dataset. Modelling sensor error directly restores slopes that input noise flattened.
- **The limit underneath (Sample Support Limit):** With limited data, scoring by best fit also fits the noise. With noisy sensors, even endless rows give a slope that is always shrunk toward zero. Only modelling the measurement error fixes that.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* David MacKay's chapter 28 and Statistical Rethinking 2026, lecture 17, show two results. Marginal likelihood penalizes over-flexible models, because total probability is fixed. Ignoring noise in input sensors flattens real slopes toward zero.
  - *Research labs:* Scientific machine-learning and probabilistic-programming labs choose models by marginal evidence. They add sub-models of measurement error. So noisy instruments neither fit noise nor understate physical laws.
  - *Companies:* Applied teams that rely on raw self-reported surveys or uncalibrated sensors often underrate true business and clinical effects. This happens even on millions of rows. The bias from input noise does not average out as the row count grows.
  - *The gap between them:* Teams assume more rows fix noisy sensors. They also assume cross-validation alone picks the right model size. Cross-validation tests a model on data held out from fitting. Error in input measurements flattens slopes for good, even with endless data, unless it is modelled.
- **Disproof Test:** how to prove it wrong. Check whether the input noise is tiny next to the true spread in the population. If so, plain regression and error modelling should give almost the same slopes.
- **Source file and its SHA-256 fingerprint:** `3d23388eea9064c86b6b0d0a3793c5a98ae5c92068997e9c934da53598c21dce` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json`)

<!-- Speaker Notes: Marginal-Evidence Occam's Razor & Sensor Attenuation Correction. Random noise in an input reading pushes high readings too high and low readings too low. This tilts the fitted trend flat toward zero, however many rows you collect. Over-flexible models also spread their total credit too thin. A simple explanation that predicts the data cleanly then earns more credit. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 3d23388eea9064c8 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 4 subtopics in `information_limits_convexity_and_causal_rigor` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json` (fingerprint starts `8e304f73bfaea600`)
  - `stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json` (fingerprint starts `b54fe9279b31423c`)
  - `statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json` (fingerprint starts `a074cbcf5f037cef`)
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json` (fingerprint starts `3d23388eea9064c8`)
- **The longer write-up of this topic:** `docs/whitepapers/information_limits_convexity_and_causal_rigor.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
