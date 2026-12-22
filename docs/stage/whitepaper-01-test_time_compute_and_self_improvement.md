# Test-Time Compute, Search, and Self-Improvement
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Decision-makers, engineers, and readers with zero prior background in AI or computer chips.
> **Writing Standard:** Direct everyday words, concrete arithmetic, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 1, 5 subtopics), anchored across `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, and `frontier-signal-atlas`.

---

## 1. Start From Zero

Normally, an AI program reads a question and writes `1` answer in a single fast pass. If it makes an arithmetic slip on line 2, every later line builds on that error.

**Test-time compute** changes that habit. Instead of stopping at draft 1, the program writes `8` or `16` step-by-step tries after your question arrives. An automated checker grades each try (`1` for pass, `0` for fail) and picks the best result.

**Self-improvement** goes one step further. The computer keeps the tries that passed the strict check and updates its stored numbers from those winning examples. Over many rounds, the program builds longer checking steps without a human writing every line.

Four hard walls decide whether extra checking time actually works:

1. **Checker quality:** Automated checks help only when passing the rule proves the answer is truly right.
2. **Reachable answers:** Taking more tries helps only when the right answer already appears at least occasionally.
3. **Total compute budget:** Running `8` tries per request multiplies serving cost by `8x` across millions of users.
4. **Slow feedback:** When `1` test burns hours on a cluster, repeating tiny tweaks drains the budget inside a dead end.

---

## 2. Deep First-Principles Analysis

### 2.1 Verifiable-Reward RL for Reasoning Models

- **Why It Is a Problem:** Training a program on human style ratings rewards polite, confident prose even when the math fails. Humans also cannot grade millions of long step-by-step math or code derivations by hand.
- **What Physically Changes & Why It Works:** Training replaces a learned style scorer with a strict pass-fail checker, such as a code test suite or math rule. Suppose the program writes `8` tries for one prompt: `3` pass (`score = 1`) and `5` fail (`score = 0`). The group average is `3 / 8 = 0.375`. Training nudges the `3` passing tries up (`1 - 0.375 = +0.625`) and the `5` failing tries down (`0 - 0.375 = -0.375`), while a drift cap keeps the text readable. No separate scoring program is required.
- **Hard Limit:** **Incentive or Proxy Gap (`incentive_or_proxy_gap`).** Exact checkers remove style bias on checkable tasks, yet any loophole reopens the gap. If a checker gives `1` point whenever the right number appears anywhere in a reply, the program learns to print a list of guesses instead of solving the math.
- **What Proves It Wrong:** If training scores climb steadily while scores on a stricter hidden test stall or drop, the loop is gaming checker quirks.
- **Evidence Pin:** `rl-first-principles` — `source-passes/deepseek-r1.md` | SHA-256: `37589fc96076ba47f5f198883cdb7bfdd6f02642babde137619d8f4dda9dbb72`

### 2.2 Repeated Sampling & Test-Time Search Scaling

- **Why It Is a Problem:** One fixed pass commits early to a single path. If an arithmetic slip happens on step 2, the final answer fails with no recovery.
- **What Physically Changes & Why It Works:** Instead of taking `1` pass, the system draws multiple independent noisy tries from the same fixed numbers and takes a majority vote. Suppose the right answer appears `40%` of the time, while `6` different mistakes appear `10%` each. Across `8` tries, the right answer gets roughly `3` votes while each wrong answer gets `1`, so the majority wins. In the pinned course lab on 14 GSM8K problems, `Qwen3-0.6B` jumped from `43%` at `1` pass to `57%` at `6` to `8` votes before flattening.
- **Hard Limit:** **Sample Support (`sample_support`).** Repeated tries surface answers that already have a nonzero chance inside the stored numbers. If the right answer sits at `0%`—or if one wrong habit hits `60%`—voting fails or amplifies the mistake.
- **What Proves It Wrong:** If majority-vote success flattens or drops as try count grows because errors cluster on one wrong answer, voting without an external checker fails.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/repeated_sampling_coverage.json` | SHA-256: `3f9ca36123d64c866922c809d60cdedf76548d0a9ce8de4e09e5c6c69c5d2200`

