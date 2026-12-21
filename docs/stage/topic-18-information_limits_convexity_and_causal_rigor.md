---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Information Theory, Convex Duality & Causal-Bayesian Rigor
## Topic 18 — A Zero-Background, First-Principles Keynote

- **4** source-pinned frontier subtopics | **3** hard mathematical and data walls
- Anchored in `david-mackay-information-theory`, `stanford-ee364a`, and `statistical-rethinking-2026`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`review_status: draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 18. Today we examine four mathematical foundations that govern every AI system: lossless compression limits, provable optimization bounds, causal graph traps, and noisy measurement correction. Every slide starts from zero background. -->

---

# Start From Zero: Four Mathematical Laws That Never Bend

- Before any neural network runs, basic math sets strict floors on compression, optimization, and inference.
- No lossless code can shrink random data below its true entropy, and wrong probabilities always waste extra bits.
- Without convex structure, an optimizer can stop in a poor local trap without knowing how far off it sits.
- Adding the wrong control column to a data table can invent fake correlations out of thin air.
- Even millions of rows flatten real trends toward zero whenever the input sensor itself carries random measurement noise.

<!-- Speaker Notes: Engineering teams often try to fix math walls with bigger datasets or larger models. These four laws show where more rows alone cannot help, and what exact structural fix actually clears the wall. -->

---

# 1. Language Modeling Is Lossless Compression
## Shannon Coding Floors, KL Mismatch & Subword Token Compression

- **Problem:** Uncompressed text wastes sequence length, and poor probability guesses waste extra bits on every predicted symbol.
- **What Changes:** Unify subword tokenization and cross-entropy training as optimal variable-length coding targeting the source entropy floor.
- **Why It Works:** Matching token lengths and predicted probabilities to real frequencies shortens sequences and trims mismatch bits.
- **Hard Limit:** `information` (`deploying`) — no lossless code compresses below true source entropy, and probability mismatch always pays a penalty.
- **Disproof Test:** Falsified if any lossless tokenizer or language model compresses uniform random bytes below raw length without collisions.
- **Evidence Pin:** `david-mackay-information-theory-concepts-research` · `sha256: 8e304f73bfaea6006f0d2b5e4482a2ef8ffed38fc1fae3c9815632fa529fa2a4`

*Visual Cue: 2.5D Isometric Cutaway — Raw Byte Stream Entering Variable-Length Subword Encoder Against a Hard Shannon Entropy Floor.*

<!-- Speaker Notes: Training a language model with cross-entropy loss is mathematically identical to building the shortest possible lossless code. If a stream is pure uniform noise with zero repeating pattern, no tokenizer or model can shrink it below its raw size. -->

---

# 2. Proving You Found the Exact Global Best
## Convex Duality Certificates, KKT Slackness & Log-Barrier Paths

- **Problem:** Non-convex search routines can stop in a poor local valley without ever revealing how much cost they missed.
- **What Changes:** Cast resource, control, and safety subproblems as convex programs solved with log-barrier methods and primal-dual certificates.
- **Why It Works:** Every local minimum is guaranteed global, KKT conditions pinpoint active bottlenecks, and the duality gap bounds remaining error to zero.
- **Hard Limit:** `boundary_constraint` (`deploying`) — discrete jumps or non-convex ripples break the single-valley guarantee and leave a permanent gap.
- **Disproof Test:** Adding discrete integer switches or extra non-convex hills opens a non-zero gap between the dual floor and the true optimum.
- **Evidence Pin:** `stanford-ee364a-convex-optimization-concepts-research` · `sha256: b54fe9279b31423cd8b3c65098defc8cbfbed20672db2c7f2d17ca0122f28776`

*Visual Cue: 2.5D Isometric Cutaway — Single Convex Bowl With Upper Primal Point and Lower Dual Floor Converging to Zero Gap.*

<!-- Speaker Notes: A dual floor gives you a mathematical receipt. When the upper candidate cost meets the lower dual bound, you have proved no better feasible answer exists anywhere on the map. Discrete yes-or-no jumps break that receipt. -->

---

# 3. Avoiding Fake Controls & Tiny-Group Extremes
## Causal DAGs, Collider Bias Traps & Hierarchical Partial Pooling

- **Problem:** Adding extra control columns can manufacture fake patterns, while tiny noisy groups always top raw rankings by chance.
- **What Changes:** Declare the causal arrow graph before choosing controls, and pool small groups toward the learned population via hierarchical models.
- **Why It Works:** Blocking shared-effect colliders stops manufactured bias, while partial pooling shrinks noisy small groups without distorting large ones.
- **Hard Limit:** `sample_support` (`deploying`) — observational tables look identical for forks and colliders, and tiny groups are dominated by random luck.
- **Disproof Test:** Randomizing treatment breaks confounding, and giving every group thousands of samples makes raw averages match partial pooling.
- **Evidence Pin:** `statistical-rethinking-2026-concepts-research` · `sha256: a074cbcf5f037cef34f396b4071eee259cddccb397c7487545319e77dc810ae7`

*Visual Cue: 2.5D Isometric Cutaway — Fork vs. Collider Arrow Graph Next to Small Noisy Group Bars Shrinking Toward the Population Mean.*

<!-- Speaker Notes: Never throw every available column into a regression. Controlling for a shared cause removes bias, but controlling for a shared effect creates fake correlation. Likewise, hierarchical pooling stabilizes small groups while leaving huge well-measured groups untouched. -->

---

# 4. Automatic Complexity Penalties & Noisy Sensors
## Marginal-Evidence Occam's Razor & Sensor Attenuation Correction

- **Problem:** Peak-fit scoring overfits finite data, and noisy input sensors flatten real slopes toward zero even with millions of rows.
- **What Changes:** Score models by integrating likelihood across all plausible settings, and model noisy inputs as readings of hidden true values.
- **Why It Works:** Probability conservation penalizes vague overly flexible models automatically, while latent error modeling restores flattened slopes.
- **Hard Limit:** `sample_support` (`emerging`) — finite data rewards overfitting, and unmodeled input noise causes permanent attenuation bias.
- **Disproof Test:** If sensor noise is tiny compared to real population spread, plain regression and latent error modeling yield nearly identical slopes.
- **Evidence Pin:** `david-mackay-information-theory-concepts-research` · `sha256: 3d23388eea9064c86b6b0d0a3793c5a98ae5c92068997e9c934da53598c21dce`

*Visual Cue: 2.5D Isometric Cutaway — True Steep Signal Flattened by Sensor Blur vs. Restored Latent Slope and Normalized Evidence Volume.*

<!-- Speaker Notes: More rows do not fix noisy input measurements; they only lock in the wrong flattened slope with higher confidence. Explicitly modeling the sensor blur restores the true slope, and marginal evidence automatically guards against overly flexible models. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All four subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Domain-Specific Causal Discovery Guarantees:** Causal arrow graphs must be defended from domain physics or randomized experiments, not guessed from tables alone.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `david-mackay-information-theory-concepts-research`
  - `stanford-ee364a-convex-optimization-concepts-research`
  - `statistical-rethinking-2026-concepts-research`

<!-- Speaker Notes: Mathematical guarantees hold only when their assumptions hold. Non-convex jumps, unmodeled confounders, and unverified human reviews remain outside these proofs. Thank you. -->
