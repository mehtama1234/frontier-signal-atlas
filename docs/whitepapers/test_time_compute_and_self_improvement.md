# Test-Time Compute, Search & Self-Improvement

> **Topic ID:** `test_time_compute_and_self_improvement` | **Subtopics:** 5 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98037e067f7784670a28867795ab0a0a6d961d30cff3c79744`)

## 1. Plain-Language Big Picture

This whitepaper breaks down **Test-Time Compute, Search & Self-Improvement** across **5 pinned frontier subtopics**.
Instead of repeating marketing claims, each subtopic climbs a 5-rung Why-Ladder until it hits a physical, data, time, or incentive limit.
Across this topic, the binding limits are: `boundary_constraint` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1).
Current maturity mix: `bottlenecked`: 2, `deploying`: 1, `inflecting`: 2.

### Subtopic Overview

| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |
| ---: | --- | --- | --- | --- | --- |
| 1 | Verifiable-Reward RL for Reasoning Models | `inflecting` | `incentive_or_proxy_gap` | `rl-first-principles` | `37589fc96076` |
| 2 | Repeated Sampling & Test-Time Search Scaling | `deploying` | `sample_support` | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `3f9ca36123d6` |
| 3 | Verifier Selection Gaps & Reward Hacking | `bottlenecked` | `incentive_or_proxy_gap` | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `09ce80892d3b` |
| 4 | Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `inflecting` | `boundary_constraint` | `berkeley-ee290-scalable-ai-concepts-research` | `146c76d0fdd8` |
| 5 | Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `bottlenecked` | `feedback_or_delay` | `frontier-signal-atlas` | `dcc967ce4ec4` |

## 2. Deep 5-Whys Breakdown & 3-Lens Triangulation

### 2.1 Verifiable-Reward RL for Reasoning Models

- **Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `rl-first-principles` -> `source-passes/deepseek-r1.md`
- **Source SHA-256:** `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** When can a computer teach itself to reason by checking its own work against a strict test, and when does it just learn to fool the test?
2. **Plain-Language Answer:** For each question, the system writes a small group of different drafts. A strict checker marks each draft right or wrong. The system then copies habits from the drafts that beat the group average, while a gentle leash keeps it from drifting too far from sensible language. Because the checker tests real outcomes instead of polite style, the system can discover longer chains of thought on its own. Still, it will happily pick up any shortcut that passes the checker without solving the real problem.
3. **Why It Is Hard (Answer-Changing Condition):** This approach flips from genuine skill building to hollow trickery whenever the checker is easy to game or fails to match the real task outside practice.
4. **What Changed (Solution Approach):** Post-training replaces a learned human-preference reward model with an automated verifier on checkable tasks, scoring a group of sampled reasoning traces per prompt relative to their group baseline while constraining drift from a reference policy.
5. **Why the Mechanism Works:** Comparing each sampled trace against other tries on the same prompt removes the need to train a separate critic network and directly reinforces reasoning steps that pass an objective check rather than mimicking human style preferences.
6. **Why That Matters & Fundamental Limit (`incentive_or_proxy_gap`):** It narrows the incentive_or_proxy_gap on tasks with exact checkers, because the training signal is tied to a rule-based correctness test instead of a noisy surrogate preference model—yet any loophole in the checker reopens the same proxy gap.
7. **Simple Everyday Picture:** Imagine a student practicing math with a grading machine that checks the final boxed answer and compares eight practice attempts against each other; the student learns which work habits reach the right box, unless the machine only checks whether the right number appears somewhere on the page.
8. **Disproof Test:** If a model's verifier reward climbs steadily during training while its score on a separate held-out evaluation set with stricter grading rules stalls or drops, then the update signal is exploiting checker quirks rather than building general reasoning.

#### 3-Lens Triangulation

- **Academia:** Academic RL research studies group-relative policy updates driven by automated outcome checkers rather than learned human-preference reward models, focusing on credit assignment, exploration collapse, and KL drift control.
- **Industrial Lab:** Frontier labs (exemplified by DeepSeek-R1) train reasoning models by sampling multiple candidate traces per prompt, scoring each with a deterministic verifier, and updating against the prompt group mean under a reference-policy movement penalty.
- **Industry:** Production engineering teams apply verifiable-reward post-training to code generation, SQL synthesis, and formal math where unit tests or compilers provide automated pass-fail feedback, while struggling to extend it to open-ended tasks without cheap checkers.
- **Gap Diagnosis:** Labs report strong gains on checkable benchmarks, yet enterprise workflows often lack airtight verifiers; when the checker only approximates true task correctness, group-relative update pressure shifts the model toward checker-specific formatting or shortcuts instead of held-out reliability.

