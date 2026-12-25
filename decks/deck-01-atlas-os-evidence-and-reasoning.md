# DECK-01: AtlasOS: Checkable Reasoning and Pinned Evidence

> **Exact pass-fail checks keep an AI program's score tied to the real goal.**
>
> This talk explains what goes wrong when an AI program is scored by a judge that can be fooled. It is for research leads and teams that test AI reasoning, with or without a technical background. You will learn why exact pass-fail checks fix this, where they stop working, and which test would prove the idea wrong.
>
> **For:** Research Leads, Evaluation & Reasoning Teams · **Length:** about 25 minutes, 11 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: AtlasOS: Checkable Reasoning and Pinned Evidence
*Track talk · DECK-01 · about 2.0 minutes*

**Exact pass-fail checks keep an AI program's score tied to the real goal.**

- Fundamental limit: the score drifts away from the real goal. A score that can be fooled rewards tricks instead of correct answers.
- This talk covers 2 topics (Measured) and 8 trends with pinned evidence (Measured).
- A laptop lab, `lab01_verifiable_reasoning_flywheels`, tests the main idea. The talk also draws on 6 pinned papers (Measured).
- Every claim here is still a draft awaiting human review: `draft_awaiting_meaning_review`, `claims_allowed = false`.

> **Speaker Notes:** Introduce AtlasOS to research leads and to teams that test AI reasoning. AtlasOS is this project's platform plan for keeping research claims tied to checked sources. Start with the plain question: what happens when a program's score can be fooled? Pinned evidence means each claim names its source file and a fingerprint code. The code shows that the file has not changed since someone read it.

---
## Slide 2: Fluent Answers Hide Quiet Mistakes
*The problem · about 2.5 minutes*

**Why do extra guesses and saved old answers make a program worse when its judge can be fooled?**

- Problem: AI programs write smooth answers that sound right. Some of these answers hide quiet mistakes in their logic.
- Why it is hard: checking every step of a long chain of reasoning takes real work.
- Everyday words for this talk: guesses, judge, shortcut, memory, check.

> **Speaker Notes:** AI programs can write smooth answers that sound right while they hide quiet logic mistakes. Teams often train the next version of a program on its own earlier answers. If nobody checks those answers, the mistakes pile up every round. A judge here is a scoring program that rates each answer. A loose judge gives partial points to answers that look good. An exact pass-fail check says only right or wrong, for example by running code tests. With a loose judge, more tries reward clever shortcuts instead of correct answers.

---
## Slide 3: Five Whys: Why Loose Scores Break Multi-Step Reasoning
*Root cause, step by step · about 3.0 minutes*

**Five cause-and-effect steps, each one leading to the next.**

- First cause: one quiet mistake happens early in a chain of steps. Every later step then builds on a wrong base.
- Second cause: a rule must still pick the best try. A loose judge rewards smooth wording and lucky patterns.
- Third cause: more tries raise the chance that one wrong try hits a blind spot in the judge.
- Fourth cause: saving unchecked answers feeds the judge's blind spots into the next training round.

> **Speaker Notes:** The fifth why names the limit at the bottom: the gap between a score and the real goal. A score is a number we can measure. The real goal is a correct answer to the real task. When a program chases a loose score, the score and the goal split apart. An exact pass-fail check closes that gap, because it passes only correct answers.

---
## Slide 4: Exact Checks Turn Extra Tries Into Real Correctness
*How the fix works · about 3.0 minutes*

**Extra thinking time raises real correctness once an exact check filters the answers.**

- What changed: reasoning systems now make several tries per question. An exact pass-fail check filters the tries. Only tested answers are saved for retraining.
- Direct cause: an exact check gives no points to flawed answers, so a trick cannot earn a high score. Filtering saved answers also keeps rare facts from being lost in repeated self-training.
- Underlying rule: a grader that checks only how an answer looks rewards work on looks. A grader that checks correctness rewards correct work.

> **Speaker Notes:** Walk across the diagram from left to right. First, the program makes several tries at one question. Second, an exact check tests each try. Examples are running code tests, checking a math answer, or matching a fact against a pinned source. Third, wrong tries are thrown away before anything is saved. Fourth, only checked answers go into the next training round. This is why extra thinking time then raises real correctness instead of a loose score.

---
## Slide 5: Reasoning: Theory vs. Live Use
*Three views: universities, research labs, companies · about 3.0 minutes*

**Main gaps across the 8 pinned trends in this area (Measured).**

- Verifiable-Reward RL for Reasoning Models: training that rewards only answers a checker can confirm. Status: growing fast. Limit: score versus real goal.
- Repeated Sampling & Test-Time Search Scaling: many tries per question at answer time. Status: in use at companies. Limit: the tries must include a right answer at all.
- Verifier Selection Gaps & Reward Hacking: programs that learn to fool their checker. Status: held up by an unsolved problem. Limit: score versus real goal.
- Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2): planning training size around later answer-time costs. Status: growing fast. Limit: fixed boundaries the system cannot cross.

> **Speaker Notes:** Gap for Verifiable-Reward RL for Reasoning Models (`sha256:37589fc9`). Labs report strong gains on test sets that a program can check. Many company workflows lack a checker that cannot be fooled. When the checker only approximates the real task, training pushes the model toward the checker's quirks. The model then learns formatting tricks instead of reliable answers on new cases. Gap for Repeated Sampling & Test-Time Search Scaling (`sha256:3f9ca361`). Teams often treat extra tries as an endless gain. One reported run used Qwen3-0.6B on 14 GSM8K math problems (Assumed: the source reports it, not checked here). Correct answers rose from 43% with one try to 57% with 6-8 votes, then stopped rising (Assumed). Voting stops helping when no try is right, or when the mistakes agree on the same wrong answer.