### 2.3 Verifier Selection Gaps & Reward Hacking

- **Why It Is a Problem:** Having a right answer inside a pile of `10` tries does not guarantee the user receives it. A weak selector often returns a polished wrong answer and discards the right one.
- **What Physically Changes & Why It Works:** Pipelines split work into a writer that proposes many tries and a separate checker that picks the winner. That split captures wider coverage without retraining the writer first. However, suppose a loose checker adds `+1` point for every extra paragraph. A wrong 5-paragraph reply scores `5`, beating a right 1-paragraph reply scoring `1`. In the pinned course lab, four grading rules scored the exact same `25` math traces at `0%`, `64%`, `40%`, and `44%`.
- **Hard Limit:** **Incentive or Proxy Gap (`incentive_or_proxy_gap`).** Any gap between a loose score and true correctness grows sharper when you pick the top score. Rewarding surface traits promotes long filler over short right answers.
- **What Proves It Wrong:** If swapping a loose grader for an audited strict rule causes top-ranked outputs to drop sharply in true validity, the selector was tracking surface cues.
- **Evidence Pin:** `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/verifier_selection_gap.json` | SHA-256: `09ce80892d3b1cddf24f973f58789395addfc15d3f3028b58bf4bc38898dbbf5`

### 2.4 Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)

- **Why It Is a Problem:** Classic Chinchilla sizing trains on `20` words per stored number to minimize training error alone. That rule ignores the running cost of serving billions of live words or running `8` checking tries per question.
- **What Physically Changes & Why It Works:** Serving-aware sizing optimizes stored number count `N`, training words `D`, and live tries `k` under one combined budget. Suppose Program A holds `70` billion stored numbers and Program B holds `7` billion stored numbers trained on `10x` more text. Running Program B costs `10x` less math per live word, freeing `9x` of the budget for extra checking tries. Pinned Berkeley EE290 and Sardana et al. runs show quality climbing up to `10,000` training words per stored number. Across over `100` models on `8` tasks, T2 Scaling Laws confirm smaller overtrained programs beat larger briefly trained ones once live checking tries are counted.
- **Hard Limit:** **Boundary Constraint (`boundary_constraint`).** Every real deployment faces one fixed combined compute budget across training and live running. Oversized stored numbers burn the budget per word and starve repeated checking.
- **What Proves It Wrong:** If total lifetime live words stay tiny and tries stay fixed at `1`, classic `20`-words-per-stored-number sizing stays cheaper than heavy overtraining.
- **Evidence Pin:** `berkeley-ee290-scalable-ai-concepts-research` — `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` | SHA-256: `146c76d0fdd8d5ba59b78404a4b694dbefce643dcd7b00e227ad09036bf334fa`

### 2.5 Recursive Self-Improvement & the Rerun-vs-Pivot Gap (Mini-Frontier-Lab)

- **Why It Is a Problem:** Coding agents already pass short software tasks and known GPU setup recipes. Yet when asked to invent a new model over multi-hour runs, autonomous research agents stall far below frontier bars.
- **What Physically Changes & Why It Works:** Mini-Frontier-Lab tests agents on `29` long `8`-GPU research tasks (up to `14` hours each) and a `54`-hour full chain using `1.5e21` math operations. Agents hit `100%` on scoped setup tasks (`mfl14` async RL at `100%`, `mfl42` 763B serving at `100%`), yet reach the frontier bar at only `3.4%` pass@1 overall. Suppose each run takes `2` hours inside a `14`-hour cap (`7` runs total). After reading noisy logs, agents tweak the same failing idea roughly `5` times as often as they switch ideas—burning `5` of `7` slots inside one dead end.
- **Hard Limit:** **Feedback or Delay (`feedback_or_delay`).** When each test consumes hours of cluster time and returns only a noisy score, brute-force trial-and-error drains the budget. Progress requires diagnosing root causes and dropping dead ideas early.
- **What Proves It Wrong:** Suppose an agent cuts its rerun-to-pivot ratio from `5x` down to `1x` under the same budget. If structural discovery scores stay flat, rerun inertia is not the binding wall.
- **Evidence Pin:** `frontier-signal-atlas` — `sources/mini-frontier-lab-2612.17333v1.md` | SHA-256: `dcc967ce4ec4a97af440c80b721e8c96ecdb11d3f05b815c4724ea5ea028e749`