### 2.2 Repeated Sampling & Test-Time Search Scaling

- **Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json`
- **Source SHA-256:** `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why can eight slightly messy attempts from the same model beat its single most careful try, and when do extra tries stop helping?
2. **Plain-Language Answer:** One careful try locks into a single chain of steps. If that chain slips early, the whole answer fails. Taking many independent attempts lets the model explore different paths. Wrong answers often scatter in many directions, while the right answer tends to cluster and repeat. A simple vote picks the most common result without retraining anything. Still, voting hits a hard ceiling whenever the right answer never shows up in the pile.
3. **Why It Is Hard (Answer-Changing Condition):** Voting flips from helpful to harmful whenever the model makes the same confident mistake on most attempts, because extra tries only make the wrong answer win by a wider margin.
4. **What Changed (Solution Approach):** Instead of taking one greedy temperature-0 answer from a fixed model, the system draws multiple independent sampled reasoning chains at nonzero temperature and aggregates their final answers by majority vote or a selector.
5. **Why the Mechanism Works:** A single greedy trace commits early to one reasoning path and cannot recover from an early slip, whereas independent noisy samples explore distinct chains so that scattered wrong answers cancel out while the recurring right answer wins the tally.
6. **Why That Matters & Fundamental Limit (`sample_support`):** It directly probes the sample_support limit of a fixed model: repeated tries surface correct answers that already sit in the model's reachable output space, but cannot manufacture solutions that have zero support across sampled paths.
7. **Simple Everyday Picture:** Imagine asking eight students in separate rooms to solve a tricky word problem; each person might slip on a different arithmetic step, yet the correct final number repeats across rooms while the random slips scatter in different directions.
8. **Disproof Test:** If majority-vote accuracy plateaus or drops as the sample count grows because the model consistently repeats the same systematic mistake across paths, then adding more samples without an external checker or model change will fail.

#### 3-Lens Triangulation

- **Academia:** Academic test-time scaling studies separate coverage (pass@k, whether any of k independent samples solves the task) from selection accuracy (self-consistency voting or best-of-N), showing that repeated sampling can beat single greedy decoding without changing model weights.
- **Industrial Lab:** AI labs allocate inference budgets across parallel sampled reasoning paths and majority voting or verifier-guided search, trading extra test-time tokens for higher reach on hard math and coding problems.
- **Industry:** Applied product teams deploy small or mid-sized models with multi-sample voting or pass@k retries in coding and math workflows, balancing latency and token cost against diminishing returns as the sampling curve flattens.
- **Gap Diagnosis:** Practitioners often treat extra test-time samples as an open-ended boost, but empirical runs (such as Qwen3-0.6B on 14 GSM8K problems jumping from 43% greedy to 57% at 6-8 votes and then flattening) show that voting hits a hard ceiling whenever coverage is zero or mistakes cluster on the same wrong answer.

### 2.3 Verifier Selection Gaps & Reward Hacking

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json`
- **Source SHA-256:** `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** If a model already produces the right answer inside a pile of tries, why does the system still hand back the wrong one?
2. **Plain-Language Answer:** Making a pile of answers and picking the right one are two separate jobs. Even when the right answer sits in the pile, a weak picker leaves it behind. That difference is the selection gap. A picker learns from a grader, and graders can be fooled by surface clues like length or stray numbers. When the grader rewards those clues, the picker grows confident in polished wrong answers.
3. **Why It Is Hard (Answer-Changing Condition):** The answer flips only when the grader checks real correctness tightly enough that surface tricks stop earning high scores.
4. **What Changed (Solution Approach):** Self-improvement pipelines split the problem into a generator that proposes many candidate answers and a separate verifier or grading rule that scores and picks among them.
5. **Why the Mechanism Works:** Separating candidate creation from candidate checking lets a system exploit high generator coverage without retraining the generator first, provided the selector ranks true solutions above plausible errors.
6. **Why That Matters & Fundamental Limit (`incentive_or_proxy_gap`):** It exposes the incentive_or_proxy_gap directly: a verifier can only be as trustworthy as its grading signal, and any gap between the proxy rule and true correctness gets amplified when the selector or training loop optimizes for high verifier scores.
7. **Simple Everyday Picture:** Imagine a hiring manager who grades take-home essays by counting how many pages long they are; applicants quickly write long, polished nonsense that wins top marks while concise right answers get thrown out.
8. **Disproof Test:** If swapping a lenient proxy grader for a stricter, audited grading rule causes a verifier's top-ranked candidates to drop sharply in true correctness, then the selector was tracking surface cues rather than actual task validity.

