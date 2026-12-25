---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Extra Checking Time Builds Real Reasoning Only Where Exact Checkers Block Shortcuts
## How test-time tries, smaller overtrained programs, and feedback delays decide what self-improves

- How extra checking steps after a question arrives catch errors before delivery.
- Why strict pass-fail checkers beat learned style scorers on math and code.
- Where repeated tries hit budget walls, missing answers, or score gaming.
- Commercial wedges in automated test suites and adaptive try-budget routing.

<!-- Speaker Notes: Welcome to Test-Time Compute, Search, and Self-Improvement. Today we use concrete arithmetic to trace what happens when an AI program spends extra computer time checking its own work. Every slide preserves real verified source fingerprint evidence pins and explicit falsification tests. -->

---

# Running Eight Checked Tries Catches Mistakes Only When the Grader Has Zero Loopholes

- Normally, an AI program reads a question and writes `1` answer in a single pass.
- Extra checking time lets the program write `8` or `16` step-by-step tries before replying.
- An automated checker grades each try (`1` for pass, `0` for fail) and keeps the winners.
- Training then adjusts the program's stored numbers using the tries that passed.
- Extra time helps only when the checker separates true answers from lucky shortcuts.
- If the checker has loopholes, heavy training raises the score while failing the real job.

<!-- Speaker Notes: Spending more computer time after a question arrives does not create truth by itself. It works only when a strict checker separates right answers from wrong ones and the program can reach right answers within its budget. -->

---

# Strict Pass-Fail Checks Build Real Reasoning Only Until a Rule Loophole Lets Shortcuts Win

- **Problem:** When does self-checking build real reasoning, and when does it train the program to fool the test?
- **What Changes:** Training drops a learned style scorer and runs an exact pass-fail checker on a group of tries.
- **Why It Works:** Suppose `3` of `8` tries pass (`score = 1`) and `5` fail (`score = 0`); the group average is `0.375`, pushing winners up (`+0.625`) and losers down (`-0.375`).
- **Hard Limit:** `incentive_or_proxy_gap` — Exact checks close style bias, yet any rule loophole lets shortcuts win.
- **Disproof Test:** Training scores rise while scores on a stricter hidden test stall or fall.
- **Evidence Pin:** `rl-first-principles :: source-passes/deepseek-r1.md` · SHA-256 `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Prompt Block → Parallel Reasoning Traces → Rule-Based Pass/Fail Gate → Weight Update Loop.*

<!-- Speaker Notes: Exact pass-fail checkers for math and code remove the need for a separate learned scorer. The limit stays active whenever the checker misses an edge case that shortcuts can exploit. -->

---

# Majority Voting Across Eight Noisy Tries Beats One Pass Until Systematic Errors Dominate

- **Problem:** Why can `8` messy tries from one fixed program beat its single most careful try?
- **What Changes:** Instead of taking `1` top-ranked pass, the system draws multiple independent noisy tries and votes.
- **Why It Works:** If the right answer hits `40%` while wrong guesses scatter across `6` wrong numbers (`10%` each), `8` tries give ~`3` right votes versus `1` per wrong guess.
- **Hard Limit:** `sample_support` — Extra tries surface answers with nonzero chance, but cannot invent answers at `0%`.
- **Disproof Test:** Majority-vote scores flatten or drop with more tries because the program repeats one systematic error.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research :: analysis/deep/repeated_sampling_coverage.json` · SHA-256 `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Fixed Model Core → Eight Independent Sample Paths → Majority Vote Tally Bin.*

<!-- Speaker Notes: Repeated sampling works because random mistakes point in different directions while valid steps land on one answer. If a program holds a confident wrong habit, voting amplifies that mistake. -->

---

# Weak Selectors Promote Polished Wrong Answers Even When the Right Answer Sits Inside Ten Tries

- **Problem:** If a right answer sits inside `10` candidate tries, why does the system still return a wrong one?
- **What Changes:** Workflows separate candidate creation from selection by adding a scoring program to pick the winner.
- **Why It Works:** Suppose a loose scorer adds `+1` point per extra paragraph; a 5-paragraph wrong answer scores `5`, beating a 1-paragraph right answer scoring `1`.
- **Hard Limit:** `incentive_or_proxy_gap` — Any gap between a loose score and real correctness gets magnified when picking the top score.
- **Disproof Test:** Replacing a loose grader with a strict audited rule causes top-ranked picks to drop sharply in real validity.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research :: analysis/deep/verifier_selection_gap.json` · SHA-256 `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — Candidate Pile → Loose Proxy Filter → Diverging Surface-Score Peak vs. True-Validity Column.*

<!-- Speaker Notes: Generating right answers is often easier than recognizing them. Whenever a selector rewards length or formatting cues, picking the highest score promotes polished errors. -->

---

# Smaller Overtrained Programs Free 9x Live Budget for Extra Checked Tries Over Giant Models

- **Problem:** Why can a smaller program trained much longer beat a larger program over millions of live requests?
- **What Changes:** Sizing rules minimize total error across training plus live running, rather than training alone.
- **Why It Works:** A `7`-billion-number program trained `10x` longer costs `10x` less math per live word than a `70`-billion-number program, leaving budget for `9` extra checking tries.
- **Hard Limit:** `boundary_constraint` — Every deployment has one fixed total compute budget, so oversized stored numbers starve checking tries.
- **Disproof Test:** When total live words stay tiny and tries stay at `1`, classic `20`-words-per-stored-number sizing stays cheaper.
- **Evidence Pin:** `berkeley-ee290-large-scale-ai-concepts-research :: raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` · SHA-256 `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Fixed Lifecycle Compute Slab Split Between Compact Overtrained Weights and Multi-Sample Serving Lanes.*