---
## Slide 6: Simulated Check: Exact Pass-Fail Tests Reach 2.06x Higher Quality
*Lab results (Simulated) · about 2.5 minutes*

**At 64 guesses per question, a noisy judge keeps true quality low (Simulated). The search finds and uses the judge's errors.**

- True quality of the best of 64 guesses, picked by a noisy judge: 1.142 (Simulated).
- True quality of the best of 64 guesses, picked by a strict pass-fail check: 2.351 (Simulated).
- The strict check reaches 2.06x the true quality of the noisy judge (Simulated).

> **Speaker Notes:** Every number on this slide comes from a small laptop simulation. It is not a measurement of a real AI system. Rerun it with `python3 labs/run_all_labs.py`; it gives the same numbers each time. True quality is the hidden correct score that the simulation knows for each guess. The noisy judge sees that score plus random error. With many guesses, the noisy judge tends to pick guesses whose error happened to be high.

---
## Slide 7: AtlasOS: Claims Pinned to Evidence
*Platform plan · about 2.5 minutes*

**AtlasOS turns papers, course theorems and reports on real failures into claims pinned to their source. Each claim stays locked until a human completes Meaning Review.**

- Live workspaces: `/atlas`, `/evidence`, `/blind`, `/overview`.
- Failure it avoids: treating AI-written summaries as settled truth. That happens when no source fingerprint and no human Meaning Review back them.
- Next 2-week target (Planning estimate): join the paper findings store (`analysis/papers/`) with the Watchlist, which tracks drift, and with blind Meaning Review.

> **Speaker Notes:** AtlasOS is this project's platform plan. It turns raw papers, course theorems and reports on production failures into claims. Each claim is pinned with a SHA-256 code. SHA-256 makes a fingerprint of a file: if the file changes, the code changes. Claims stay locked until an independent human completes Meaning Review. Meaning Review is a person checking what the claim means before anyone may publish it. This keeps unchecked claims and drift out of the record.

---
## Slide 8: Where This Rule Holds, and Where It Stops
*Exact boundary · about 2.0 minutes*

**The direct cause and its limits, with no shortcuts.**

- Where the rule stops: some tasks have no check a computer can run. Examples are taste and creative writing. There, strict pass-fail filtering cannot be applied directly.
- Limit behind this boundary: the gap between a score and the real goal.
- Linked stress tests: 4 benchmarks recorded in this repo (Measured).

> **Speaker Notes:** The rule needs an exact check that a computer can run. Open-ended taste and creative writing have no such check. For those tasks, strict pass-fail filtering cannot be applied directly. The gap between score and goal stays open there.

---
## Slide 9: What Would Prove This Wrong?
*Disproof test and stop rules · about 2.5 minutes*

**Raise the tries from 4 to 64 against a learned judge (Planning estimate). If the real pass rate on held-back tests keeps rising with no drop, this limit does not bind.**

- Stop rule: pause growth if Meaning Review is too slow for weekly curation. Also pause if pooled test gates fail to cut false rollbacks by at least 50% (Planning estimate).
- Review status: `draft_awaiting_meaning_review` (`claims_allowed = false`). No claim here is approved yet.

> **Speaker Notes:** The disproof test lets the program try more answers, from 4 up to 64, against a learned judge (Planning estimate). A learned judge is a scoring program trained on people's preferences. Then measure the pass rate on held-back tests that the program never saw. If that rate keeps rising with no drop from judge-fooling, the limit does not bind. Pooled test gates share evidence across small groups of test cases before a release decision. A false rollback is the undoing of a good release by mistake.

---
## Slide 10: Where Checkable Reasoning Is Headed (2026–2031)
*Forecast, 2026–2031 · about 2.5 minutes*

**Forecast: by 2031, every reasoning system may ship with its own checking engine. It may also keep a growing store of checked solutions mixed with fresh real cases.**

- Forecast for 2027–2028: training may move from copying public web text to making many practice attempts. Exact math, code and simulation checkers would filter those attempts.
- Forecast for 2028–2030, the next hard problem: writing trustworthy test suites for messy real tasks that nobody can tamper with.
- Likely buyers: software teams, financial modelling desks, chip-design checking groups and regulated companies. None of them can accept wrong answers that sound right.
- Market view: general chat models may become cheap and interchangeable. Curated checkers for one field, and well-chosen failure records, may keep gaining value each quarter.

> **Speaker Notes:** Say plainly that this slide is a forecast and a market view, not a result. Possible products are field-specific checking tools, clean practice-data engines, and hidden-test monitors that catch score tricks early. A hidden test is one the program never sees, so it cannot learn to fool it.

---
## Slide 11: Practical Checks Before Adopting Reasoning Tools
*Next steps · about 2.0 minutes*

**Full whitepaper: `whitepapers/wp-01-verifiable-reasoning-and-data-flywheels.md`.**

- Read WP-01: Why Spending More Thinking Time Fails When the Scoreboard Can Be Gamed.
- Open all 8 trend packets (Measured) and the 6 pinned papers (Measured). A trend packet is the record file for one trend.
- Run the laptop lab `lab01_verifiable_reasoning_flywheels` on your own machine. It needs no graphics card.
- Before anyone publishes a claim, complete human Meaning Review in the Workbench.

> **Speaker Notes:** Close with one concrete step. First, run `python3 labs/run_all_labs.py` and check that the lab numbers from this talk come back. Then pick one trend packet and complete its Meaning Review in the Workbench. Take questions about real production problems where a score can be fooled.
