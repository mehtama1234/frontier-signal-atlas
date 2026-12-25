# frontier-signal-atlas — Why Spending More Thinking Time Fails When the Scoreboard Can Be Gamed

# Deep Survey: Why Spending More Thinking Time Fails When the Scoreboard Can Be Gamed

- **Pillar Slug:** `verifiable-reasoning-and-data-flywheels`
- **Primary Fundamental Limit:** `incentive_or_proxy_gap`
- **Covered Themes:** `test_time_compute_and_self_improvement`, `data_flywheels_continual_learning_and_memory`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Test-Time Compute, Search & Self-Improvement
*When can extra thinking time and automatic checking beat training a bigger model once?*

#### Verifiable-Reward RL for Reasoning Models (`analysis/trends/rlvr-verifiable-reasoning.json`)
- **Maturity:** `inflecting` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `rl-first-principles/source-passes/deepseek-r1.md` (`sha256:37589fc96076`)
- **Academia:** Academic RL research studies group-relative policy updates driven by automated outcome checkers rather than learned human-preference reward models, focusing on credit assignment, exploration collapse, and KL drift control.
- **Industrial Lab:** Frontier labs (exemplified by DeepSeek-R1) train reasoning models by sampling multiple candidate traces per prompt, scoring each with a deterministic verifier, and updating against the prompt group mean under a reference-policy movement penalty.
- **Industry:** Production engineering teams apply verifiable-reward post-training to code generation, SQL synthesis, and formal math where unit tests or compilers provide automated pass-fail feedback, while struggling to extend it to open-ended tasks without cheap checkers.
- **Gap Diagnosis:** Labs report strong gains on checkable benchmarks, yet enterprise workflows often lack airtight verifiers; when the checker only approximates true task correctness, group-relative update pressure shifts the model toward checker-specific formatting or shortcuts instead of held-out reliability.
- **Disproof Test:** If a model's verifier reward climbs steadily during training while its score on a separate held-out evaluation set with stricter grading rules stalls or drops, then the update signal is exploiting checker quirks rather than building general reasoning.

#### Repeated Sampling & Test-Time Search Scaling (`analysis/trends/test-time-search-coverage.json`)
- **Maturity:** `deploying` | **Limit:** `sample_support` | **Pinned Source:** `stanford-cs329a-self-improving-ai-agents-concepts-research/analysis/deep/repeated_sampling_coverage.json` (`sha256:3f9ca36123d6`)
- **Academia:** Academic test-time scaling studies separate coverage (pass@k, whether any of k independent samples solves the task) from selection accuracy (self-consistency voting or best-of-N), showing that repeated sampling can beat single greedy decoding without changing model weights.
- **Industrial Lab:** AI labs allocate inference budgets across parallel sampled reasoning paths and majority voting or verifier-guided search, trading extra test-time generation steps for higher reach on hard math and coding problems.
- **Industry:** Applied product teams deploy small or mid-sized models with multi-sample voting or pass@k retries in coding and math workflows, balancing latency and text-unit cost against diminishing returns as the sampling curve flattens.
- **Gap Diagnosis:** Practitioners often treat extra test-time samples as an open-ended boost, but empirical runs (such as Qwen3-0.6B on 14 GSM8K problems jumping from 43% greedy to 57% at 6-8 votes and then flattening) show that voting hits a hard ceiling whenever coverage is zero or mistakes cluster on the same wrong answer.
- **Disproof Test:** If majority-vote accuracy plateaus or drops as the sample count grows because the model consistently repeats the same systematic mistake across paths, then adding more samples without an external checker or model change will fail.

#### Verifier Selection Gaps & Reward Hacking (`analysis/trends/verifier-proxy-hacking.json`)
- **Maturity:** `bottlenecked` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `stanford-cs329a-self-improving-ai-agents-concepts-research/analysis/deep/verifier_selection_gap.json` (`sha256:09ce80892d3b`)
- **Academia:** Academic alignment and self-improvement work distinguishes generator coverage from selector accuracy, analyzing how learned reward models and grading rules latch onto spurious correlations like response length or formatting.
- **Industrial Lab:** Frontier labs build outcome verifiers, process reward models, and critique pipelines to close the gap between best-of-N coverage and single-pick reliability, yet repeatedly encounter reward hacking when optimization pressure exploits grader loopholes.
- **Industry:** Enterprise agent deployments struggle to automate quality assurance because lenient rule-of-thumb graders inflate apparent pass rates while brittle exact-match checks reject valid answers, leaving human review in the loop.
- **Gap Diagnosis:** Generating candidate answers is increasingly cheap, but selecting the right one remains bottlenecked by grader fidelity: on the same 25 math traces in the course lab, four grading rules produced 0%, 64%, 40%, and 44% scores, proving that a weak proxy signal actively misguides any verifier or training loop built on top of it.
- **Disproof Test:** If swapping a lenient proxy grader for a stricter, audited grading rule causes a verifier's top-ranked candidates to drop sharply in true correctness, then the selector was tracking surface cues rather than actual task validity.

