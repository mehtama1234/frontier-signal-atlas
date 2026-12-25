---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Four Mathematical Laws That Limit Compression, Best Answers, and Cause
## Why More Data Alone Cannot Beat Coding Floors, Fake Controls, or Blur

- Why language prediction obeys the exact same floor as lossless data compression.
- How single-valley lower bounds prove when a solution is truly the global best.
- Why bad control variables and tiny sample groups create false causal stories.
- How automatic complexity penalties protect forecasts under noisy measurements.

<!-- Speaker Notes: Welcome. Today we examine four mathematical laws that govern every AI program: lossless compression floors, provable best-answer bounds, cause-and-effect traps, and noisy measurement correction. Every slide starts from zero background. -->

---

# Why Bigger Datasets Cannot Bypass Arithmetic Floors or Noisy Measurements

- Before any program runs, basic arithmetic sets strict floors on compression, tuning, and statistical conclusions.
- No lossless code shrinks random data below its true unpredictability, and wrong probability guesses waste extra bits.
- Without a single-valley shape, a search can stop in a poor local minimum with no proof of closeness.
- Filtering on a shared outcome column can manufacture fake negative links out of unrelated numbers.
- Even 1,000,000 rows cut a real slope in half whenever input sensor blur equals true signal spread.

<!-- Speaker Notes: Engineering teams often try to bypass mathematical limits with bigger datasets or larger models. These four laws show where more rows alone cannot help, and what exact structural fix actually clears the limit. -->

---

# 1. Language Prediction Obeys the Exact Floor of Lossless Data Compression
## Matching True Symbol Frequencies Cuts Sequence Length and Removes Wasted Bits

- **Problem:** Fixed-width text codes waste sequence length, and poor probability guesses waste extra bits on every predicted symbol.
- **What Changes:** Unify common word-piece splitting and prediction-loss training as shortest-length lossless coding targeting true stream unpredictability.
- **Concrete Math:** If "A" appears 75% and "B" 25%, giving "A" 1 bit and "B" 2 bits averages 0.75 × 1 + 0.25 × 2 = 1.25 bits, versus 2 fixed bits.
- **Why It Works:** Shorter codes for frequent pieces cut sequence length, and matching true frequencies removes wasted mismatch bits.
- **Hard Limit:** `information` (`deploying`) — no lossless code shrinks below true unpredictability, and wrong guesses always pay a bit penalty.
- **Disproof Test:** Falsified if any lossless text splitter or language model shrinks uniform random bytes below 8 bits per byte without collisions.
- **Evidence Pin:** `david-mackay-information-theory-concepts-research` · `sha256: 8e304f73bfaea6006f0d2b5e4482a2ef8ffed38fc1fae3c9815632fa529fa2a4`

*Visual Cue: 2.5D Isometric Cutaway — Raw Byte Stream Entering Variable-Length Word-Piece Encoder Against a Hard Shannon Unpredictability Floor.*

<!-- Speaker Notes: Training a language model on prediction error is mathematically identical to building the shortest lossless code. On pure uniform random bytes with all 256 values equally likely, no splitter or model can shrink the stream below 8 bits per byte. -->

---

# 2. Single-Valley Lower Bounds Prove When a Plan Is Truly Best
## Driving Upper Cost and Lower Floor Together Certifies Exact Global Optimality

- **Problem:** Multi-valley searches can halt in a poor local minimum without ever revealing how much cost they missed.
- **What Changes:** Write resource, control, and safety subproblems as single-valley programs solved with smooth barrier paths and lower-bound receipts.
- **Concrete Math:** If a valid plan costs 102 dollars and a mathematical floor proves no plan costs under 100 dollars, the gap is 102 - 100 = 2 dollars.
- **Why It Works:** Every local low point is the global best, active limits stand out cleanly, and driving the gap to 0 certifies optimality.
- **Hard Limit:** `boundary_constraint` (`deploying`) — discrete yes-or-no jumps break the single-minimum guarantee and leave a permanent gap.
- **Disproof Test:** Adding discrete integer switches or extra multi-valley curves opens a non-zero gap between the lower floor and the true best answer.
- **Evidence Pin:** `stanford-ee364a-convex-optimization-concepts-research` · `sha256: b54fe9279b31423cd8b3c65098defc8cbfbed20672db2c7f2d17ca0122f28776`

*Visual Cue: 2.5D Isometric Cutaway — Single-Valley Curve With Upper Candidate Cost and Lower Mathematical Floor Converging to Zero Gap.*

<!-- Speaker Notes: A mathematical lower floor gives you a receipt. When the upper candidate cost of 100 dollars meets the lower bound of 100 dollars, you proved no cheaper feasible answer exists anywhere. Discrete yes-or-no jumps break that receipt. -->

---

# 3. Causal Arrow Maps Prevent Fake Links and Stabilize Tiny Groups
## Skipping Shared-Effect Filters and Pooling Small Groups Stops False Statistical Stories

- **Problem:** Filtering on extra columns can manufacture fake links, while tiny noisy groups top raw rankings purely by chance.
- **What Changes:** Draw the cause-and-effect arrow map before picking controls, and pull tiny groups toward the overall average via multilevel pooling.
- **Concrete Math:** Admitting players with height + speed >= 10 forces height 3 to have speed >= 7, creating a fake negative link. A 2-patient clinic at 100% pulls toward the 50% baseline.
- **Why It Works:** Leaving shared-effect columns unconditioned blocks manufactured bias, while partial pooling calms tiny groups without distorting 2,000-row groups.
- **Hard Limit:** `sample_support` (`deploying`) — raw data tables look identical for shared causes and shared effects, and tiny groups are dominated by chance.
- **Disproof Test:** Randomizing treatment breaks observational confounding, and giving every group 2,000 samples makes raw averages match partial pooling.
- **Evidence Pin:** `statistical-rethinking-2026-concepts-research` · `sha256: a074cbcf5f037cef34f396b4071eee259cddccb397c7487545319e77dc810ae7`