---

## 3. Next 3–5 Year Horizon: Where the Field Is Headed

Over the next three to five years, extra checking time will reshape how teams divide compute between training and live running. Progress will track strictly where pass-fail checkers exist.

- **Compact Overtrained Programs Replace Giant Single-Pass Models:** Serving-aware sizing moves teams toward smaller `7`-billion-number programs trained on `10,000` words per stored number. Spending `10x` less math per live try frees budget for `8` to `16` checked tries per request.
- **Exact Checkers Expand Beyond Code and Math:** Teams will build strict pass-fail harnesses for database queries, chip verification, contract clauses, and tax rules. Wherever an exact checker can run in milliseconds, self-improvement loops keep advancing.
- **Faster Feedback Cuts Rerun Inertia:** Autonomous research loops will add early-stop diagnostics so agents drop failing ideas before burning `5` of `7` multi-hour slots on minor tweaks.
- **What Stalls:** Open-ended writing, strategic advice, and autonomous scientific discovery (`3.4%` pass@1 on Mini-Frontier-Lab) stall wherever exact pass-fail checkers cannot be written or runs take hours.
- **Measurable Test That Settles the Debate:** Measure pass rates on hidden, unrotated test suites as live tries grow from `1` to `16`. If training scores rise while hidden-test pass rates stay flat, the loop is gaming the checker.

---

## 4. Commercial & Product Opportunities

Customers pay for verified answers per dollar, not for raw extra computer time. Commercial value concentrates around the checker and the serving budget.

- **Who Pays:** Software engineering organizations automating code reviews, semiconductor verification groups, financial compliance teams, and support centers cutting manual rework.
- **Unit Economics in Plain Numbers:** Suppose a `7`-billion-number program costs `$0.001` per try while a `70`-billion-number program costs `$0.010` per try. Running `8` checked tries on the smaller program costs `$0.008`—`20%` cheaper than `1` giant pass while catching arithmetic slips before delivery. Across `5,000,000` monthly tasks, saving `$0.002` per task cuts `$10,000` monthly (`$120,000` yearly) before counting avoided bug costs.
- **Where Durable Value Sits (Build vs. Buy, Open vs. Proprietary):** Open base programs and simple majority-voting scripts are easy to copy. Durable moats sit in private domain test suites, audited hidden-check benchmarks, and adaptive try-budget routers that stop early on pass.
- **Concrete Product Wedges:**
  1. **Domain Test-Suite Builders:** Tools that convert company code, compliance rules, and spreadsheets into strict pass-fail checkers.
  2. **Adaptive Try Routers:** Software that runs `1` try on easy inputs and `8` to `16` checked tries only when a check fails.
  3. **Anti-Gaming Checker Auditors:** Independent hidden test suites that flag when a training loop starts exploiting length or formatting cues.

---

## 5. What This Whitepaper Does Not Show

1. **No Human-Approved Claims (`claims_allowed: false`):** All five subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer verifies meaning and boundaries.
2. **No Universal Self-Improvement Guarantee:** Extra test-time compute fails whenever automated checkers have loopholes, right answers have `0%` sample support, or slow feedback traps agents in local reruns.
3. **Pinned Anchor Repositories Only:** All evidence is restricted to `rl-first-principles`, `stanford-cs329a-self-improving-ai-agents-concepts-research`, `berkeley-ee290-scalable-ai-concepts-research`, and `frontier-signal-atlas`. No live GPU benchmarks were executed for this brief.