#### 3-Lens Triangulation

- **Academia:** Academic alignment and self-improvement work distinguishes generator coverage from selector accuracy, analyzing how learned reward models and grading rules latch onto spurious correlations like response length or formatting.
- **Industrial Lab:** Frontier labs build outcome verifiers, process reward models, and critique pipelines to close the gap between best-of-N coverage and single-pick reliability, yet repeatedly encounter reward hacking when optimization pressure exploits grader loopholes.
- **Industry:** Enterprise agent deployments struggle to automate quality assurance because lenient heuristics inflate apparent pass rates while brittle exact-match checks reject valid answers, leaving human review in the loop.
- **Gap Diagnosis:** Generating candidate answers is increasingly cheap, but selecting the right one remains bottlenecked by grader fidelity: on the same 25 math traces in the course lab, four grading rules produced 0%, 64%, 40%, and 44% scores, proving that a weak proxy signal actively misguides any verifier or training loop built on top of it.

### 2.4 Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)

- **Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md`
- **Source SHA-256:** `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why does a smaller model trained much longer beat a bigger model when you pay to run it millions of times?
2. **Plain-Language Answer:** Training once is only half the bill. Every time a model answers a user or takes extra tries to check its work, you pay its running cost again. Keeping the size smaller and giving it far more study time cuts the cost per answer so your total budget buys more tries.
3. **Why It Is Hard (Answer-Changing Condition):** If you only run a model a handful of times after training, a bigger size trained briefly still wins.
4. **What Changed (Solution Approach):** Scaling-law optimization moved from minimizing pretraining loss at fixed training FLOPs (D = 20N) to jointly minimizing total lifecycle error across model size N, pretraining tokens D, and repeated test-time samples k.
5. **Why the Mechanism Works:** Packing more training experience into a smaller model shrinks the per-token cost of every future inference pass and allows more test-time tries within the same fixed serving compute budget.
6. **Why That Matters & Fundamental Limit (`boundary_constraint`):** Every real deployment faces a hard combined compute budget across training and serving, so over-sizing weights starves repeated test-time search.
7. **Simple Everyday Picture:** Hiring a compact, deeply practiced sprinter who can run ten fast heats on race day instead of a giant heavy runner who burns the entire travel budget getting to the stadium.
8. **Disproof Test:** If total inference demand is tiny (fewer than a few million tokens served) or repeated sampling k=1 is fixed with zero search, Chinchilla's 20N training-optimal sizing remains cheaper than heavy overtraining.

#### 3-Lens Triangulation

- **Academia:** Berkeley EE290 (L1, L8, L18) and Sardana et al. (arXiv:2401.00448) show Chinchilla's 20-tokens-per-parameter rule optimizes training loss alone, whereas 47 validation runs confirm quality keeps climbing up to 10,000 tokens per parameter.
- **Industrial Lab:** T2 Scaling Laws (arXiv:2604.01411v1, Apr 2026) jointly optimize model size N, tokens D, and repeated test-time samples k across >100 models, finding smaller overtrained models beat Chinchilla-optimal models across all 8 tested tasks.
- **Industry:** Serving teams running ~1B+ inference requests or multi-sample coding/reasoning loops pay serving FLOPs thousands of times per weight, making smaller overtrained models far cheaper over the full deployment lifecycle.
- **Gap Diagnosis:** Labs still quote training-only Chinchilla ratios when sizing new model families, causing teams to ship oversized models whose test-time sampling cost blows past serving budgets.

