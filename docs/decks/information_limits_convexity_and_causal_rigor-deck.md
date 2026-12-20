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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Information Theory, Convex Duality & Causal-Bayesian Rigor. We cover 4 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Information Theory, Convex Duality & Causal-Bayesian Rigor

In everyday terms, **Information Theory, Convex Duality & Causal-Bayesian Rigor** asks where real systems hit hard physical, data, time, or rule walls across **4 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Sample Support Limit (`sample_support`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Shannon Coding Floors, KL Mismatch & Subword Token Compression | `deploying` | `information` |
| 2 | Convex Duality Certificates, KKT Slackness & Log-Barrier Paths | `deploying` | `boundary_constraint` |
| 3 | Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling | `deploying` | `sample_support` |
| 4 | Marginal-Evidence Occam's Razor & Sensor Attenuation Correction | `emerging` | `sample_support` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`david-mackay-information-theory-concepts-research`, `stanford-ee364a-convex-optimization-concepts-research`, `statistical-rethinking-2026-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 4 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (1), `boundary_constraint` (1), `sample_support` (2) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Information Theory, Convex Duality & Causal-Bayesian Rigor in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/4: Shannon Coding Floors, KL Mismatch & Subword Token Compression
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why is training a language model the exact same problem as building the shortest possible lossless code?
- **Why It Is Hard:** If a stream is pure uniform random noise with zero repeating structure, no code or model can shrink it below raw length.
- **Why the Mechanism Works:** Matching symbol lengths and predicted probabilities to true stream frequencies minimizes both sequence length (quadratic attention cost) and wasted mismatch bits.
- **Fundamental Limit (`information`):** No lossless representation can compress below true source entropy, and every mismatch between model Q and reality P pays a strict non-negative bit penalty.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* David MacKay's ITILA and Stanford CS336 (Spring 2026) prove that next-token cross-entropy loss is literally average compressed message length: Shannon entropy sets the unbreakable floor and KL divergence measures exact extra bits wasted by model mismatch.
  - *Industrial Lab:* Pretraining labs evaluate tokenizers by bytes-per-token fertility and treat frontier language modeling as universal lossless compression across text, code, and multimodal streams.
  - *Industry:* Production LLM teams routinely overlook tokenizer mismatch on non-English languages, JSON, and domain logs—paying 2x–4x extra inference tokens and latency purely from poor coding efficiency.
  - *Gap Diagnosis:* Teams treat cross-entropy as an abstract ML score and tokenization as a minor preprocessing detail, whereas MacKay's coding theorem proves every extra bit of mismatch translates directly into sequence length, memory, and dollar cost.
- **Disproof Test:** Falsified if any lossless tokenizer or language model compresses uniformly random bytes below raw fixed-width length without collisions.
- **SHA-256 Source Pin:** `8e304f73bfaea6006f0d2b5e4482a2ef8ffed38fc1fae3c9815632fa529fa2a4` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json`)

<!-- Speaker Notes: Everyday picture for Shannon Coding Floors, KL Mismatch & Subword Token Compression: Using a French Morse code table to send English telegrams: every word still arrives intact, but common English letters get long codes and triple your telegraph bill. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 8e304f73bfaea600... (claims_allowed: false). -->

---

# Subtopic 2/4: Convex Duality Certificates, KKT Slackness & Log-Barrier Paths
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `stanford-ee364a-convex-optimization-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When can an optimizer prove it found the exact best answer on the whole map instead of merely hoping it did not get stuck?
- **Why It Is Hard:** If the problem has discrete yes-or-no jumps or extra hills, a permanent gap can remain between the best floor and the true answer.
- **Why the Mechanism Works:** Every local valley is guaranteed global, KKT complementary slackness identifies exact bottleneck constraints, and the duality gap bounds remaining error to zero.
- **Fundamental Limit (`boundary_constraint`):** Non-convex heuristics can stop early in poor local traps without ever knowing how much cost or safety margin they left behind.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Stanford EE364A (Boyd & Vandenberghe) proves that convex formulations eliminate non-global local traps, produce exact primal-dual optimality certificates under Slater's condition, and solve hard constraints in polynomial time via log-barrier paths.
  - *Industrial Lab:* Control, robotics, and ML-systems labs embed fast convex QPs/SOCPs (OSQP, Clarabel, GCS) inside real-time safety filters, resource schedulers, and motion planners where formal optimality guarantees are non-negotiable.
  - *Industry:* Cloud routing, power-grid dispatch, and portfolio engines rely on convex relaxations and KKT shadow prices to prove global optimality and pinpoint exact active bottlenecks in milliseconds.
  - *Gap Diagnosis:* Deep-learning engineers often default to heuristic non-convex gradient search even on subproblems (routing, safety projection, resource allocation) that have exact convex formulations with zero-gap certificates.
- **Disproof Test:** Adding discrete integer choices or non-convex ripples breaks the single-bowl guarantee and opens a non-zero duality gap.
- **SHA-256 Source Pin:** `b54fe9279b31423cd8b3c65098defc8cbfbed20672db2c7f2d17ca0122f28776` (`stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json`)

<!-- Speaker Notes: Everyday picture for Convex Duality Certificates, KKT Slackness & Log-Barrier Paths: Weighing a parcel between a guaranteed floor scale and ceiling scale until both needles meet—proving exact optimality with zero guesswork. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: b54fe9279b31423c... (claims_allowed: false). -->

---

# Subtopic 3/4: Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `statistical-rethinking-2026-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can adding more control columns to a study invent fake patterns, and why do tiny groups always top raw rankings?
- **Why It Is Hard:** When a third variable is a shared cause rather than a shared effect, controlling for it removes bias; and when a group has huge data, blending barely moves it.
- **Why the Mechanism Works:** Keeping colliders out prevents manufactured selection bias, while partial pooling shrinks noisy small-group extremes without distorting large well-measured groups.
- **Fundamental Limit (`sample_support`):** Observational tables look identical for forks and colliders, and isolated small-group averages are dominated by random luck.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Statistical Rethinking (2026 Edition) demonstrates that throwing all available covariates into a model invents fake associations whenever a shared effect (collider) is conditioned on, and that hierarchical partial pooling cuts small-group MSE dramatically.
  - *Industrial Lab:* Experimentation, evaluation, and clinical-AI labs adopt explicit causal DAGs before model fitting and multilevel shrinkage for multi-site / multi-benchmark evaluation slices.
  - *Industry:* Data-science and product-analytics teams repeatedly ship broken rankings and flawed A/B post-mortems by filtering on post-treatment outcomes (colliders) and overreacting to small-sample extreme stores or user cohorts.
  - *Gap Diagnosis:* Standard ML pipelines treat feature selection purely as 'add every column that boosts correlation,' directly violating causal graph rules and causing severe bias on interventional decisions.
- **Disproof Test:** Randomizing treatment breaks observational confounding, and giving every group thousands of samples makes raw averages converge to partial pooling.
- **SHA-256 Source Pin:** `a074cbcf5f037cef34f396b4071eee259cddccb397c7487545319e77dc810ae7` (`statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json`)

<!-- Speaker Notes: Everyday picture for Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling: Judging a rookie with 5 at-bats by blending toward the league average—and never judging whether talent causes luck by surveying only Oscar winners. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: a074cbcf5f037cef... (claims_allowed: false). -->

---

# Subtopic 4/4: Marginal-Evidence Occam's Razor & Sensor Attenuation Correction
**Maturity:** `emerging` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `david-mackay-information-theory-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do noisy measuring tools shrink real trends toward zero even when you collect millions of readings?
- **Why It Is Hard:** When instrument blur is tiny relative to real spread—or when data clearly breaks a simple model—naive slopes stay sharp and richer models earn higher credit.
- **Why the Mechanism Works:** Probability conservation automatically penalizes vague overly flexible models, while explicit sensor-error modeling restores slopes flattened by input noise.
- **Fundamental Limit (`sample_support`):** With finite data, peak-fit scoring overfits; and with noisy sensors, even infinite rows yield a systematically shrunk slope unless measurement error is modeled.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* David MacKay (Ch. 28) and Statistical Rethinking 2026 (Lecture 17) prove that marginal likelihood automatically penalizes over-flexible models by probability conservation, while ignoring noisy predictor sensors systematically flattens real slopes toward zero.
  - *Industrial Lab:* Scientific-ML and probabilistic-programming labs combine marginal-evidence model selection with latent measurement-error submodels so noisy instruments neither overfit nor understate physical laws.
  - *Industry:* Applied teams relying on raw self-reported surveys or uncalibrated IoT sensors routinely underestimate true business and clinical effects even on millions of rows, because input noise bias does not average out with N.
  - *Gap Diagnosis:* Teams assume 'more rows fix noisy sensors' and 'cross-validation alone picks complexity,' missing that predictor measurement error attenuates slopes permanently at infinite N unless modeled explicitly.
- **Disproof Test:** If predictor measurement noise is tiny compared to true population variation, naive regression and latent error modeling give virtually identical slopes.
- **SHA-256 Source Pin:** `3d23388eea9064c86b6b0d0a3793c5a98ae5c92068997e9c934da53598c21dce` (`david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json`)

<!-- Speaker Notes: Everyday picture for Marginal-Evidence Occam's Razor & Sensor Attenuation Correction: Reading a blurry ruler makes tall and short bars look closer together than they are, flattening the real trend no matter how many bars you measure. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 3d23388eea9064c8... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `information_limits_convexity_and_causal_rigor` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/shannon-source-coding-limit.json` (`8e304f73bfaea600...`)
  - `stanford-ee364a-convex-optimization-concepts-research` -> `analysis/why-ladder/lagrange-duality-and-slater.json` (`b54fe9279b31423c...`)
  - `statistical-rethinking-2026-concepts-research` -> `analysis/why-ladder/fork-pipe-collider-confounds.json` (`a074cbcf5f037cef...`)
  - `david-mackay-information-theory-concepts-research` -> `analysis/why-ladder/bayesian-occams-razor.json` (`3d23388eea9064c8...`)
- **Companion Whitepaper:** `docs/whitepapers/information_limits_convexity_and_causal_rigor.md`

<!-- Speaker Notes: Close the Information Theory, Convex Duality & Causal-Bayesian Rigor deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
