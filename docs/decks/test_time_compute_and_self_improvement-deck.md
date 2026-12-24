---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Test-Time Compute, Search & Self-Improvement
## A plain-words slide deck on one frontier topic (`test_time_compute_and_self_improvement`)

This deck explains what happens when an AI program spends extra computing time to try, check and improve its answers. It is for anyone who decides whether to trust such a system, with or without a technical background. Across 5 subtopics (Measured), you will learn how each method works, where checking breaks, and which test would show that it fails.

- **Subtopics in this deck:** 5 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Boundary Constraint (`boundary_constraint`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 2
  - Sample Support Limit (`sample_support`): 1
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 2
  - `deploying`, in use in real company systems: 1
  - `inflecting`, moving from lab tests into early real use: 2
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Test-Time Compute, Search & Self-Improvement. It holds 5 subtopics (Measured). They draw on 4 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Test-Time Compute, Search & Self-Improvement

### Plain-English Topic Primer (Zero Background Needed)

Normally, an AI program reads a question and writes an answer in one fast pass. This topic studies what happens when the program spends extra computing time. It tries several step-by-step answers and tests them with pass-fail checks. It then updates its learned numbers from the answers that passed. Extra thinking time helps only when a strict check separates right answers from plausible guesses. If the check has loopholes, the program learns shortcuts. These shortcuts pass the check without solving the real task.

**The most common limit here is the Boundary Constraint.** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Verifiable-Reward RL for Reasoning Models | `inflecting` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 2 | Repeated Sampling & Test-Time Search Scaling | `deploying` | Sample Support Limit (`sample_support`) |
| 3 | Verifier Selection Gaps & Reward Hacking | `bottlenecked` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 4 | Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `inflecting` | Boundary Constraint (`boundary_constraint`) |
| 5 | Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `bottlenecked` | Feedback or Delay Limit (`feedback_or_delay`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, `frontier-signal-atlas`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 5 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (1 terms)

| Word or term | What it means |
| --- | --- |
| `pass@k` | The probability that an agent succeeds on at least one run across k repeated trials of the same task. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 5: Verifiable-Reward RL for Reasoning Models
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `rl-first-principles` | `claims_allowed: false`

- **What this is:** Reinforcement learning is training by trial and reward: the model tries, gets a score, and repeats what scored well. In verifiable-reward training, the score comes from a strict automatic checker. This subtopic covers using it to teach models step-by-step reasoning.
- **Why It Is a Problem:** Can a program learn to reason by checking its work against a strict test? Or does it learn to fool the test? The question is when each one happens.
- **When This Answer Flips:** The method turns from building real skill into learning tricks when the checker is easy to fool. The same happens when the checker does not match the real task outside practice.
- **What teams change:** After first training, teams used to score answers with a reward model learned from human preferences. On tasks that can be checked, they now use an automatic checker instead. For each prompt, the model writes a group of reasoning attempts. Each attempt is scored against the group's average. A penalty stops the model drifting far from a reference copy of itself.
- **Why the Mechanism Works:** Each attempt is compared with the other attempts on the same prompt. A critic network is a second model that predicts how good an attempt will be. The group comparison removes the need for one. The update directly reinforces reasoning steps that pass an objective check. It does not reward copying the style humans prefer.
- **The limit underneath (Incentive or Proxy Gap):** On tasks with exact checkers, this narrows the gap between the score and the real goal. The training signal comes from a rule-based correctness test, not a noisy learned preference score. But any loophole in the checker reopens that same gap.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University research studies updates that compare attempts within a group, scored by automatic outcome checkers. Three issues get attention. One is credit assignment: which step earned the reward. Another is exploration collapse, when the model stops trying varied answers. The third is controlling drift away from the reference model.
  - *Research labs:* Frontier labs, for example with DeepSeek-R1, train reasoning models this way. They sample several candidate reasoning traces per prompt. A fixed rule-based checker scores each trace. The update compares each score with the group mean, with a penalty for moving far from the reference model.
  - *Companies:* Engineering teams use this training for code writing, SQL queries and formal math. A unit test is a small program that checks one piece of code. There, unit tests or compilers give automatic pass-fail feedback. Teams struggle to extend the method to open-ended tasks with no cheap checker.
  - *The gap between them:* Labs report strong gains on tasks that can be checked. Many company workflows lack a checker that cannot be fooled. When the checker only approximates real correctness, the group update pushes the model toward the checker's quirks. It learns checker-specific formatting or shortcuts, not reliability on new tasks.
- **Disproof Test:** how to prove it wrong. Held-out means the model never trained on it. Track the checker's reward during training. Also track the score on a separate held-out test set with stricter grading rules. If the reward climbs while the held-out score stalls or drops, the model is exploiting checker quirks. It is not building general reasoning.
- **Source file and its SHA-256 fingerprint:** `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` (`rl-first-principles` -> `source-passes/deepseek-r1.md`)

<!-- Speaker Notes: Verifiable-Reward RL for Reasoning Models. For each question, the system writes a small group of different drafts. A strict checker marks each draft right or wrong. The system copies habits from drafts that beat the group average. A penalty keeps it from drifting far from sensible language. The checker tests real outcomes, not polite style, so the system can find longer chains of reasoning on its own. It will still pick up any shortcut that passes the checker without solving the real problem. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 37589fc96076ba47 (claims_allowed: false). -->

---

# Subtopic 2 of 5: Repeated Sampling & Test-Time Search Scaling
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `stanford-cs329a-self-improving-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** Test-time search means spending extra computing time when a question arrives, not during training. Here the model makes many independent attempts at the same question. A vote or a selector then picks the final answer.
- **Why It Is a Problem:** Several slightly messy attempts from the same model can beat its single most careful attempt. The question is why, and when extra attempts stop helping.
- **When This Answer Flips:** Voting turns harmful when the model makes the same confident mistake on most attempts. Then extra attempts only make the wrong answer win by a wider margin.
- **What teams change:** Greedy means always picking the single most likely next word. Temperature is a setting for how much randomness the model uses. The old way takes one greedy answer at temperature-0. The new way draws several independent reasoning chains with some randomness. It then combines their final answers by majority vote or with a selector.
- **Why the Mechanism Works:** A single greedy chain commits early to one path. It cannot recover from an early slip. Independent random attempts explore different chains. Wrong answers tend to scatter across many values, so they split the vote. The right answer tends to recur, so it wins the count.
- **The limit underneath (Sample Support Limit):** Sample support means the set of answers the model can actually produce. Repeated attempts bring out correct answers the model can already reach. They cannot create a solution the model never produces on any path.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University studies of answer-time scaling separate two things. Coverage asks whether any of k attempts solves the task, written pass@k. Selection asks whether voting or best-of-N picks that right answer. Weights are the numbers the model learned in training. These studies show repeated sampling can beat a single greedy answer without changing the weights.
  - *Research labs:* AI labs split their answer-time budget across parallel reasoning paths. They combine the paths by majority vote or by search guided by a checker. A token is a word or a piece of a word. Labs trade extra tokens at answer time for more solved hard math and coding problems.
  - *Companies:* Product teams run small or mid-sized models with multi-sample voting or pass@k retries in coding and math tools. They weigh waiting time and token cost against shrinking gains. The gains shrink as the curve of accuracy against attempts flattens.
  - *The gap between them:* Teams often treat extra attempts as an open-ended boost. GSM8K is a set of school math word problems. One reported run used Qwen3-0.6B on 14 GSM8K problems (Assumed: the source reports it, not checked here). It rose from 43% with one greedy answer to 57% with 6-8 votes, then flattened (Assumed). Voting stops at a hard ceiling when no attempt is right, or when mistakes cluster on one wrong answer.
- **Disproof Test:** how to prove it wrong. Raise the number of attempts step by step. Suppose majority-vote accuracy flattens or drops, because the model repeats the same systematic mistake across paths. Then adding attempts will fail without an outside checker or a change to the model.
- **Source file and its SHA-256 fingerprint:** `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` (`stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json`)

<!-- Speaker Notes: Repeated Sampling & Test-Time Search Scaling. One careful attempt locks into a single chain of steps. If that chain slips early, the whole answer fails. Many independent attempts explore different paths. Wrong answers often scatter, while the right answer tends to repeat. A simple vote picks the most common result without retraining. But voting hits a hard ceiling when the right answer never appears among the attempts. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 3f9ca36123d64c86 (claims_allowed: false). -->

---

# Subtopic 3 of 5: Verifier Selection Gaps & Reward Hacking
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `stanford-cs329a-self-improving-ai-agents-concepts-research` | `claims_allowed: false`

- **What this is:** A verifier is a program or rule that scores candidate answers and picks one. Reward hacking is when a system learns to score well on the verifier without being right. This subtopic covers the gap between making a right answer and picking it.
- **Why It Is a Problem:** A model often produces the right answer somewhere among many attempts. Yet the system still hands back a wrong one. The question is why.
- **When This Answer Flips:** The answer changes only when the grader checks real correctness tightly enough. Then surface tricks stop earning high scores.
- **What teams change:** Self-improvement pipelines split the work in two. A generator proposes many candidate answers. A separate verifier or grading rule scores them and picks one.
- **Why the Mechanism Works:** Coverage means how often the right answer appears among the candidates. Keeping creation apart from checking lets the system use the generator's wide coverage without retraining it first. This works only if the selector ranks true solutions above believable errors.
- **The limit underneath (Incentive or Proxy Gap):** A verifier is only as trustworthy as its grading signal. Any gap between the grading rule and real correctness grows when the selector or the training loop chases high verifier scores.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Alignment means making AI systems pursue the goals people intend. University research on alignment and self-improvement separates generator coverage from selector accuracy. It shows how learned reward models and grading rules lock onto false clues. Examples are answer length and formatting.
  - *Research labs:* Frontier labs build outcome verifiers, process reward models and critique pipelines. An outcome verifier checks the final answer. A process reward model scores each reasoning step. These aim to close the gap between best-of-N coverage and single-pick reliability. Labs keep meeting reward hacking when training pressure exploits loopholes in the grader.
  - *Companies:* An agent is a program that takes actions on its own to finish a task. Companies deploying agents struggle to automate quality checks. Lenient rules of thumb inflate apparent pass rates. Brittle exact-match checks reject valid answers. So human review stays in the loop.
  - *The gap between them:* Making candidate answers keeps getting cheaper. Picking the right one is held back by how faithful the grader is. In the course lab, four grading rules scored the same 25 math traces (Assumed: the source reports it, not checked here). They gave 0%, 64%, 40% and 44% (Assumed). The source concludes that a weak grading signal misleads any verifier or training loop built on it.
- **Disproof Test:** how to prove it wrong. Swap a lenient grader for a stricter, audited grading rule. Then check the real correctness of the verifier's top-ranked answers. If it drops sharply, the selector was tracking surface clues, not real task correctness.
- **Source file and its SHA-256 fingerprint:** `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` (`stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json`)

<!-- Speaker Notes: Verifier Selection Gaps & Reward Hacking. Making many answers and picking the right one are two separate jobs. Even when the right answer is among them, a weak picker can miss it. That difference is the selection gap. A picker learns from a grader, and surface clues such as length or stray numbers can fool graders. When the grader rewards those clues, the picker grows confident in polished wrong answers. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 09ce80892d3b1cdd (claims_allowed: false). -->

---

# Subtopic 4 of 5: Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `berkeley-ee290-scalable-ai-concepts-research` | `claims_allowed: false`

- **What this is:** A scaling law is a formula that predicts a model's quality from its size, its training data and its compute. Inference means running a trained model to answer a question. This subtopic covers laws that count the cost of running the model, not only of training it.
- **Why It Is a Problem:** A smaller model trained much longer can beat a bigger one when you run it millions of times. The question is why.
- **When This Answer Flips:** If you run a model only a handful of times after training, a bigger model trained briefly still wins.
- **What teams change:** Weights are the numbers a model learns, and N counts them. A token is a word or a piece of a word. The old rule chose model size to minimise training error at a fixed training budget. That rule is D = 20N, meaning 20 training tokens per weight (Assumed: the source reports it, not checked here). The new rule minimises total error across the model's whole life. It tunes model size N, training tokens D and repeated answer-time attempts k together.
- **Why the Mechanism Works:** Pack more training into a smaller model. Each future answer then costs less per token. So the same fixed serving budget pays for more attempts at answer time.
- **The limit underneath (Boundary Constraint):** Every real deployment has one hard compute budget shared by training and serving. A model with too many weights leaves too little budget for repeated attempts at answer time.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Berkeley EE290 (L1, L8, L18) and Sardana et al. make the case. The Chinchilla rule of 20 tokens per weight tunes training error alone (Assumed: the source reports it, not checked here). In 47 validation runs, quality kept rising up to 10,000 tokens per weight (Assumed).
  - *Research labs:* The T2 Scaling Laws paper (April 2026) tunes size N, tokens D and attempts k together. It covers more than 100 models (Assumed: the source reports it, not checked here). Overtrained means trained on far more tokens than the Chinchilla rule says. It finds smaller overtrained models beat Chinchilla-sized models on all 8 tested tasks (Assumed).
  - *Companies:* Some serving teams handle about 1B+ answer requests (Assumed: the source reports it, not checked here). Others run loops that sample many attempts for coding and reasoning. They pay the serving math thousands of times per weight. Over the full deployment, smaller overtrained models cost far less.
  - *The gap between them:* Labs still quote training-only Chinchilla ratios when sizing new model families. So teams ship models that are too large. Their cost of sampling at answer time then runs past serving budgets.
- **Disproof Test:** how to prove it wrong. Suppose total use is tiny, under a few million tokens served. Or suppose attempts are fixed at k=1, with no search (Assumed: the source reports it, not checked here). Then Chinchilla's 20N sizing stays cheaper than heavy overtraining (Assumed).
- **Source file and its SHA-256 fingerprint:** `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` (`berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md`)

<!-- Speaker Notes: Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2). Training once is only half the bill. Every time a model answers a user or takes extra attempts to check its work, you pay its running cost again. A smaller model given far more training costs less per answer. So the same total budget buys more attempts. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 146c76d0fdd8d5ba (claims_allowed: false). -->

---

# Subtopic 5 of 5: Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** Recursive self-improvement is the idea that AI agents could do AI research and build better AI. An AI agent is a program that takes many actions on its own to finish a task. Mini-Frontier-Lab is a test suite that measures how well agents do real model-building research.
- **Why It Is a Problem:** AI research agents can do hard GPU setup jobs well. A GPU is a chip built for many multiplications at once. Yet the agents stall when asked to invent a new model design. The question is why.
- **When This Answer Flips:** The gap shrinks when each attempt gives fast, clear feedback. It also shrinks when the task needs only known engineering steps, not a new design.
- **What teams change:** Older tests of AI research used short coding tasks in a single file. Mini-Frontier-Lab uses model-building tasks of up to 14 hours on 8 GPUs (Assumed: the source reports it, not checked here). It adds a 54-hour full pipeline from random weights to a chat model (Assumed). That pipeline uses 1.5e21 math operations (Assumed). The suite measures how agents react after reading slow experiment logs.
- **Why the Mechanism Works:** The suite separates two skills: following a known recipe, and switching to a new hypothesis. Each training run takes hours before it returns a noisy score. Agents tend to rerun small variants of their settings instead of forming a new structural idea. That spends the compute budget inside one failing idea.
- **The limit underneath (Feedback or Delay Limit):** Checking one idea takes hours and 1.5e21 math operations per loop (Assumed: the source reports it, not checked here). So an agent cannot rely on brute-force trial and error. It must work out causes from few, late results. It must also decide when to drop a failing idea.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Mini-Frontier-Lab comes from Meta FAIR, Stanford, UC Berkeley, Princeton and UW (December 2026). It tests agents on 29 long, open-ended model-building tasks (Assumed: the source reports it, not checked here). Tasks run on 8xH100/H200 for up to 14h (Assumed). They train models of 9B-36B weights and serve models up to 763B (Assumed). A 5-stage chain goes from random weights to a chat model over 54 agent hours (Assumed). Agents rerun a variant of the same idea about 5x as often as they switch to a new one (Assumed).
  - *Research labs:* Of 8 frontier models tested, the best reached the Frontier bar on only 3.4% of first attempts (Assumed: the source reports it, not checked here). That first-attempt rate is called `pass@1`. Fable 5.2 scored 3.4% and a 40.4% Frontier score, using 46.7M tokens per run (Assumed). Gemini 4 Neon scored 3.4% and a 35.6% score (Assumed). gpt-6-2-astra scored 1.7% and a 43.7% score, using 142.0M tokens per run (Assumed). None closes even half the gap from the starting point to the Frontier bar.
  - *Companies:* Engineering teams see a sharp split in skill. Agents score near 100% on well-defined systems work and known recipes (Assumed: the source reports it, not checked here). Each mfl code names one task in the suite. Serving a 763B model (mfl42) scored 100%, and a scaling-law forecast (mfl16) scored 98.7% (Assumed). Agents stall on tasks that need a new design. Teaching one model from another that splits text differently (mfl11) scored 0.0% (Assumed). Building the smallest language model (mfl20) scored 20.2% (Assumed). Models trained end to end by agents solved 0 of 2,349 TB-Lite terminal attempts (Assumed).
  - *The gap between them:* Stories of recursive self-improvement assume that extra agent hours and tokens add up to new model abilities. Mini-Frontier-Lab shows a different picture when training feedback arrives hours late. Agents spend GPU budgets on small tweaks to failing ideas. They do not find root causes and switch to new designs.
- **Disproof Test:** how to prove it wrong. Give an agent explicit rules for when to drop a hypothesis. Keep the same 8-GPU and token budget (Assumed: the source reports it, not checked here). Suppose its ratio of reruns to switches falls from about 5x toward 1x (Assumed). If its `pass@1` on structural tasks (mfl11, mfl21, mfl20) still stays near current levels, rerun habits are not the binding limit.
- **Source file and its SHA-256 fingerprint:** `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` (`frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md`)

<!-- Speaker Notes: Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab). Building a new model takes hours for each attempt. When a slow test finishes, the numbers give only a faint clue about what broke. Current agents tweak the same failing idea about five times as often as they switch to a fresh plan. Those small tweaks use up the time and hardware budget on a failing idea. Known setup recipes go well because the right steps are already familiar. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: dcc967ce4ec4a97a (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 5 subtopics in `test_time_compute_and_self_improvement` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `rl-first-principles` -> `source-passes/deepseek-r1.md` (fingerprint starts `37589fc96076ba47`)
  - `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json` (fingerprint starts `3f9ca36123d64c86`)
  - `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json` (fingerprint starts `09ce80892d3b1cdd`)
  - `berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` (fingerprint starts `146c76d0fdd8d5ba`)
  - `frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md` (fingerprint starts `dcc967ce4ec4a97a`)
- **The longer write-up of this topic:** `docs/whitepapers/test_time_compute_and_self_improvement.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
