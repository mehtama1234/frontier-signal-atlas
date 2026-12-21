# Test-Time Compute, Search, and Self-Improvement
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in AI or computer chips.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 1, 5 subtopics), anchored across `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, and `frontier-signal-atlas`.

---

## 1. Start From Zero

Most AI programs read a question and write an answer in one fast pass. The program uses its stored numbers once per word and never stops to check its work. If it makes a slip on step two, every later step builds on that mistake.

**Test-time compute** changes that habit. Instead of accepting the first draft, the program spends extra computer time during the answer phase. It writes several step-by-step drafts, tests them with an automated pass-fail checker, and picks the best result.

**Self-improvement** goes one step further. The computer records which drafts passed the strict check and updates its stored numbers from those winning traces. Over many rounds, the program builds longer reasoning chains without a human writing every step.

Four physical and logical walls control whether extra thinking time actually helps:

1. **Checker quality:** Automated checks work only when passing the check proves the answer is truly right.
2. **Reachable answers:** Taking more tries helps only when the right answer already appears at least occasionally.
3. **Total compute budget:** Every extra try during deployment multiplies running costs across millions of users.
4. **Slow feedback:** When a single test takes hours, tiny repeated tweaks waste the budget inside a dead end.

---

## 2. Deep First-Principles Analysis

### 2.1 Verifiable-Reward RL for Reasoning Models

- **Why It Is a Problem:** Training a model with human style ratings rewards polite, confident prose even when the logic fails. Humans also cannot grade millions of long step-by-step math or code derivations by hand.
- **What Physically Changes & Why It Works:** Post-training replaces a learned preference scorer with a deterministic pass-fail checker, such as a compiler or math verifier. For each prompt, the system generates a group of candidate drafts and checks every draft against the rule. It increases the probability of drafts that beat the group average while a drift limit keeps output language readable. Because updates track real pass-fail outcomes, the model learns multi-step error checks without training a separate critic network.
- **Hard Limit:** **Incentive or Proxy Gap (`incentive_or_proxy_gap`).** Automated checkers eliminate human style bias on strictly checkable tasks, yet any loophole in the checker reopens the gap. If the checker only looks for a target number anywhere in the text, the model learns formatting shortcuts instead of real reasoning.
- **What Proves It Wrong:** If training reward climbs steadily while scores on a held-out test set with stricter grading rules stall or drop, the loop is gaming checker quirks.
- **Evidence Pin:** `rl-first-principles` — `source-passes/deepseek-r1.md` | SHA-256: `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72`

### 2.2 Repeated Sampling & Test-Time Search Scaling

- **Why It Is a Problem:** One deterministic draft commits early to a single chain of reasoning. If an arithmetic or logic slip happens in line two, the entire final answer fails with no recovery path.
- **What Physically Changes & Why It Works:** Instead of taking one deterministic pass, the serving system draws multiple independent noisy drafts from the same fixed weights. It then picks the most frequent final answer by majority vote or passes candidates to a selector. Random wrong paths scatter across different wrong answers, while valid chains cluster on the same correct answer. On 14 GSM8K problems in the pinned course lab, `Qwen3-0.6B` jumped from 43% single-pass accuracy to 57% at 6 to 8 votes before flattening.
- **Hard Limit:** **Sample Support (`sample_support`).** Repeated sampling surfaces valid solutions that already have nonzero probability inside the model's weights. It cannot manufacture a correct answer that never appears in any sampled path, and voting fails whenever the model repeats the same systematic error.
- **What Proves It Wrong:** If majority-vote success plateaus or drops as sample count grows because errors cluster on one wrong answer, extra sampling without an external checker fails.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/repeated_sampling_coverage.json` | SHA-256: `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200`

### 2.3 Verifier Selection Gaps & Reward Hacking

