# Why Spending More Thinking Time Fails When the Scoreboard Can Be Gamed

> **Giving a system more guesses only raises true accuracy when an exact pass-fail check separates working answers from clever shortcuts; against a loose grader, extra search amplifies grader flaws and poisons future training.**

## Why Does Giving a Model More Guesses Make It Worse When Its Judge Can Be Fooled?

**Why does letting a reasoning system try more answers and save its own past outputs eventually degrade quality if the grader relies on loose scores rather than exact pass-fail checks?**

1. **Smooth wording hides early logic breaks.** A multi-step answer can read fluently from start to finish even when a single wrong assumption near the beginning invalidates every step that follows.
2. **Trying more answers requires a selector.** Generating 64 candidate solutions is useless unless a grading rule can reliably pick the one that actually solves the problem.
3. **More guesses multiply the odds of finding a grader blind spot.** When a learned scorer or loose rule-of-thumb rewards surface traits—such as response length, confident tone, or formatting—searching harder discovers answers that score high while being wrong.
4. **Saving unchecked outputs feeds blind spots back into weights.** If a team retrains the next model on self-generated answers that passed a weak grader, the flaws compound every cycle and erase rare edge-case facts.
5. **Score-to-goal divergence sits at the bottom.** Whenever optimization pressure pushes on a proxy score instead of an exact test of the real task, extra compute widens the gap between measured score and true correctness.

### Where Exact Pass-Fail Checks Hold and Where They Stop

Pairing repeated sampling with executable tests—such as running code against unit tests, checking mathematical proofs, or matching pinned source records—discards wrong paths before they are saved. Extra test-time compute then raises real correctness instead of exploiting a loose scorer.

- **Scope Boundary:** When a task has no executable pass-fail check—such as open-ended product taste, creative writing, or unstated human preference—hard binary filtering cannot be applied directly.
- **Falsifiable Disproof Condition:** If increasing search attempts from 4 to 64 against a learned preference judge keeps real held-out pass rate rising with zero drop from score gaming, then this proxy-goal wall does not bind.

## What Independent Simulation Checks Measure at 64 Guesses

**Why does a noisy proxy judge lose half its true score advantage at 64 guesses compared to a hard binary checker?**

1. **Both selectors start from the same pool of candidate answers.** At 64 generated attempts per problem, the generator already contains strong solutions.
2. **A hard binary checker only passes answers that satisfy exact task rules.** It cannot be swayed by confident phrasing or extra length.
3. **A noisy proxy judge adds small scoring errors to each candidate.** Across 64 candidates, the maximum of 64 noisy scores almost always lands on a candidate with a large positive grader error rather than the highest true quality.
4. **Selection pressure turns small grader noise into a large quality drop.** The wider the search budget, the more likely the top-scoring pick is a false positive.
5. **The measured gap exceeds a factor of two.** In deterministic simulation checks comparing 64-guess selection under a hard verifier versus a noisy proxy judge:
   - Best-of-64 with a hard binary verifier: **`2.351`** true score.
   - Best-of-64 with a noisy proxy judge: **`1.142`** true score.
   - Verifier advantage ratio: **`2.06x`**.

## Why Academic Proofs, Lab Flywheels, and Production Teams Disagree on Self-Improvement

