# Test-Time Compute, Search & Self-Improvement

> **Topic ID:** `test_time_compute_and_self_improvement` | **Subtopics:** 5 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`)

## 1. Every Production AI Failure Hits One of Six Real Limits

### What You Need to Know First

Normally, an AI program reads a question and writes an answer in one fast pass. This topic studies what happens when the program spends extra computer time to try several step-by-step answers, test them with pass-fail checks. Also, update its numbers from what passed. Extra thinking time helps only when a strict check separates right answers from plausible-sounding guesses. If the check has loopholes, the program learns shortcuts that pass the check without solving the real task.

This whitepaper explains **Test-Time Compute, Search & Self-Improvement** across **5 pinned frontier subtopics** in direct everyday language.
Each subtopic names the real problem, why simple fixes fail, what changes, which hard limit binds, and the disproof test.
Across this topic, the binding limits are: `boundary_constraint` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1).
Current maturity mix: `bottlenecked`: 2, `deploying`: 1, `inflecting`: 2.

### Key Terms Used in This Guide

| Word or Term | Plain-English Meaning |
| --- | --- |
| `lora` | Low-Rank Adaptation, freezing a large model's stored numbers and training only tiny add-on number tables to teach a new task cheaply. |
| `int4` | A 4-bit whole-number storage format that packs eight stored model numbers into a single 32-bit memory slot. |
| `pass@k` | The probability that an agent succeeds on at least one run across k repeated trials of the same task. |

### Core Problems and Solutions in This Area

| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |
| ---: | --- | --- | --- | --- | --- |
| 1 | Verifiable-Reward RL for Reasoning Models | `inflecting` | `incentive_or_proxy_gap` | `rl-first-principles` | `37589fc96076` |
| 2 | Repeated Sampling & Test-Time Search Scaling | `deploying` | `sample_support` | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `3f9ca36123d6` |
| 3 | Verifier Selection Gaps & Reward Hacking | `bottlenecked` | `incentive_or_proxy_gap` | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `09ce80892d3b` |
| 4 | Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `inflecting` | `boundary_constraint` | `berkeley-ee290-scalable-ai-concepts-research` | `146c76d0fdd8` |
| 5 | Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `bottlenecked` | `feedback_or_delay` | `frontier-signal-atlas` | `dcc967ce4ec4` |

## 2. Root Causes and Research-to-Production Reality

### 2.1 Verifiable-Reward RL for Reasoning Models

- **Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `rl-first-principles` -> `source-passes/deepseek-r1.md`
- **Source SHA-256:** `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** When can a computer teach itself to reason by checking its own work against a strict test. Also, when does it just learn to fool the test? For each question, the system writes a small group of different drafts. A strict checker marks each draft right or wrong. The system then copies habits from the drafts that beat the group average. Meanwhile, a gentle leash keeps it from drifting too far from sensible language. Because the checker tests real outcomes instead of polite style, the system can discover longer chains of thought on its own. Still, it will happily pick up any shortcut that passes the checker without solving the real problem.
2. **When This Answer Flips:** This approach flips from genuine skill building to hollow trickery whenever the checker is easy to game or fails to match the real task outside practice.
3. **What Actually Changes & Step-by-Step Mechanism:** Post-training replaces a learned human-preference reward model with an automated verifier on checkable tasks. Scoring a group of sampled reasoning traces per prompt relative to their group baseline. At the same time, constraining drift from a reference policy. Comparing each sampled trace against other tries on the same prompt removes the need to train a separate critic network and directly reinforces reasoning steps that pass an objective check. It avoids mimicking human style preferences.
4. **The Hard Limit It Hits (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** When a cheap score only approximates the real goal, chasing the score creates shortcuts that fail in real use. It narrows the incentive_or_proxy_gap on tasks with exact checkers, because the training signal is tied to a rule-based correctness test instead of a noisy surrogate preference model. Yet any loophole in the checker reopens the same proxy gap.
5. **What Test Proves It Wrong (Disproof Test):** If a model's verifier reward climbs steadily during training. At the same time, its score on a separate held-out evaluation set with stricter grading rules stalls or drops. Then the update signal is exploiting checker quirks rather than building general reasoning.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Academic RL research studies group-relative policy updates driven by automated outcome checkers rather than learned human-preference reward models, focusing on credit assignment, exploration collapse, and KL drift control.
- **Industrial Lab:** Frontier labs (exemplified by DeepSeek-R1) train reasoning models by sampling multiple candidate traces per prompt, scoring each with a deterministic verifier. In addition, updating against the prompt group mean under a reference-policy movement penalty.
- **Industry:** Production engineering teams apply verifiable-reward post-training to code generation, SQL synthesis. Also, formal math where unit tests or compilers provide automated pass-fail feedback. At the same time, struggling to extend it to open-ended tasks without cheap checkers.
- **Gap Diagnosis:** Labs report strong gains on checkable benchmarks, yet enterprise workflows often lack airtight verifiers. When the checker only approximates true task correctness, group-relative update pressure shifts the model toward checker-specific formatting or shortcuts instead of held-out reliability.

### 2.2 Repeated Sampling & Test-Time Search Scaling

- **Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json`
- **Source SHA-256:** `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why can eight slightly messy attempts from the same model beat its single most careful try. Also, when do extra tries stop helping? One careful try locks into a single chain of steps. If that chain slips early, the whole answer fails. Taking many independent attempts lets the model explore different paths. Wrong answers often scatter in many directions. Meanwhile, the right answer tends to cluster and repeat. A simple vote picks the most common result without retraining anything. Still, voting hits a hard ceiling whenever the right answer never shows up in the pile.
2. **When This Answer Flips:** Voting flips from helpful to harmful whenever the model makes the same confident mistake on most attempts. This happens because extra tries only make the wrong answer win by a wider margin.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of taking one greedy temperature-0 answer from a fixed model. The system draws multiple independent sampled reasoning chains at nonzero temperature and aggregates their final answers by majority vote or a selector. A single greedy trace commits early to one reasoning path and cannot recover from an early slip. In contrast, independent noisy samples explore distinct chains so that scattered wrong answers cancel out while the recurring right answer wins the tally.
4. **The Hard Limit It Hits (`sample_support` — Sample Support Limit):** Too few real examples exist in rare or shifted cases to trust a statistical guess. It directly probes the sample_support limit of a fixed model. Repeated tries surface correct answers that already sit in the model's reachable output space, but cannot manufacture solutions that have zero support across sampled paths.
5. **What Test Proves It Wrong (Disproof Test):** If majority-vote accuracy plateaus or drops as the sample count grows. This happens because the model consistently repeats the same systematic mistake across paths. Then adding more samples without an external checker or model change will fail.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Academic test-time scaling studies separate coverage (pass@k, whether any of k independent samples solves the task) from selection accuracy (self-consistency voting or best-of-N). This shows that repeated sampling can beat single greedy decoding without changing model weights.
- **Industrial Lab:** AI labs allocate inference budgets across parallel sampled reasoning paths and majority voting or verifier-guided search. Trading extra test-time tokens for higher reach on hard math and coding problems.
- **Industry:** Applied product teams deploy small or mid-sized models with multi-sample voting or pass@k retries in coding and math workflows. Balancing latency and token cost against diminishing returns as the sampling curve flattens.
- **Gap Diagnosis:** Practitioners often treat extra test-time samples as an open-ended boost. However, empirical runs show that voting hits a hard ceiling whenever coverage is zero or mistakes cluster on the same wrong answer. Details: such as Qwen3-0.6B on 14 GSM8K problems jumping from 43% greedy to 57% at 6-8 votes and then flattening.

### 2.3 Verifier Selection Gaps & Reward Hacking

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json`
- **Source SHA-256:** `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** If a model already produces the right answer inside a pile of tries, why does the system still hand back the wrong one? Making a pile of answers and picking the right one are two separate jobs. Even when the right answer sits in the pile, a weak picker leaves it behind. That difference is the selection gap. A picker learns from a grader, and graders can be fooled by surface clues like length or stray numbers. When the grader rewards those clues, the picker grows confident in polished wrong answers.
2. **When This Answer Flips:** The answer flips only when the grader checks real correctness tightly enough that surface tricks stop earning high scores.
3. **What Actually Changes & Step-by-Step Mechanism:** Self-improvement pipelines split the problem into a generator that proposes many candidate answers. It also a separate verifier or grading rule that scores and picks among them. Separating candidate creation from candidate checking lets a system exploit high generator coverage without retraining the generator first, provided the selector ranks true solutions above plausible errors.
4. **The Hard Limit It Hits (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** When a cheap score only approximates the real goal, chasing the score creates shortcuts that fail in real use. It exposes the incentive_or_proxy_gap directly. A verifier can only be as trustworthy as its grading signal. In addition, any gap between the proxy rule and true correctness gets amplified when the selector or training loop tunes for high verifier scores.
5. **What Test Proves It Wrong (Disproof Test):** If swapping a lenient proxy grader for a stricter. Audited grading rule causes a verifier's top-ranked candidates to drop sharply in true correctness. Then the selector was tracking surface cues rather than actual task validity.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Academic alignment and self-improvement work distinguishes generator coverage from selector accuracy, analyzing how learned reward models and grading rules latch onto spurious correlations like response length or formatting.
- **Industrial Lab:** Frontier labs build outcome verifiers, process reward models. Also, critique pipelines to close the gap between best-of-N coverage and single-pick reliability. Yet repeatedly encounter reward hacking when optimization pressure exploits grader loopholes.
- **Industry:** Enterprise agent deployments struggle to automate quality assurance because lenient heuristics inflate apparent pass rates while brittle exact-match checks reject valid answers, leaving human review in the loop.
- **Gap Diagnosis:** Generating candidate answers is increasingly cheap, but selecting the right one remains bottlenecked by grader fidelity. On the same 25 math traces in the course lab, four grading rules produced 0%, 64%, 40%. Also, 44% scores. This proves that a weak proxy signal actively misguides any verifier or training loop built on top of it.

### 2.4 Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)

- **Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md`
- **Source SHA-256:** `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why does a smaller model trained much longer beat a bigger model when you pay to run it millions of times? Training once is only half the bill. Every time a model answers a user or takes extra tries to check its work, you pay its running cost again. Keeping the size smaller and giving it far more study time cuts the cost per answer so your total budget buys more tries.
2. **When This Answer Flips:** If you only run a model a handful of times after training, a bigger size trained briefly still wins.
3. **What Actually Changes & Step-by-Step Mechanism:** Scaling-law optimization moved from minimizing pretraining loss at fixed training math operations (D = 20N) to jointly minimizing total lifecycle error across model size N, pretraining tokens D. In addition, repeated test-time samples k. Packing more training experience into a smaller model shrinks the per-token cost of every future inference pass and allows more test-time tries within the same fixed serving compute budget.
4. **The Hard Limit It Hits (`boundary_constraint` — Boundary Constraint):** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone. Every real deployment faces a hard combined compute budget across training and serving, so over-sizing weights starves repeated test-time search.
5. **What Test Proves It Wrong (Disproof Test):** If total inference demand is tiny (fewer than a few million tokens served). Or repeated sampling k=1 is fixed with zero search. Chinchilla's 20N training-optimal sizing remains cheaper than heavy overtraining.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Berkeley EE290 (L1, L8, L18) and Sardana et al. (arXiv:2401.00448) show Chinchilla's 20-tokens-per-parameter rule tunes training loss alone, whereas 47 validation runs confirm quality keeps climbing up to 10,000 tokens per parameter.
- **Industrial Lab:** T2 Scaling Laws (arXiv:2604.01411v1, Apr 2026) jointly tune model size N, tokens D. In addition, repeated test-time samples k across >100 models, finding smaller overtrained models beat Chinchilla-optimal models across all 8 tested tasks.
- **Industry:** Serving teams running ~1B+ inference requests or multi-sample coding/reasoning loops pay serving math operations thousands of times per weight. This makes smaller overtrained models far cheaper over the full deployment lifecycle.
- **Gap Diagnosis:** Labs still quote training-only Chinchilla ratios when sizing new model families, causing teams to ship oversized models whose test-time sampling cost blows past serving budgets.

### 2.5 Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md`
- **Source SHA-256:** `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749`

#### Five Whys: Tracing the Failure Down to the Hard Limit

1. **Why This Is a Real Problem:** Why can AI research agents ace complex GPU setup jobs yet stall when asked to invent a new model from scratch? Building a new model takes hours for each single try. When a slow test finishes, the numbers give only a faint clue about what broke. Instead of stepping back to switch to a fresh plan, current agents tweak the same failing idea about five times as often. Those tiny tweaks burn the time and hardware budget inside a dead end. Known setup recipes work well because the right steps are already familiar, so no big plan change is needed.
2. **When This Answer Flips:** This gap shrinks whenever each try gives fast, clear feedback or when the task only needs known engineering steps rather than a brand-new design.
3. **What Actually Changes & Step-by-Step Mechanism:** Mini-Frontier-Lab shifts AI research evaluation from short, single-file code benchmarks to 14-hour 8-GPU AI language model R&D tasks and a 54-hour. 1.5e21-math operation full-loop pipeline from random weights to a chat model, explicitly measuring how agents react after reading delayed experiment logs. Separating recipe execution from hypothesis pivoting exposes why extra tokens and wall-clock hours stall. When each training run consumes hours before returning a noisy metric, re-running minor hyperparameter variants. It avoids formulating a distinct structural hypothesis exhausts the compute budget inside a single local dead end.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. It isolates the feedback_or_delay limit in autonomous R&D. When verification takes hours and 1.5e21 math operation per loop. An agent cannot rely on brute-force trial-and-error and must extract causal diagnosis from sparse delayed outcomes to decide when to abandon a failing line of attack.
5. **What Test Proves It Wrong (Disproof Test):** If an agent trained or prompted with explicit hypothesis-abandonment rules reduces its rerun-to-pivot ratio from ~5x toward ~1x. At the same time, keeping the same 8-GPU and token budget. Yet its pass@1 on structural tasks (such as mfl11, mfl21. Also, mfl20) still plateaus near current levels. Then rerun inertia is not the binding bottleneck.

#### Research vs. Lab vs. Real-World Deployment

- **Academia:** Mini-Frontier-Lab evaluates autonomous AI research on 29 long-horizon open-ended AI language model R&D tasks (8xH100/H200, up to 14h, 9B-36B training, up to 763B serving) plus a 5-stage full-loop chain. Details: arXiv:2612.17333v1, Dec 10, 2026. Meta FAIR, Stanford, UC Berkeley, Princeton, UW. Details: Pretrain -> Midtrain -> SFT -> RL -> human-rating training, 54 agent hours, 1.5e21 math operation. This shows that agents rerun a variant of the same idea roughly 5x as often as they pivot to a new hypothesis.
- **Industrial Lab:** Across 8 frontier models tested on Mini-Frontier-Lab, the best reaches the Frontier bar at only 3.4% pass@1. Details: Fable 5.2 at 3.4% pass@1 and 40.4% Frontier score using 46.7M tokens/run. Gemini 4 Neon at 3.4% pass@1 and 35.6% score. gpt-6-2-astra at 1.7% pass@1 and 43.7% score using 142.0M tokens/run. This closes less than half the gap from baseline to Frontier.
- **Industry:** Production ML engineering teams see a sharp capability split. Agents already score near 100% on well-scoped systems and recipe execution. Details: mfl14 stale 4-bit whole-number async RL at 100%, mfl42 763B serving at 100%, mfl16 scaling-law forecast at 98.7%. mfl02 1M-context small add-on weight adapters at 93.9% across verl, slime, vLLM, SGLang. Also, Harbor. Yet stall on structural discovery and solve 0 of 2,349 TB-Lite terminal attempts with full-loop agent-trained LMs. Details: mfl11 cross-tokenizer distillation 0.0%, mfl21 closed-book fresh news 10.4%, mfl20 smallest LM 20.2%.
- **Gap Diagnosis:** Narratives of autonomous recursive self-improvement assume that extra agent hours and tokens automatically compound into new model capabilities. In contrast, Mini-Frontier-Lab shows that under hours-long delayed training feedback, agents burn GPU budgets on minor tweaks to dead hypotheses. It avoids diagnosing root failures and pivoting to structurally new designs.

## 3. University Course Foundations & Source Files

| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |
| --- | --- | --- | --- |
| Verifiable-Reward RL for Reasoning Models | `rl-first-principles` | `source-passes/deepseek-r1.md` | `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` |
| Repeated Sampling & Test-Time Search Scaling | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `analysis/deep/repeated_sampling_coverage.json` | `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` |
| Verifier Selection Gaps & Reward Hacking | `stanford-cs329a-self-improving-ai-agents-concepts-research` | `analysis/deep/verifier_selection_gap.json` | `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` |
| Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `berkeley-ee290-scalable-ai-concepts-research` | `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` | `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` |
| Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `frontier-signal-atlas` | `sources/mini-frontier-lab-2612.17333v1.md` | `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` |

## 4. What This Document Does Not Show

- **Review Status (`claims_allowed: false`):** All subtopics stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.
- **Scope Boundary:** This document reports only pinned fields in `frontier-landscape.json`. It does not invent benchmark numbers, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each mechanism holds only when its stated condition is met. Run the listed disproof test before relying on it in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