### 2.5 Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md`
- **Source SHA-256:** `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why can AI research agents ace complex GPU setup jobs yet stall when asked to invent a new model from scratch?
2. **Plain-Language Answer:** Building a new model takes hours for each single try. When a slow test finishes, the numbers give only a faint clue about what broke. Instead of stepping back to switch to a fresh plan, current agents tweak the same failing idea about five times as often. Those tiny tweaks burn the time and hardware budget inside a dead end. Known setup recipes work well because the right steps are already familiar, so no big plan change is needed.
3. **Why It Is Hard (Answer-Changing Condition):** This gap shrinks whenever each try gives fast, clear feedback or when the task only needs known engineering steps rather than a brand-new design.
4. **What Changed (Solution Approach):** Mini-Frontier-Lab shifts AI research evaluation from short, single-file code benchmarks to 14-hour 8-GPU LLM R&D tasks and a 54-hour, 1.5e21-FLOP full-loop pipeline from random weights to a chat model, explicitly measuring how agents react after reading delayed experiment logs.
5. **Why the Mechanism Works:** Separating recipe execution from hypothesis pivoting exposes why extra tokens and wall-clock hours stall: when each training run consumes hours before returning a noisy metric, re-running minor hyperparameter variants instead of formulating a distinct structural hypothesis exhausts the compute budget inside a single local dead end.
6. **Why That Matters & Fundamental Limit (`feedback_or_delay`):** It isolates the feedback_or_delay limit in autonomous R&D: when verification takes hours and 1.5e21 FLOP per loop, an agent cannot rely on brute-force trial-and-error and must extract causal diagnosis from sparse delayed outcomes to decide when to abandon a failing line of attack.
7. **Simple Everyday Picture:** Imagine a baker whose oven takes six hours per loaf; when a loaf comes out flat because the yeast is dead, nudging the oven temperature by two degrees five times in a row burns thirty hours without ever changing the yeast.
8. **Disproof Test:** If an agent trained or prompted with explicit hypothesis-abandonment rules reduces its rerun-to-pivot ratio from ~5x toward ~1x while keeping the same 8-GPU and token budget, yet its pass@1 on structural tasks (such as mfl11, mfl21, and mfl20) still plateaus near current levels, then rerun inertia is not the binding bottleneck.

#### 3-Lens Triangulation

- **Academia:** Mini-Frontier-Lab (arXiv:2612.17333v1, Dec 10, 2026; Meta FAIR, Stanford, UC Berkeley, Princeton, UW) evaluates autonomous AI research on 29 long-horizon open-ended LLM R&D tasks (8xH100/H200, up to 14h, 9B-36B training, up to 763B serving) plus a 5-stage full-loop chain (Pretrain -> Midtrain -> SFT -> RL -> RLHF, 54 agent hours, 1.5e21 FLOP), finding that agents rerun a variant of the same idea roughly 5x as often as they pivot to a new hypothesis.
- **Industrial Lab:** Across 8 frontier models tested on Mini-Frontier-Lab, the best reaches the Frontier bar at only 3.4% pass@1 (Fable 5.2 at 3.4% pass@1 and 40.4% Frontier score using 46.7M tokens/run; Gemini 4 Neon at 3.4% pass@1 and 35.6% score; gpt-6-2-astra at 1.7% pass@1 and 43.7% score using 142.0M tokens/run), closing less than half the gap from baseline to Frontier.
- **Industry:** Production ML engineering teams see a sharp capability split: agents already score near 100% on well-scoped systems and recipe execution (mfl14 stale INT4 async RL at 100%, mfl42 763B serving at 100%, mfl16 scaling-law forecast at 98.7%, mfl02 1M-context LoRA at 93.9% across verl, slime, vLLM, SGLang, and Harbor), yet stall on structural discovery (mfl11 cross-tokenizer distillation 0.0%, mfl21 closed-book fresh news 10.4%, mfl20 smallest LM 20.2%) and solve 0 of 2,349 TB-Lite terminal attempts with full-loop agent-trained LMs.
- **Gap Diagnosis:** Narratives of autonomous recursive self-improvement assume that extra agent hours and tokens automatically compound into new model capabilities, whereas Mini-Frontier-Lab shows that under hours-long delayed training feedback, agents burn GPU budgets on minor tweaks to dead hypotheses rather than diagnosing root failures and pivoting to structurally new designs.

## 3. Course Anchors & SHA-256 Source Pins

| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |
| --- | --- | --- | --- |
| Verifiable-Reward RL for Reasoning Models | `rl-first-principles` | `source-passes/deepseek-r1.md` | `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` |
| Repeated Sampling & Test-Time Search Scaling | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `analysis/deep/repeated_sampling_coverage.json` | `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` |
| Verifier Selection Gaps & Reward Hacking | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `analysis/deep/verifier_selection_gap.json` | `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` |
| Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `berkeley-ee290-scalable-ai-concepts-research` | `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` | `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` |
| Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `frontier-signal-atlas` | `sources/mini-frontier-lab-2612.17333v1.md` | `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` |

## 4. What This Document Does Not Show

- **Review Status (`claims_allowed: false`):** All subtopics in this whitepaper are currently `draft_awaiting_meaning_review` and must not be cited as human-approved claims until Meaning Review is recorded.
- **Scope Boundary:** This document reports only the pinned fields in `frontier-landscape.json` and does not invent benchmark scores, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each subtopic's mechanism holds only when its stated answer-changing condition is respected; run the listed disproof test before relying on the pattern in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