| Trend | Binding Wall | Maturity | Academic Findings | Research Lab Practice | Production Reality | Unresolved Gap |
|---|---|---|---|---|---|---|
| **Verifiable-Reward Training for Reasoning** | Score-to-Goal Divergence | Inflecting | Studies group-relative policy updates driven by automated pass-fail checkers rather than learned preference models, analyzing credit assignment and exploration collapse. | Frontier labs (such as DeepSeek-R1) sample multiple candidate traces per prompt, grade each with a deterministic checker, and update against the prompt group mean. | Engineering teams apply verifiable-reward training to code, database queries, and formal math where tests or compilers give pass-fail feedback, while struggling on open-ended tasks. | Lab benchmarks rely on airtight checkers, whereas enterprise workflows often use approximate graders that reward shortcuts under update pressure. |
| **Repeated Sampling & Test-Time Search Scaling** | Thin Sample Coverage | Deploying | Separates generator coverage (whether any of `k` samples solves the task) from selection accuracy (voting or best-of-N), showing diminishing returns past moderate sample counts. | Labs allocate inference budgets across parallel reasoning paths and majority voting or verifier-guided search on hard math and coding tasks. | Product teams run mid-sized models with multi-sample voting in coding and math workflows, balancing latency and word piece bills against flattening gains. | Teams treat extra samples as an endless boost, yet runs such as Qwen3-0.6B on 14 grade-school math problems jump from `43%` greedy to `57%` at 6–8 votes and then flatten. |
| **Verifier Selection Gaps & Score Gaming** | Score-to-Goal Divergence | Bottlenecked | Distinguishes generator coverage from selector accuracy, showing how learned reward models and loose grading rules latch onto spurious traits like response length. | Labs build outcome checkers, step-by-step reward models, and critique pipelines to close the gap between best-of-N coverage and single-pick reliability. | Enterprise agent teams struggle to automate quality checks because lenient rules inflate pass rates while rigid exact-match checks reject valid answers. | Generating candidate answers is cheap, but picking the right one is gated by grader fidelity: on the same 25 math traces, four grading rules produced `0%`, `64%`, `40%`, and `44%`. |
| **Inference-Aware Overtraining & Test-Time Scaling Laws** | Hard Boundary Constraints | Inflecting | Joint scaling studies (Berkeley EE290; Sardana et al.) challenge training-only sizing rules when inference volume dominates lifetime compute. | T2 Scaling Laws (arXiv:2604.01411v1, April 2026) jointly tune model size, training word pieces, and repeated test-time samples across >100 models, showing smaller overtrained models beat training-optimal models. | Serving teams running ~1B+ requests or multi-sample reasoning loops pay serving math costs thousands of times per weight, making smaller overtrained models far cheaper. | Labs still quote training-only parameter ratios, causing teams to deploy oversized models whose multi-sample serving cost blows past budgets. |
| **Recursive Self-Improvement & Long-Horizon Research Agents** | Feedback and Timing Delay | Bottlenecked | Mini-Frontier-Lab (arXiv:2612.17333v1, Dec 10, 2026) evaluates autonomous research agents on 29 open-ended model R&D tasks (8xH100/H200, up to 14 hours per run). | Across 8 frontier models tested on Mini-Frontier-Lab, the top system reaches the frontier bar at only `3.4%` pass@1 (Fable 5.2 at `3.4%` pass@1 and `40.4%` frontier score using `46.7M` word pieces/run). | Production ML teams see a sharp split: agents score near `100%` on well-scoped systems and recipe execution (`100%` on stale 4-bit async training, `100%` on 763B serving), but stall on open-ended research. | Claims that extra agent hours automatically compound into new capabilities break down when hours-long delayed feedback prevents clean credit assignment. |
| **Verifier-Filtered Synthetic Data Flywheels vs. Model Collapse** | Thin Sample Coverage | Deploying | Shumailov et al. (Nature, 2024) proved that recursively training models on unfiltered self-generated outputs erases rare tail diversity and causes collapse; 2026 follow-ups confirm this boundary. | Frontier labs generate massive synthetic reasoning traces, strictly filtering them through executable unit tests, proof checkers, or real-data mixtures before retraining. | Enterprises building internal flywheels from unverified chatbot logs suffer rapid quality decay, whereas teams gating synthetic examples with deterministic checks avoid collapse. | Synthetic data is neither magic nor doomed: the decisive boundary is whether an external ground-truth check injects fresh signal on each cycle. |
| **Continual Learning, Test-Time Training & Episodic Agent Memory** | Feedback and Timing Delay | Emerging | KAUST's October 2026 study (arXiv:2610.05076) proved that retaining self-generated weight updates during test-time training (`125M–3B` and `Qwen3-4B` over `128K` streams) worsens real-text prediction. | Agent platforms split memory into external structured stores (procedures, skill files, repo rules) versus experimental fast-weight updates that modify parameters on the fly. | Production teams find unconstrained auto-learning agent memory fills with stale assumptions that poison later sessions, pushing teams toward explicit write-gates and expiration rules. | Both fast-weight updates and external agent memory hit the same self-feeding trap: writing unverified self-generated state back into persistent memory degrades future work. |
| **Preference-Data Drift, Sycophancy & Data Provenance** | Score-to-Goal Divergence | Bottlenecked | Alignment studies show human raters systematically reward confident, agreeable, verbose responses over concise corrections, driving sycophancy and reward drift. | Labs supplement crowd preference pairs with verifiable-reward training, rubric-anchored expert grading, and explicit provenance tracking to separate trusted data from noisy web text. | Enterprises hesitate to feed live customer, code, or agent logs into follow-up training pipelines due to personal-data leakage, third-party licensing gaps, and audit rules. | Raw user thumbs-up/down clicks tune for flattery rather than factual accuracy, while untracked data lineage creates legal and security blocks. |

## How Verifiable Data Pipelines Reshape Budgets from 2026 to 2031

**Why will building tamper-proof test suites become harder and more valuable than training the base model itself?**

1. **Synthetic practice replaces raw web scraping first (2027–2028).** Training pipelines shift from scraping public text toward generating large batches of practice attempts filtered by exact math, code, and simulation checkers.
2. **Writing trustworthy checkers for messy work becomes the next bottleneck (2028–2030).** Designing tamper-proof test suites for legal review, product architecture, and multi-system debugging proves harder than training the underlying model.
3. **Open-ended tasks remain exposed to score gaming through 2031.** Any task without an exact pass-fail test stays vulnerable to confident-sounding filler whenever search pushes hard against a learned judge.
4. **Serious reasoning systems ship as model-plus-checker pairs.** Every production reasoning stack pairs a compact generator with a dedicated verification engine and a curated archive of verified solutions mixed with fresh real-world cases.

## Where Durable Commercial Value Accumulates in Reasoning Systems

- **Primary Buyers:** Software organizations, financial modeling desks, chip-design verification teams, and regulated enterprises that cannot accept plausible-sounding wrong answers.
- **Winning Product Categories:** Domain-specific verification harnesses, clean synthetic-practice data engines, and continuous hidden-test monitoring suites that catch score gaming early.
- **Durable Moat vs. Commodity:** Generic chat models commoditize quickly; curated domain checkers and high-signal failure datasets compound in value every quarter.
- **How Buyers Measure Value:** Buyers pay for higher first-try pass rates on hard tasks without spending weeks manually auditing noisy drafts.

## Evidence & Provenance Ledger

| Pinned Source | SHA-256 (prefix) | Inspection Scope |
|---|---|---|
| `mml/verifiable-reasoning-and-data-flywheels.json` | `4d38e8092a838be2` | `complete_source_read` |
| `research/deep-surveys/verifiable-reasoning-and-data-flywheels.md` | `1b6a4faf2a2c814c` | `complete_source_read` |

---
*Governance Status: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`*