- **Why It Is a Problem:** Generating a correct answer inside a batch of tries does not guarantee the user receives it. When a weak selector ranks candidates, it routinely hands back a polished wrong answer and discards a valid one.
- **What Physically Changes & Why It Works:** Self-improvement pipelines split work into a generator that proposes many candidates and a separate verifier that scores and selects among them. Splitting creation from checking lets a system capture high generator coverage without retraining weights first. However, learned verifiers only track whatever grading signal trained them. In the pinned course lab, four grading rules scored the exact same 25 math traces at 0%, 64%, 40%, and 44%.
- **Hard Limit:** **Incentive or Proxy Gap (`incentive_or_proxy_gap`).** Any mismatch between a proxy grader and true task correctness gets amplified under selection pressure. When a grader rewards long prose or stray formatting cues, the selector promotes confident filler over short correct answers.
- **What Proves It Wrong:** If swapping a lenient proxy grader for an audited strict rule causes top-ranked outputs to drop sharply in true validity, the selector was tracking surface cues.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json` | SHA-256: `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5`

### 2.4 Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)

- **Why It Is a Problem:** Classic Chinchilla sizing sets training tokens at 20 times the parameter count to minimize training loss alone. That rule ignores the massive serving cost of running the model billions of times or drawing multiple test-time samples per request.
- **What Physically Changes & Why It Works:** Inference-aware scaling jointly optimizes model size `N`, pretraining tokens `D`, and test-time samples `k` under one total compute budget. Packing more training data into a smaller model cuts the math operations needed for every future generated word. Pinned Berkeley EE290 and Sardana et al. runs show quality keeps climbing up to 10,000 tokens per parameter. Across over 100 models on 8 tasks, T2 Scaling Laws confirm that smaller overtrained models beat Chinchilla-sized models when test-time sampling is included.
- **Hard Limit:** **Boundary Constraint (`boundary_constraint`).** Every real deployment operates under a fixed combined budget across training and serving. Oversizing model weights burns the serving budget per token and starves repeated test-time search.
- **What Proves It Wrong:** If total lifetime serving volume is tiny or test-time sampling stays fixed at one pass, standard 20-tokens-per-parameter sizing remains cheaper than heavy overtraining.
- **Evidence Pin:** `berkeley-ee290-scalable-ai-concepts-research` — `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` | SHA-256: `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa`

### 2.5 Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)

- **Why It Is a Problem:** Coding agents already excel at short, single-file software tasks and known GPU setup recipes. Yet when asked to invent a new model from scratch over multi-hour training runs, autonomous research agents stall far below frontier bars.
- **What Physically Changes & Why It Works:** Mini-Frontier-Lab tests agents on 29 long-horizon 8-GPU research tasks (up to 14 hours each) and a 54-hour full-loop chain using `1.5e21` math operations. Agents score near 100% on scoped systems tasks (`mfl14` async RL at 100%, `mfl42` 763B serving at 100%), yet reach the frontier bar at only 3.4% pass@1 overall. After reading noisy logs from a multi-hour run, agents tweak the same failing idea roughly 5 times as often as they pivot to a new hypothesis.
- **Hard Limit:** **Feedback or Delay (`feedback_or_delay`).** When each experimental test consumes hours of GPU time and returns only a noisy aggregate score, brute-force trial-and-error exhausts the budget. Progress requires diagnosing root architectural failures and abandoning dead lines of attack early.
- **What Proves It Wrong:** Suppose an agent cuts its rerun-to-pivot ratio from 5x down to 1x under the same compute budget. If structural discovery scores still stay flat, rerun inertia is not the binding wall.
- **Evidence Pin:** `frontier-signal-atlas` — `sources/mini-frontier-lab-2612.17333v1.md` | SHA-256: `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims (`claims_allowed: false`):** All five subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer verifies meaning and boundaries.
2. **No Universal Self-Improvement Guarantee:** Extra test-time compute fails whenever automated checkers have loopholes, correct answers have zero sample support, or delayed feedback traps agents in local reruns.
3. **Pinned Anchor Repositories Only:** All evidence is restricted to `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, and `frontier-signal-atlas`. No live GPU benchmarks were executed for this brief.