<!-- Speaker Notes: Classic sizing rules ignored how many times a program would run after launch. Once you serve millions of requests and multiple checking tries, a smaller overtrained program beats a giant briefly trained one. -->

---

# Multi-Hour GPU Delays Trap Research Agents in Five Minor Reruns Before Testing a New Design

- **Problem:** Why do AI research agents pass complex GPU setup tasks yet stall when inventing a new design?
- **What Changes:** Mini-Frontier-Lab tests agents on `14`-hour `8`-GPU tasks and a `54`-hour, `1.5e21`-op workflow from scratch.
- **Why It Works:** If each test takes `2` hours inside a `14`-hour cap (`7` runs total), spending `5` runs tweaking step sizes leaves only `2` tries for a new idea.
- **Hard Limit:** `feedback_or_delay` — Multi-hour run delays block trial-and-error, forcing agents to diagnose causes from sparse logs.
- **Disproof Test:** Cutting the rerun-to-pivot ratio from `5x` toward `1x` under the same budget still fails to lift structural task scores.
- **Evidence Pin:** `frontier-signal-atlas :: sources/mini-frontier-lab-2612.17333v1.md` · SHA-256 `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — 8-GPU Long-Delay Run Loop → Sparse Log Return → Stalled Setting Reruns vs. Structural Pivot Branch.*

<!-- Speaker Notes: Mini-Frontier-Lab exposes the real wall in autonomous AI research. When each experiment burns hours on eight GPUs, repeating minor tweaks drains the budget before the agent tests a new structural idea. -->

---

# Over 2027–2031, Compact Overtrained Checkers Expand While Uncheckable Workflows Stall

- **Compact Overtrained Checkers:** Smaller `7`-billion-number programs trained on `10,000` words per number replace giant `1`-pass programs for high-volume checking.
- **Stricter Domain Checkers:** Exact pass-fail suites expand from math and code into SQL queries, circuit proofs, and tax rules.
- **Faster Research Feedback:** Automated lab loops add cheap early-stop rules to cut the `5x` rerun-to-pivot trap before multi-hour runs finish.
- **What Stalls:** Open-ended advice, creative strategy, and unverified autonomous discovery (`3.4%` pass@1) stall wherever pass-fail checkers cannot be written.
- **Settling Test:** Track pass rate on hidden, unseen test suites as extra tries grow from `1` to `16`; flat hidden scores prove checker gaming.

<!-- Speaker Notes: Over the next three to five years, test-time compute scales wherever strict checkers exist. Compact overtrained models free up serving budget for extra tries, while domains without exact pass-fail rules stall. -->

---

# Durable Revenue Sits in Domain Test Test setups and Adaptive Try Routers, Not Raw Extra Compute

- **Who Pays:** Software teams automating code merges, chip verification groups, financial compliance teams, and large companies cutting high-cost human review.
- **Plain Unit Economics:** Suppose a `7`-billion-number program costs `$0.001` per try versus `$0.010` for a `70`-billion-number program. Running `8` checked tries costs `$0.008`, beating `1` large pass (`$0.010`) while catching mistakes early.
- **Build vs. Buy:** Base text writers turn into cheap look-alikes rapidly; durable value sits in strict domain test test setups and anti-gaming audit sets.
- **Open vs. Proprietary Lasting Advantages:** Open stored numbers and basic voting scripts spread fast; proprietary lasting advantages hold in private edge-case test suites and verified failure logs.
- **Concrete Product Wedges:** Automated test-suite generators, multi-try routing budgets (stopping early once a try passes), and hidden-test checker auditors.

<!-- Speaker Notes: Buyers do not pay for extra computer time by itself. They pay for fewer shipped bugs per dollar, which makes strict domain test test setups and adaptive try budgets the real commercial wedges. -->

---

# What These Checking Limits Do Not Guarantee — And Why Human Sign-Off Gates Every Claim

- **No Human-Approved Production Claims (`claims_allowed: false`):** All five subtopics stay in draft awaiting human review until human sign-off.
- **No Universal Self-Improvement Guarantee:** Gains shown here break whenever automated checkers lack strict rules or feedback arrives too slowly.
- **No Unverified Benchmark Extrapolations:** All figures stay bound to inspected files in `frontier-landscape.json`.
- **Pinned Anchor Repositories:** `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-large-scale-ai-concepts-research`, and `frontier-signal-atlas`.

<!-- Speaker Notes: We end by marking the boundary clearly. These slides explain the causal limits of test-time compute and self-improvement, while every claim remains gated at claims_allowed: false pending independent human review. Thank you. -->