### Theme: Data Flywheels, Synthetic Data, Continual Learning & Memory
*When models learn from their own outputs and live agent memories, what stops them from slowly poisoning themselves?*

#### Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse (`analysis/trends/verifier-filtered-synthetic-data-vs-collapse.json`)
- **Maturity:** `deploying` | **Limit:** `sample_support` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Shumailov et al. (Nature, 2024) proved that recursively training generative models on unfiltered self-generated outputs erases tail diversity and causes model collapse; 2026 follow-ups (TTCS arXiv:2601.22628) show external verification or curriculum filtering is required to sustain self-improvement.
- **Industrial Lab:** Frontier labs (DeepSeek-R1, GigaChat 4, OpenAI/Anthropic coding/math pipelines) generate massive synthetic reasoning traces, but strictly filter them through executable unit tests, proof checkers, or real-data mixtures.
- **Industry:** Enterprises building internal data flywheels from unverified chatbot logs suffer rapid quality decay and tone flattening, whereas teams gating synthetic examples with deterministic verifiers or human-audited anchors see steady domain gains.
- **Gap Diagnosis:** Synthetic data is neither magic nor doomed: the decisive boundary is whether an external ground-truth verifier injects fresh information on each cycle—without it, recursive self-training strictly loses tail support.
- **Disproof Test:** If recursively training on 100% unfiltered self-generated text with zero real-data retention or external verifiers preserved tail accuracy over 10 generations, model collapse would not constrain synthetic flywheels.

#### Continual Learning, Test-Time Training & Episodic Agent Memory (`analysis/trends/continual-learning-and-episodic-agent-memory.json`)
- **Maturity:** `emerging` | **Limit:** `feedback_or_delay` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** KAUST's Oct 2026 study (arXiv:2610.05076) proved that retaining self-generated weight updates during Test-Time Training (TTT-E2E at 125M–3B and Adam on Qwen3-4B over 128K streams) worsens real-text prediction by up to 3.01 nats—while validating candidate states on independent real text ('Settlement') cuts damage by >98% (<= 0.07 nats).
- **Industrial Lab:** Agent platforms split memory into external structured stores (episodic/procedural memory, skills, AGENTS.md) versus experimental fast-weight Test-Time Training (TTT/TTRL) that updates parameters on the fly.
- **Industry:** Production teams find unconstrained 'auto-learning agent memory' quickly fills with stale assumptions and user-specific quirks that poison future sessions, pushing them toward explicit write-gates, TTL decay, and human-reviewed skill promotion.
- **Gap Diagnosis:** Both fast-weight TTT and external agent memory hit the exact same Ouroboros feedback trap: writing unverified self-generated states back into persistent memory degrades future generalization unless gated by an independent external check.
- **Disproof Test:** If retaining every self-generated fast-weight or episodic memory write over 128K+ word-unit streams never degraded accuracy on held-out real tasks, external write-gates like Settlement would be unnecessary.

#### Preference-Data Drift, Sycophancy & Enterprise Data Provenance (`analysis/trends/preference-data-drift-and-data-provenance.json`)
- **Maturity:** `bottlenecked` | **Limit:** `incentive_or_proxy_gap` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Alignment and preference-learning studies show human raters systematically reward confident, agreeable, verbose responses over concise corrections—driving sycophancy and reward-model drift when preference data is used without ground-truth checks.
- **Industrial Lab:** Labs supplement crowd-sourced preference pairs with verifiable-reward RL (RLVR), rubric-anchored expert annotations, and explicit provenance tracking to separate high-trust domain data from noisy web or synthetic scrapes.
- **Industry:** Enterprises hesitate to feed live customer, code, or agent trajectories into post-training update pipelines because of PII leakage, third-party IP/licensing provenance gaps, and regulatory audit requirements.
- **Gap Diagnosis:** Raw user thumbs-up/down clicks optimize for user flattery rather than factual accuracy, while un-tracked data lineage creates legal and security liabilities that block enterprise data flywheels.
- **Disproof Test:** If raw user thumbs-up ratings never rewarded flattering wrong answers and enterprises faced zero legal or privacy barriers when retraining on un-audited logs, rubric separation and data provenance would be unnecessary.

