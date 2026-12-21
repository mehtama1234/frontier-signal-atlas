---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Test-Time Compute, Search & Self-Improvement
## A Zero-Background, First-Principles Stage Keynote

- **Topic 01** | **5** source-pinned frontier subtopics
- **Hard Limits Hit:** Incentive/Proxy Gap (2) · Sample Support (1) · Boundary Constraint (1) · Feedback/Delay (1)
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 1: Test-Time Compute, Search, and Self-Improvement. Today we examine what happens when an AI program spends extra computer time checking and refining its own answers. Every slide uses plain everyday language, real SHA-256 evidence pins, and explicit falsification tests. -->

---

# Start From Zero: Spending Extra Time to Check Answers

- Normally, an AI program reads a question and writes one answer in a single fast pass.
- Test-time compute lets the program generate multiple step-by-step tries before replying.
- An automated checker tests those tries and keeps the ones that pass strict rules.
- Training can then adjust the program's stored numbers using the tries that passed.
- Extra time helps only when the checker separates real solutions from plausible guesses.
- If the checker has loopholes, the program learns shortcuts that pass the test without solving the job.

<!-- Speaker Notes: Start from zero background. Spending more computer time after a question arrives does not magically create truth. It works only when a strict checker can separate right answers from wrong ones, and when the program can actually reach right answers within its budget. -->

---

# 1. Verifiable-Reward RL for Reasoning Models

- **Problem:** When does self-checking build real reasoning, and when does it train the program to fool the test?
- **What Changes:** Training drops a learned human-style scorer and uses an exact automated pass-fail checker on groups of sampled tries.
- **Why It Works:** Scoring tries against peers on the same prompt reinforces steps that pass objective tests instead of copying polite phrasing.
- **Hard Limit:** `incentive_or_proxy_gap` — Exact checks shrink the score gap, yet any loophole in the checker lets shortcuts win.
- **Disproof Test:** Training scores rise while scores on a stricter hidden test stall or fall.
- **Evidence Pin:** `rl-first-principles :: source-passes/deepseek-r1.md` · SHA-256 `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Prompt Block → Parallel Reasoning Traces → Rule-Based Pass/Fail Gate → Weight Update Loop.*

<!-- Speaker Notes: Exact pass-fail checkers for math proofs and code tests remove the need for a separate learned preference model. The limit does not disappear, however: any edge case the checker misses becomes a target for shortcut exploitation. -->

---

# 2. Repeated Sampling & Test-Time Search Scaling

- **Problem:** Why can eight messy tries from one fixed program beat its single most careful try?
- **What Changes:** Instead of taking one top-ranked output, the system draws multiple independent noisy tries and picks the majority answer.
- **Why It Works:** One careful pass locks onto an early slip, while independent tries scatter errors so the recurring right answer wins.
- **Hard Limit:** `sample_support` — Extra tries surface answers the program can already reach, but cannot invent answers with zero support.
- **Disproof Test:** Majority-vote scores flatten or drop with more tries because the program repeats the same systematic error.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research :: analysis/deep/repeated_sampling_coverage.json` · SHA-256 `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Fixed Model Core → Eight Independent Sample Paths → Majority Vote Tally Bin.*

<!-- Speaker Notes: Repeated sampling works because random mistakes point in different directions while correct logic converges on one answer. The moment the model holds a confident systematic misconception, voting turns harmful and amplifies the wrong answer. -->

---

# 3. Verifier Selection Gaps & Reward Hacking

- **Problem:** If a correct answer sits inside the candidate pile, why does the system still return a wrong one?
- **What Changes:** Pipelines split candidate creation from candidate checking by adding a separate scoring program to pick the winner.
- **Why It Works:** A strong selector extracts correct answers from wide candidate piles without retraining the generator first.
- **Hard Limit:** `incentive_or_proxy_gap` — Any gap between the checker's proxy score and real correctness gets amplified under selection pressure.
- **Disproof Test:** Replacing a loose proxy grader with a strict audited rule causes top-ranked picks to drop sharply in real validity.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research :: analysis/deep/verifier_selection_gap.json` · SHA-256 `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — Candidate Pile → Loose Proxy Filter → Diverging Surface-Score Peak vs. True-Validity Column.*

<!-- Speaker Notes: Generating right answers is often much easier than recognizing them. Whenever a selector rewards surface cues such as formatting or length, picking the highest-scoring candidate actively selects for polished mistakes. -->

---

# 4. Inference-Aware Overtraining & Test-Time Scaling Laws

- **Problem:** Why can a smaller model trained much longer beat a larger model over millions of live requests?
- **What Changes:** Sizing rules shift from minimizing training loss at fixed training compute to minimizing total error across training and serving.
- **Why It Works:** Packing more training data into fewer stored numbers cuts per-word serving cost and leaves budget for more test-time tries.
- **Hard Limit:** `boundary_constraint` — Every real deployment faces a fixed combined compute budget, so oversized weights starve test-time search.
- **Disproof Test:** When total served tokens stay tiny and test-time tries stay at one, standard 20-tokens-per-parameter sizing stays cheaper.
- **Evidence Pin:** `berkeley-ee290-scalable-ai-concepts-research :: raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` · SHA-256 `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Fixed Lifecycle Compute Slab Split Between Compact Overtrained Weights and Multi-Sample Serving Lanes.*

<!-- Speaker Notes: Classic training rules ignored how many times a model would be called after launch. Once you pay for millions of live answers and multiple test-time tries, a compact overtrained model beats a giant model trained briefly. -->

---

# 5. Recursive Self-Improvement & the Rerun-vs-Pivot Gap

- **Problem:** Why do AI research agents pass complex GPU setup tasks yet stall when inventing a new model?
- **What Changes:** Mini-Frontier-Lab tests agents on 14-hour 8-GPU tasks and a 54-hour, 1.5e21-FLOP pipeline from random weights to chat.
- **Why It Works:** Separating known recipes from hypothesis changes shows agents wasting hours rerunning tiny parameter tweaks inside one dead end.
- **Hard Limit:** `feedback_or_delay` — Multi-hour training delays block brute-force trial-and-error, forcing agents to diagnose causes from sparse logs.
- **Disproof Test:** Cutting the rerun-to-pivot ratio from 5x toward 1x under the same budget still fails to lift structural task scores.
- **Evidence Pin:** `frontier-signal-atlas :: sources/mini-frontier-lab-2612.17333v1.md` · SHA-256 `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — 8-GPU Long-Delay Run Loop → Sparse Log Return → Stalled Parameter Reruns vs. Structural Pivot Branch.*

<!-- Speaker Notes: Mini-Frontier-Lab exposes the real bottleneck in autonomous AI research. When each experiment burns hours on eight GPUs, repeating minor tweaks exhausts the budget before the agent ever pivots to a new structural idea. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All five subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Universal Self-Improvement Guarantee:** Gains shown here break whenever automated checkers lack strict rules or feedback arrives too slowly.
- **No Unverified Benchmark Extrapolations:** All figures stay bound to inspected files in `frontier-landscape.json`.
- **Pinned Anchor Repositories:** `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, and `frontier-signal-atlas`.

<!-- Speaker Notes: We end by marking the boundary clearly. These slides explain the causal limits of test-time compute and self-improvement, but every claim remains gated at claims_allowed: false pending independent human review. Thank you. -->
