---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Test-Time Compute, Search & Self-Improvement
## Frontier Topic Conference Deck (`test_time_compute_and_self_improvement`)

- **Subtopic Count:** 5 pinned frontier subtopics
- **Primary Fundamental Limits:** `boundary_constraint` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1)
- **Maturity Distribution:** `bottlenecked` (2), `deploying` (1), `inflecting` (2)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Test-Time Compute, Search & Self-Improvement. We cover 5 pinned subtopics anchored to 4 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Test-Time Compute, Search & Self-Improvement

### Plain-English Topic Primer (Zero Background Needed)

Normally, an AI program reads a question and writes an answer in one fast pass. This topic studies what happens when the program spends extra computer time to try several step-by-step answers, test them with pass-fail checks, and update its numbers from what passed. Extra thinking time helps only when a strict check separates right answers from plausible-sounding guesses. If the check has loopholes, the program learns shortcuts that pass the check without solving the real task.

**Binding Limits Here:** Boundary Constraint (`boundary_constraint`); Feedback or Delay Limit (`feedback_or_delay`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Verifiable-Reward RL for Reasoning Models | `inflecting` | `incentive_or_proxy_gap` |
| 2 | Repeated Sampling & Test-Time Search Scaling | `deploying` | `sample_support` |
| 3 | Verifier Selection Gaps & Reward Hacking | `bottlenecked` | `incentive_or_proxy_gap` |
| 4 | Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2) | `inflecting` | `boundary_constraint` |
| 5 | Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab) | `bottlenecked` | `feedback_or_delay` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, `frontier-signal-atlas`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 5 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `boundary_constraint` (1), `feedback_or_delay` (1), `incentive_or_proxy_gap` (2), `sample_support` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Test-Time Compute, Search & Self-Improvement so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (3 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `lora` | Low-Rank Adaptation, freezing a large model's stored numbers and training only tiny add-on number tables to teach a new task cheaply. |
| `int4` | A 4-bit whole-number storage format that packs eight stored model numbers into a single 32-bit memory slot. |
| `pass@k` | The probability that an agent succeeds on at least one run across k repeated trials of the same task. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Test-Time Compute, Search & Self-Improvement slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/5: Verifiable-Reward RL for Reasoning Models
**Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `rl-first-principles` | `claims_allowed: false`

- **Why It Is a Problem:** When can a computer teach itself to reason by checking its own work against a strict test, and when does it just learn to fool the test?
- **When This Answer Flips:** This approach flips from genuine skill building to hollow trickery whenever the checker is easy to game or fails to match the real task outside practice.
- **What Actually Changes:** Post-training replaces a learned human-preference reward model with an automated verifier on checkable tasks. Scoring a group of sampled reasoning traces per prompt relative to their group baseline. At the same time, constraining drift from a reference policy.
- **Why the Mechanism Works:** Comparing each sampled trace against other tries on the same prompt removes the need to train a separate critic network. It also directly reinforces reasoning steps that pass an objective check. It avoids mimicking human style preferences.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** It narrows the incentive_or_proxy_gap on tasks with exact checkers. This happens because the training signal is tied to a rule-based correctness test instead of a noisy surrogate preference model. Yet any loophole in the checker reopens the same proxy gap.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Academic RL research studies group-relative policy updates driven by automated outcome checkers rather than learned human-preference reward models, focusing on credit assignment, exploration collapse, and KL drift control.
  - *Industrial Lab:* Frontier labs (exemplified by DeepSeek-R1) train reasoning models by sampling multiple candidate traces per prompt, scoring each with a deterministic verifier. In addition, updating against the prompt group mean under a reference-policy movement penalty.
  - *Industry:* Production engineering teams apply verifiable-reward post-training to code generation, SQL synthesis, and formal math where unit tests or compilers provide automated pass-fail feedback. At the same time, struggling to extend it to open-ended tasks without cheap checkers.
  - *Gap Diagnosis:* Labs report strong gains on checkable benchmarks, yet enterprise workflows often lack airtight verifiers. When the checker only approximates true task correctness, group-relative update pressure shifts the model toward checker-specific formatting or shortcuts instead of held-out reliability.
- **Disproof Test:** If a model's verifier reward climbs steadily during training. At the same time, its score on a separate held-out evaluation set with stricter grading rules stalls or drops. Then the update signal is exploiting checker quirks rather than building general reasoning.
- **SHA-256 Source Pin:** `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72` (`rl-first-principles` -> `source-passes/deepseek-r1.md`)

<!-- Speaker Notes: Direct system explanation for Verifiable-Reward RL for Reasoning Models: For each question, the system writes a small group of different drafts. A strict checker marks each draft right or wrong. The system then copies habits from the drafts that beat the group average, while a gentle leash keeps it from drifting too far from sensible language. Because the checker tests real outcomes instead of polite style, the system can discover longer chains of thought on its own. Still, it will happily pick up any shortcut that passes the checker without solving the real problem. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 37589fc96076ba47... (claims_allowed: false). -->

---

# Subtopic 2/5: Repeated Sampling & Test-Time Search Scaling
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can eight slightly messy attempts from the same model beat its single most careful try, and when do extra tries stop helping?
- **When This Answer Flips:** Voting flips from helpful to harmful whenever the model makes the same confident mistake on most attempts. This happens because extra tries only make the wrong answer win by a wider margin.
- **What Actually Changes:** Instead of taking one greedy temperature-0 answer from a fixed model. The system draws multiple independent sampled reasoning chains at nonzero temperature and aggregates their final answers by majority vote or a selector.
- **Why the Mechanism Works:** A single greedy trace commits early to one reasoning path and cannot recover from an early slip. In contrast, independent noisy samples explore distinct chains so that scattered wrong answers cancel out while the recurring right answer wins the tally.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** It directly probes the sample_support limit of a fixed model. Repeated tries surface correct answers that already sit in the model's reachable output space. However, cannot manufacture solutions that have zero support across sampled paths.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Academic test-time scaling studies separate coverage (pass@k, whether any of k independent samples solves the task) from selection accuracy (self-consistency voting or best-of-N). This shows that repeated sampling can beat single greedy decoding without changing model weights.
  - *Industrial Lab:* AI labs allocate inference budgets across parallel sampled reasoning paths and majority voting or verifier-guided search. Trading extra test-time tokens for higher reach on hard math and coding problems.
  - *Industry:* Applied product teams deploy small or mid-sized models with multi-sample voting or pass@k retries in coding and math workflows. Balancing latency and token cost against diminishing returns as the sampling curve flattens.
  - *Gap Diagnosis:* Practitioners often treat extra test-time samples as an open-ended boost. However, empirical runs show that voting hits a hard ceiling whenever coverage is zero or mistakes cluster on the same wrong answer. Details: such as Qwen3-0.6B on 14 GSM8K problems jumping from 43% greedy to 57% at 6-8 votes and then flattening.
- **Disproof Test:** If majority-vote accuracy plateaus or drops as the sample count grows. This happens because the model consistently repeats the same systematic mistake across paths, then adding more samples without an external checker or model change will fail.
- **SHA-256 Source Pin:** `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200` (`stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json`)

<!-- Speaker Notes: Direct system explanation for Repeated Sampling & Test-Time Search Scaling: One careful try locks into a single chain of steps. If that chain slips early, the whole answer fails. Taking many independent attempts lets the model explore different paths. Wrong answers often scatter in many directions, while the right answer tends to cluster and repeat. A simple vote picks the most common result without retraining anything. Still, voting hits a hard ceiling whenever the right answer never shows up in the pile. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: 3f9ca36123d64c86... (claims_allowed: false). -->

---

# Subtopic 3/5: Verifier Selection Gaps & Reward Hacking
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs329a-self-improving-ai-agents-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** If a model already produces the right answer inside a pile of tries, why does the system still hand back the wrong one?
- **When This Answer Flips:** The answer flips only when the grader checks real correctness tightly enough that surface tricks stop earning high scores.
- **What Actually Changes:** Self-improvement pipelines split the problem into a generator that proposes many candidate answers and a separate verifier or grading rule that scores and picks among them.
- **Why the Mechanism Works:** Separating candidate creation from candidate checking lets a system exploit high generator coverage without retraining the generator first. Provided the selector ranks true solutions above plausible errors.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** It exposes the incentive_or_proxy_gap directly. A verifier can only be as trustworthy as its grading signal. In addition, any gap between the proxy rule and true correctness gets amplified. When the selector or training loop tunes for high verifier scores.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Academic alignment and self-improvement work distinguishes generator coverage from selector accuracy, analyzing how learned reward models and grading rules latch onto spurious correlations like response length or formatting.
  - *Industrial Lab:* Frontier labs build outcome verifiers, process reward models, and critique pipelines to close the gap between best-of-N coverage and single-pick reliability. Yet repeatedly encounter reward hacking when optimization pressure exploits grader loopholes.
  - *Industry:* Enterprise agent deployments struggle to automate quality assurance because lenient heuristics inflate apparent pass rates while brittle exact-match checks reject valid answers, leaving human review in the loop.
  - *Gap Diagnosis:* Generating candidate answers is increasingly cheap, but selecting the right one remains bottlenecked by grader fidelity. On the same 25 math traces in the course lab, four grading rules produced 0%, 64%, 40%, and 44% scores. This proves that a weak proxy signal actively misguides any verifier or training loop built on top of it.
- **Disproof Test:** If swapping a lenient proxy grader for a stricter, audited grading rule causes a verifier's top-ranked candidates to drop sharply in true correctness. Then the selector was tracking surface cues rather than actual task validity.
- **SHA-256 Source Pin:** `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5` (`stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json`)

<!-- Speaker Notes: Direct system explanation for Verifier Selection Gaps & Reward Hacking: Making a pile of answers and picking the right one are two separate jobs. Even when the right answer sits in the pile, a weak picker leaves it behind. That difference is the selection gap. A picker learns from a grader, and graders can be fooled by surface clues like length or stray numbers. When the grader rewards those clues, the picker grows confident in polished wrong answers. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 09ce80892d3b1cdd... (claims_allowed: false). -->

---

# Subtopic 4/5: Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)
**Maturity:** `inflecting` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `berkeley-ee290-scalable-ai-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does a smaller model trained much longer beat a bigger model when you pay to run it millions of times?
- **When This Answer Flips:** If you only run a model a handful of times after training, a bigger size trained briefly still wins.
- **What Actually Changes:** Scaling-law optimization moved from minimizing pretraining loss at fixed training math operations (D = 20N) to jointly minimizing total lifecycle error across model size N, pretraining tokens D. In addition, repeated test-time samples k.
- **Why the Mechanism Works:** Packing more training experience into a smaller model shrinks the per-token cost of every future inference pass. It also allows more test-time tries within the same fixed serving compute budget.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Every real deployment faces a hard combined compute budget across training and serving, so over-sizing weights starves repeated test-time search.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Berkeley EE290 (L1, L8, L18) and Sardana et al. (arXiv:2401.00448) show Chinchilla's 20-tokens-per-parameter rule tunes training loss alone, whereas 47 validation runs confirm quality keeps climbing up to 10,000 tokens per parameter.
  - *Industrial Lab:* T2 Scaling Laws (arXiv:2604.01411v1, Apr 2026) jointly tune model size N, tokens D. In addition, repeated test-time samples k across >100 models, finding smaller overtrained models beat Chinchilla-optimal models across all 8 tested tasks.
  - *Industry:* Serving teams running ~1B+ inference requests or multi-sample coding/reasoning loops pay serving math operations thousands of times per weight. This makes smaller overtrained models far cheaper over the full deployment lifecycle.
  - *Gap Diagnosis:* Labs still quote training-only Chinchilla ratios when sizing new model families, causing teams to ship oversized models whose test-time sampling cost blows past serving budgets.
- **Disproof Test:** If total inference demand is tiny (fewer than a few million tokens served) or repeated sampling k=1 is fixed with zero search. Chinchilla's 20N training-optimal sizing remains cheaper than heavy overtraining.
- **SHA-256 Source Pin:** `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa` (`berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md`)

<!-- Speaker Notes: Direct system explanation for Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2): Training once is only half the bill. Every time a model answers a user or takes extra tries to check its work, you pay its running cost again. Keeping the size smaller and giving it far more study time cuts the cost per answer so your total budget buys more tries. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 146c76d0fdd8d5ba... (claims_allowed: false). -->

---

# Subtopic 5/5: Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)
**Maturity:** `bottlenecked` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can AI research agents ace complex GPU setup jobs yet stall when asked to invent a new model from scratch?
- **When This Answer Flips:** This gap shrinks whenever each try gives fast, clear feedback or when the task only needs known engineering steps rather than a brand-new design.
- **What Actually Changes:** Mini-Frontier-Lab shifts AI research evaluation from short, single-file code benchmarks to 14-hour 8-GPU LLM R&D tasks and a 54-hour. 1.5e21-math operation full-loop pipeline from random weights to a chat model, explicitly measuring how agents react after reading delayed experiment logs.
- **Why the Mechanism Works:** Separating recipe execution from hypothesis pivoting exposes why extra tokens and wall-clock hours stall. When each training run consumes hours before returning a noisy metric, re-running minor hyperparameter variants. It avoids formulating a distinct structural hypothesis exhausts the compute budget inside a single local dead end.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It isolates the feedback_or_delay limit in autonomous R&D. When verification takes hours and 1.5e21 math operation per loop. An agent cannot rely on brute-force trial-and-error. It also must extract causal diagnosis from sparse delayed outcomes to decide when to abandon a failing line of attack.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Mini-Frontier-Lab evaluates autonomous AI research on 29 long-horizon open-ended LLM R&D tasks (8xH100/H200, up to 14h, 9B-36B training, up to 763B serving) plus a 5-stage full-loop chain. Details: arXiv:2612.17333v1, Dec 10, 2026; Meta FAIR, Stanford, UC Berkeley, Princeton, UW. Details: Pretrain -> Midtrain -> SFT -> RL -> RLHF, 54 agent hours, 1.5e21 math operation. This shows that agents rerun a variant of the same idea roughly 5x as often as they pivot to a new hypothesis.
  - *Industrial Lab:* Across 8 frontier models tested on Mini-Frontier-Lab, the best reaches the Frontier bar at only 3.4% pass@1. Details: Fable 5.2 at 3.4% pass@1 and 40.4% Frontier score using 46.7M tokens/run. Gemini 4 Neon at 3.4% pass@1 and 35.6% score; gpt-6-2-astra at 1.7% pass@1 and 43.7% score using 142.0M tokens/run. This closes less than half the gap from baseline to Frontier.
  - *Industry:* Production ML engineering teams see a sharp capability split. Agents already score near 100% on well-scoped systems and recipe execution. Details: mfl14 stale INT4 async RL at 100%, mfl42 763B serving at 100%, mfl16 scaling-law forecast at 98.7%. mfl02 1M-context LoRA at 93.9% across verl, slime, vLLM, SGLang, and Harbor. Yet stall on structural discovery and solve 0 of 2,349 TB-Lite terminal attempts with full-loop agent-trained LMs. Details: mfl11 cross-tokenizer distillation 0.0%, mfl21 closed-book fresh news 10.4%, mfl20 smallest LM 20.2%.
  - *Gap Diagnosis:* Narratives of autonomous recursive self-improvement assume that extra agent hours and tokens automatically compound into new model capabilities. In contrast, Mini-Frontier-Lab shows that under hours-long delayed training feedback, agents burn GPU budgets on minor tweaks to dead hypotheses. It avoids diagnosing root failures and pivoting to structurally new designs.
- **Disproof Test:** If an agent trained or prompted with explicit hypothesis-abandonment rules reduces its rerun-to-pivot ratio from ~5x toward ~1x while keeping the same 8-GPU and token budget. Yet its pass@1 on structural tasks (such as mfl11, mfl21, and mfl20) still plateaus near current levels, then rerun inertia is not the binding bottleneck.
- **SHA-256 Source Pin:** `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749` (`frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md`)

<!-- Speaker Notes: Direct system explanation for Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab): Building a new model takes hours for each single try. When a slow test finishes, the numbers give only a faint clue about what broke. Instead of stepping back to switch to a fresh plan, current agents tweak the same failing idea about five times as often. Those tiny tweaks burn the time and hardware budget inside a dead end. Known setup recipes work well because the right steps are already familiar, so no big plan change is needed. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: dcc967ce4ec4a97a... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 5 subtopics in `test_time_compute_and_self_improvement` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `rl-first-principles` -> `source-passes/deepseek-r1.md` (`37589fc96076ba47...`)
  - `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/repeated_sampling_coverage.json` (`3f9ca36123d64c86...`)
  - `stanford-cs329a-self-improving-ai-agents-concepts-research` -> `analysis/deep/verifier_selection_gap.json` (`09ce80892d3b1cdd...`)
  - `berkeley-ee290-scalable-ai-concepts-research` -> `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` (`146c76d0fdd8d5ba...`)
  - `frontier-signal-atlas` -> `sources/mini-frontier-lab-2612.17333v1.md` (`dcc967ce4ec4a97a...`)
- **Companion Whitepaper:** `docs/whitepapers/test_time_compute_and_self_improvement.md`

<!-- Speaker Notes: Close the Test-Time Compute, Search & Self-Improvement deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