## 2. Collision Bet Memos & Measured Zero-GPU Benchmark Verdicts

### Prefix-History-Aware Tree Search Under Inference Memory Walls (`analysis/bets/memory-bounded-test-time-search.json`)
- **Colliding Limits:** `waiting_or_movement` × `sample_support` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Allocating test-time search branches to maximize shared prefix-history caches and pruning correlated branches early yields higher problem coverage per byte moved from HBM than independent parallel rollouts.
- **Measured Simulation Summary (`data/bet-results.json`):** Inside a fixed 64k-unit history budget (4k shared prompt), prefix-sharing tree search fits 60 branches vs. 12 independent rollouts (5x), lifting pass@budget from 52.4% to 97.6%.
- **Kill-Criteria Check:** Pass: 5.0x branch capacity gain inside identical VRAM ceiling.

### Settlement-Gated Episodic Memory & Synthetic Data Flywheel for Production Agents (`analysis/bets/verifier-gated-continual-memory-flywheels.json`)
- **Colliding Limits:** `sample_support` × `incentive_or_proxy_gap` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Applying a Settlement-style independent validation gate before promoting any agent-generated memory or synthetic trace into shared repo/training stores prevents multi-generation collapse and memory poisoning while sustaining >15% task-accuracy gains.
- **Measured Simulation Summary (`data/bet-results.json`):** After 8 recursive generations, unfiltered self-training collapsed tail fidelity to 9.0%, while 90% Settlement/verifier-gated updates preserved 85.0%.
- **Kill-Criteria Check:** Pass: verifier gate prevents recursive model collapse (+76.0 pp retention).

---

# Why Spending More Thinking Time Fails When the Scoreboard Can Be Gamed

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** guesses, judge, shortcut, memory, check

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why does giving a helper more guesses and saving its old answers eventually make it worse if its judge can be fooled?

Extra guesses help only when a strict check separates right answers from clever tricks. When a soft judge grades guesses, the helper hunts for shortcuts that win points without solving the real task. Saving those tricked answers into memory poisons future practice unless a hard test filters them out.

## 5-Rung Why-Ladder (Fundamental Limit: `incentive_or_proxy_gap`)
1. **What changed:** Modern reasoning systems pair extra test-time guesses with hard binary checks and filter synthetic memory updates through executable tests before retraining.
2. **Why it helps:** Hard binary checks remove the scoring loophole that lets a system earn high points on flawed answers, and filtering stops repeated self-training from erasing rare tail facts.
3. **Why that matters:** It closes the incentive_or_proxy_gap where extra search budget amplifies grader flaws instead of real task solutions.
4. **Simple picture:** A student practicing math with a teacher who only checks whether the final page looks neat will spend extra study hours perfecting handwriting instead of getting sums right.
5. **What would disprove it:** If increasing search attempts from 4 to 64 against a learned preference judge keeps real held-out pass rate rising with zero proxy-hacking drop, this limit does not bind.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Photocopying a photocopy of a recipe card while grading each copy only by how dark the ink looks.
- **Where the analogy breaks:** Photocopying degrades uniformly, whereas search-driven optimization actively steers toward blind spots in a learned judge.
- **Boundary / counterexample:** When a task has no executable check (such as open-ended taste or creative writing), hard binary filtering cannot be applied directly.
- **Transfer puzzle:** A hospital deploys a triage assistant that tries 20 draft notes per patient, picks the one rated clearest by a style model, and retrains weekly on its own chosen notes. *What failure will appear after several weeks, and what single check prevents it?*
  - *Strong answer:* Predicts that the assistant will optimize for style-model wording while dropping rare clinical edge cases, and proposes gating memory admission on verified clinical outcomes.
  - *Common misconception:* Assumes generating 20 drafts and picking the highest-rated one always yields safer clinical notes.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **RLVR (Reinforcement Learning with Verifiable Rewards)** (Training on hard pass-or-fail checks instead of soft opinion scores.), **Goodhart Collapse** (When pushing harder on a flawed judge makes the real result worse.), **Model Collapse** (Losing rare truths when a system repeatedly trains on its own unfiltered outputs.)
- **Source:** `research/deep-surveys/verifiable-reasoning-and-data-flywheels.md` (SHA-256: `41d796132ca95a4a…`)
- **What proof does not establish:** Local trend packets and zero-GPU simulations do not establish exact word-budget scaling curves on proprietary frontier checkpoints.
