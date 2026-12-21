---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Information Theory, Convex Duality & Causal-Bayesian Rigor
## Frontier Topic Conference Deck (`information_limits_convexity_and_causal_rigor`)

- **Subtopic Count:** 4 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `boundary_constraint` (1), `sample_support` (2)
- **Maturity Distribution:** `deploying` (3), `emerging` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Information Theory, Convex Duality & Causal-Bayesian Rigor. We cover 4 pinned subtopics anchored to 3 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Information Theory, Convex Duality & Causal-Bayesian Rigor

### Plain-English Topic Primer (Zero Background Needed)

Before building a complex AI system, math and statistics set hard floors on what any program can ever learn from a given dataset. This topic studies the minimum bits needed to compress data, exact mathematical proofs that an optimization reached the best possible answer. In addition, how hidden causes or noisy sensors twist raw averages. No amount of extra computing power can recover information that was never measured or fix a biased cause-and-effect assumption. Checking these math floors first saves teams from chasing impossible targets.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Sample Support Limit (`sample_support`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Shannon Coding Floors, KL Mismatch & Subword Token Compression | `deploying` | `information` |
| 2 | Convex Duality Certificates, KKT Slackness & Log-Barrier Paths | `deploying` | `boundary_constraint` |
| 3 | Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling | `deploying` | `sample_support` |
| 4 | Marginal-Evidence Occam's Razor & Sensor Attenuation Correction | `emerging` | `sample_support` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`david-mackay-information-theory-concepts-research`, `stanford-ee364a-convex-optimization-concepts-research`, `statistical-rethinking-2026-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 4 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `boundary_constraint` (1), `sample_support` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Information Theory, Convex Duality & Causal-Bayesian Rigor so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (4 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `kl divergence` | A directional score measuring how far one probability distribution drifts away from a chosen reference distribution. |
| `convex duality` | A math pairing that turns a hard constrained optimization problem into a companion problem whose value certifies how close any answer is to optimal. |
| `bayesian` | A probability framework that updates beliefs systematically whenever new data arrives and tracks uncertainty instead of a single point guess. |
| `collider` | A variable caused by two separate factors; filtering on it creates a false statistical link between those two independent causes. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Information Theory, Convex Duality & Causal-Bayesian Rigor slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/4: Shannon Coding Floors, KL Mismatch & Subword Token Compression
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why is training a language model the exact same problem as building the shortest possible lossless code?
- **When This Answer Flips:** If a stream is pure uniform random noise with zero repeating structure, no code or model can shrink it below raw length.
- **What Actually Changes:** Information-theoretic analysis unifies BPE tokenization and cross-entropy pretraining as optimal variable-length coding approaching the source entropy floor.
- **Why the Mechanism Works:** Matching symbol lengths and predicted probabilities to true stream frequencies minimizes both sequence length (quadratic attention cost) and wasted mismatch bits.
- **Fundamental Limit (`information` — Information Limit):** No lossless representation can compress below true source entropy. In addition, every mismatch between model Q and reality P pays a strict non-negative bit penalty.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* David MacKay's ITILA and Stanford CS336 (Spring 2026) prove that next-token cross-entropy loss is literally average compressed message length. Shannon entropy sets the unbreakable floor and KL divergence measures exact extra bits wasted by model mismatch.
  - *Industrial Lab:* Pretraining labs evaluate tokenizers by bytes-per-token fertility and treat frontier language modeling as universal lossless compression across text, code, and multimodal streams.
  - *Industry:* Production LLM teams routinely overlook tokenizer mismatch on non-English languages, JSON, and domain logs—paying 2x–4x extra inference tokens and latency purely from poor coding efficiency.
  - *Gap Diagnosis:* Teams treat cross-entropy as an abstract ML score and tokenization as a minor preprocessing detail. In contrast, MacKay's coding theorem proves every extra bit of mismatch translates directly into sequence length, memory, and dollar cost.
- **Disproof Test:** Falsified if any lossless tokenizer or language model compresses uniformly random bytes below raw fixed-width length without collisions.
- **SHA-256 Source Pin:** `8e304f73bfaea6006f0d2b5e4482a2ef8ffed38fc1fae3c9815632fa529fa2a4` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json`)

<!-- Speaker Notes: Direct system explanation for Shannon Coding Floors, KL Mismatch & Subword Token Compression: Giving common patterns short labels and rare patterns longer labels packs messages down toward an unbreakable surprise floor. Whenever your model's guess disagrees with true reality, you pay an exact extra bit tax on every symbol. Better prediction literally means shorter messages and lower compute bills. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 8e304f73bfaea600... (claims_allowed: false). -->

---

# Subtopic 2/4: Convex Duality Certificates, KKT Slackness & Log-Barrier Paths
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `stanford-ee364a-convex-optimization-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When can an optimizer prove it found the exact best answer on the whole map instead of merely hoping it did not get stuck?
- **When This Answer Flips:** If the problem has discrete yes-or-no jumps or extra hills, a permanent gap can remain between the best floor and the true answer.
- **What Actually Changes:** Casting resource, control, and safety subproblems as convex programs pairs fast curvature-aware log-barrier solvers with exact primal-dual optimality certificates.
- **Why the Mechanism Works:** Every local valley is guaranteed global, KKT complementary slackness identifies exact bottleneck constraints, and the duality gap bounds remaining error to zero.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Non-convex heuristics can stop early in poor local traps without ever knowing how much cost or safety margin they left behind.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford EE364A (Boyd & Vandenberghe) proves that convex formulations eliminate non-global local traps, produce exact primal-dual optimality certificates under Slater's condition. In addition, solve hard constraints in polynomial time via log-barrier paths.
  - *Industrial Lab:* Control, robotics, and ML-systems labs embed fast convex QPs/SOCPs (OSQP, Clarabel, GCS) inside real-time safety filters, resource schedulers, and motion planners where formal optimality guarantees are non-negotiable.
  - *Industry:* Cloud routing, power-grid dispatch, and portfolio engines rely on convex relaxations and KKT shadow prices to prove global optimality and pinpoint exact active bottlenecks in milliseconds.
  - *Gap Diagnosis:* Deep-learning engineers often default to heuristic non-convex gradient search even on subproblems (routing, safety projection, resource allocation) that have exact convex formulations with zero-gap certificates.
- **Disproof Test:** Adding discrete integer choices or non-convex ripples breaks the single-bowl guarantee and opens a non-zero duality gap.
- **SHA-256 Source Pin:** `b54fe9279b31423cd8b3c65098defc8cbfbed20672db2c7f2d17ca0122f28776` (`stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json`)

<!-- Speaker Notes: Direct system explanation for Convex Duality Certificates, KKT Slackness & Log-Barrier Paths: Inside a single smooth bowl, every downhill step heads toward the one true bottom with zero false traps. Turning hard limits into prices builds a guaranteed floor beneath the best possible cost, while any valid plan gives a ceiling. When that gap hits zero, you hold an exact proof and know which walls actually hold you back. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: b54fe9279b31423c... (claims_allowed: false). -->

---

# Subtopic 3/4: Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `statistical-rethinking-2026-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can adding more control columns to a study invent fake patterns, and why do tiny groups always top raw rankings?
- **When This Answer Flips:** When a third variable is a shared cause rather than a shared effect, controlling for it removes bias. And when a group has huge data, blending barely moves it.
- **What Actually Changes:** Causal-Bayesian modeling declares the arrow structure (cause-and-effect map) before choosing control variables and fits hierarchical multilevel models to pool noisy small groups toward the learned population distribution.
- **Why the Mechanism Works:** Keeping colliders out prevents manufactured selection bias, while partial pooling shrinks noisy small-group extremes without distorting large well-measured groups.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** Observational tables look identical for forks and colliders, and isolated small-group averages are dominated by random luck.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Statistical Rethinking (2026 Edition) demonstrates that throwing all available covariates into a model invents fake associations whenever a shared effect (collider) is conditioned on. In addition, that hierarchical partial pooling cuts small-group MSE dramatically.
  - *Industrial Lab:* Experimentation, evaluation, and clinical-AI labs adopt explicit cause-and-effect maps before model fitting and multilevel shrinkage for multi-site / multi-benchmark evaluation slices.
  - *Industry:* Data-science and product-analytics teams repeatedly ship broken rankings and flawed A/B post-mortems by filtering on post-treatment outcomes (colliders) and overreacting to small-sample extreme stores or user cohorts.
  - *Gap Diagnosis:* Standard ML pipelines treat feature selection purely as 'add every column that boosts correlation,' directly violating causal graph rules and causing severe bias on interventional decisions.
- **Disproof Test:** Randomizing treatment breaks observational confounding, and giving every group thousands of samples makes raw averages converge to partial pooling.
- **SHA-256 Source Pin:** `a074cbcf5f037cef34f396b4071eee259cddccb397c7487545319e77dc810ae7` (`statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json`)

<!-- Speaker Notes: Direct system explanation for Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling: Filtering on a shared effect creates a fake link between two totally separate causes, so adding the wrong control column makes answers worse. Meanwhile, small groups hit extreme scores by pure luck. Drawing causal arrows first and blending tiny groups toward the overall average prevents both traps. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: a074cbcf5f037cef... (claims_allowed: false). -->

---

# Subtopic 4/4: Marginal-Evidence Occam's Razor & Sensor Attenuation Correction
**Maturity:** `emerging` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do noisy measuring tools shrink real trends toward zero even when you collect millions of readings?
- **When This Answer Flips:** When instrument blur is tiny relative to real spread—or when data clearly breaks a simple model. Naive slopes stay sharp and richer models earn higher credit.
- **What Actually Changes:** Probabilistic model evaluation integrates likelihood over all plausible parameter settings (marginal evidence) and models noisy inputs as measurements of hidden true variables.
- **Why the Mechanism Works:** Probability conservation automatically penalizes vague overly flexible models, while explicit sensor-error modeling restores slopes flattened by input noise.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** With finite data, peak-fit scoring overfits. And with noisy sensors, even infinite rows yield a systematically shrunk slope unless measurement error is modeled.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* David MacKay (Ch. 28) and Statistical Rethinking 2026 (Lecture 17) prove that marginal likelihood automatically penalizes over-flexible models by probability conservation, while ignoring noisy predictor sensors systematically flattens real slopes toward zero.
  - *Industrial Lab:* Scientific-ML and probabilistic-programming labs combine marginal-evidence model selection with compact internal measurement-error submodels so noisy instruments neither overfit nor understate physical laws.
  - *Industry:* Applied teams relying on raw self-reported surveys or uncalibrated IoT sensors routinely underestimate true business and clinical effects even on millions of rows. This happens because input noise bias does not average out with N.
  - *Gap Diagnosis:* Teams assume 'more rows fix noisy sensors' and 'cross-validation alone picks complexity,' missing that predictor measurement error attenuates slopes permanently at infinite N unless modeled explicitly.
- **Disproof Test:** If predictor measurement noise is tiny compared to true population variation, naive regression and compact internal error modeling give virtually identical slopes.
- **SHA-256 Source Pin:** `3d23388eea9064c86b6b0d0a3793c5a98ae5c92068997e9c934da53598c21dce` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json`)

<!-- Speaker Notes: Direct system explanation for Marginal-Evidence Occam's Razor & Sensor Attenuation Correction: Random blur on an input ruler makes high readings look too high and low readings too low, tilting the fitted trend flat toward zero no matter how many rows you collect. Meanwhile, overly flexible models spread their total credit too thin to beat a simple explanation that predicts the data cleanly. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: 3d23388eea9064c8... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `information_limits_convexity_and_causal_rigor` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json` (`8e304f73bfaea600...`)
  - `stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json` (`b54fe9279b31423c...`)
  - `statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json` (`a074cbcf5f037cef...`)
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json` (`3d23388eea9064c8...`)
- **Companion Whitepaper:** `docs/whitepapers/information_limits_convexity_and_causal_rigor.md`

<!-- Speaker Notes: Close the Information Theory, Convex Duality & Causal-Bayesian Rigor deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