*Visual Cue: 2.5D Isometric Cutaway — Shared-Cause vs. Shared-Effect Arrow Map Next to Small Noisy Group Bars Pulling Toward the Overall Average.*

<!-- Speaker Notes: Never throw every available column into a regression. Adjusting for a shared cause removes bias, while adjusting for a shared effect invents fake correlation. Multilevel pooling stabilizes tiny groups while leaving large groups untouched. -->

---

# 4. Total Probability Penalties and Blur Models Restore True Signal Slopes
## Summing Across All Plausible Settings and Modeling Input Blur Stops Noise Bias

- **Problem:** Peak-fit scoring memorizes random noise, and noisy input sensors flatten real slopes toward zero even with 1,000,000 rows.
- **What Changes:** Score models by summing probability across all plausible settings, and model noisy readings as blurred copies of true hidden values.
- **Concrete Math:** Spreading 100% probability over 10 outcomes gives 10% each versus 0.1% over 1,000 outcomes (a 100x edge). Equal signal and blur variance (100 each) halves the measured slope (100 / 200 = 0.5).
- **Why It Works:** Total probability conservation penalizes overly flexible rules automatically, while modeling sensor blur restores the true steeper slope.
- **Hard Limit:** `sample_support` (`emerging`) — finite data rewards memorizing noise, and unmodeled input blur causes permanent slope flattening.
- **Disproof Test:** If sensor blur variance is tiny (1 versus 100 signal variance), plain line fitting and blur-corrected fitting give nearly identical slopes.
- **Evidence Pin:** `david-mackay-information-theory-concepts-research` · `sha256: 3d23388eea9064c86b6b0d0a3793c5a98ae5c92068997e9c934da53598c21dce`

*Visual Cue: 2.5D Isometric Cutaway — True Steep Signal Flattened by Sensor Blur vs. Restored Hidden-Value Slope and Total Evidence Volume.*

<!-- Speaker Notes: More rows do not fix noisy input measurements; they only lock in the halved slope with tighter bars. Explicitly modeling the sensor blur restores the true slope, and total probability scoring guards against overly flexible models automatically. -->

---

# Next 3 to 5 Years: Certified Solvers and Causal Checks Enter Production

- **Milestones:** Automated single-valley solvers embed inside live cloud and grid schedulers, while causal arrow checks and sensor-blur corrections enter standard analytics suites.
- **Walls That Move Next:** Fast single-valley solvers run in milliseconds on standard chips, while lossless coding floors (`information`) and observational arrow limits (`sample_support`) never bend.
- **Concrete Math:** Suppose a single-valley solver cuts daily fleet fuel cost from $100,000 to $97,000 with a $100 provable gap, saving $1,095,000 per year.
- **What Settles the Debate:** Compare blur-corrected causal estimates and certified lower-bound schedules against opaque predictors in randomized live holdout trials.
- **What Stalls:** Purely observational dashboards promising automatic cause discovery from raw tables, and lossless compressors claiming to shrink random encrypted bytes.

*Visual Cue: 2.5D Isometric Cutaway — Automated Single-Valley Solver Returning a $97,000 Certified Plan With a $100 Lower-Bound Receipt.*

<!-- Speaker Notes: Over the next three to five years, these four mathematical laws move directly into automated production tools. Fast single-valley solvers deliver millisecond cost receipts, while blur-corrected causal estimators stop teams from acting on fake correlations. -->

---

# Commercial Value Sits in Certified Dispatch Engines and Causal Audit Tools

- **Who Pays:** Logistics fleets, power grids, hospital networks, ad platforms, and finance teams making high-stakes pricing, routing, and clinical allocation decisions.
- **Plain Unit Economics:** Suppose a bad observational control misallocates a $10,000,000 marketing or drug budget by 10% ($1,000,000 wasted). A $100,000 causal audit pays back 10-to-1.
- **Where Durable Value Sits:** Basic curve fitting and open solvers are widely available. Durable value sits in domain-verified causal arrow libraries, sensor-blur accuracy check workflows, and certified decision engines.
- **Build vs. Buy:** Teams should buy standard single-valley solver libraries and multilevel modeling tools, while building private causal arrow diagrams and randomized holdout experiments internally.
- **Concrete Product Wedges:** Certified single-valley grid and fleet schedulers, automated shared-effect dataset checkers, and sensor-blur-corrected clinical and industrial live readings analyzers.

*Visual Cue: 2.5D Isometric Cutaway — Automated Causal Checker Flagging Shared-Effect Traps Before a $10,000,000 Budget Allocation.*

<!-- Speaker Notes: Open solver libraries make basic tuning free, so commercial value sits in domain-grounded decision engines. Organizations pay heavily for tools that certify exact cost savings, catch fake control traps, and correct noisy sensor bias before budgets move. -->

---

# Evidence Boundary: Draft Claims Require Human Review and Domain Causal Arrows

- **No Human-Approved Production Claims (`claims_allowed: false`):** All four subtopics remain draft awaiting human review until human review completes.
- **No Domain-Specific Causal Discovery Guarantees:** Causal arrow maps must be defended from domain physics or randomized experiments, not guessed from tables alone.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
 - `david-mackay-information-theory-concepts-research`
 - `stanford-ee364a-convex-optimization-concepts-research`
 - `statistical-rethinking-2026-concepts-research`

<!-- Speaker Notes: Mathematical guarantees hold only when their assumptions hold. Multi-valley jumps, unmodeled shared causes, and unverified human reviews remain outside these proofs. Thank you. -->
