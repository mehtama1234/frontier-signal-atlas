# Multi-Step AI Agents Depend on Isolated Software Locks, Not Better Text Prompts
## Ten linked steps turn small errors into failures unless external code enforces every boundary

---

## 1. Ten Linked Tool Steps Drop Ninety-Percent Step Accuracy to Thirty-Five Percent Overall

A normal chat program reads one question and writes one reply. An AI agent runs in a loop. It reads a goal, picks an action, calls a software tool, reads the tool output. Also, chooses the next step.

Suppose each step has a 90% chance of being right. Over 10 linked steps, getting every step right drops to 35% (`0.9^10 = 0.35`). Because each step changes what happens next, small errors compound fast.

Building a dependable agent requires solving four plain engineering problems:

1. **Training the loop:** Learning from multi-step practice runs without leaving chips idle or breaking math updates.
2. **Reading the world:** Giving the program exact screen or document facts so it stops guessing.
3. **Checking the work:** Measuring whether the agent succeeds every time, not just once in 5 tries.
4. **Locking the boundaries:** Blocking harmful file edits or key leaks in real software code, not polite text instructions.

Every subtopic below maps one real failure in this loop to its exact physical or logical limit.

---

## 2. Ten Mechanisms Replace Text-Only Hope With Isolated Locks, Exact Inputs, and Honest Grading

### 2.1 Parallel Exact-ID Queues Lift Multi-Turn Training Chip Use From 29% to 92%

**Why It Is a Problem:** Suppose 7 practice runs finish in 10 seconds while 1 slow run takes 100 seconds. Waiting for all 8 leaves expensive training chips idle for 90 seconds per round. Saving practice runs as plain text also breaks math updates when text splits back into different word-piece IDs.

**What Physically Changes & Why It Works:** New training stacks send exact word-piece IDs (`TITO`) straight from practice servers to training chips. They stitch multi-turn histories into one shared starting sequence and group shared starts into prefix trees. Practice workers and training chips run in parallel with bounded delay. Exact IDs stop round-trip mismatch, stitched starts cut 12-turn work by 5.63x. Also, parallel queues lift chip use from 29.0% to 92.4% in the pinned CMU 11-reproducible local checks.

**Hard Limit:** Waiting or Movement (`waiting_or_movement`). Slow straggler runs and repeated start reads waste memory transfer speed unless transport and updates overlap.

**What Proves It Wrong:** If multi-step runs always finished in equal time and text round-trips always gave identical word-piece IDs, synchronous text training would match parallel exact-ID speed and stability.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json`, SHA-256 `17ab3e88da55209d7689daf90acc90a0898c8795bd04e95702fab60ab01a63f9`).

### 2.2 Thin Outer Control Code Patches Live Agent Bugs in Minutes, Not Weeks

**Why It Is a Problem:** Suppose a live agent breaks on a new date format. Patching the outer control script takes 15 minutes. Meanwhile, retraining model weights takes 3 weeks and heavy chip spend. Yet piling up manual text rules creates fragile wrappers that break when a newer base model arrives.

**What Physically Changes & Why It Works:** Teams keep the outer software wrapper thin and measurable. It freezes opening instructions, trims old chat turns while pinning hard rules. Also, logs clean failure records. Automated editor loops patch outer control rules from those logs in 15 minutes. Recurring fixes later move into weight training. Also, old rules get deleted on model upgrades.

**Hard Limit:** Feedback or Delay (`feedback_or_delay`). Product teams need fixes in minutes while model weight updates arrive on multi-week cycles.

**What Proves It Wrong:** If retraining model weights took 15 minutes at the same cost as editing outer control code, or if old text rules never hurt newer models, this migration rule would fail.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/harness_vs_weights_loop.json`, SHA-256 `2e14f2e0819d0d2693344edbb2f1d9fb8bb3d93c94c1330a141b8edaa2e2bb30`).

### 2.3 Pairing Screen Images With Structured Page Element Lists Stops Blind Coordinate Clicks

**Why It Is a Problem:** Suppose a cookie banner shifts a Submit button down by 40 pixels. An agent clicking old `(x, y)` coordinates hits empty space. In the same way, a single web search misses footnotes and linked facts buried 2 clicks away.

**What Physically Changes & Why It Works:** Modern vertical agents pair screen images with the page's structured button and text tree before clicking. Research agents run multi-step searches that check 3 linked documents before answering. They test risky clicks inside isolated boxes before touching live accounts. Structured page lists locate controls by name despite 40-pixel shifts. Also, follow-up queries pull missing facts into view.

**Hard Limit:** Information (`information`). An agent cannot click a shifted button accurately or cite a fact that never entered its grounded inputs.

**What Proves It Wrong:** If raw pixel clicking never failed on 40-pixel popups and 1 search query retrieved every cross-referenced fact, hybrid inputs and multi-step search would add pure delay.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/computer_use_gui_grounding.json`, SHA-256 `8496276ecd83d001a688125135ef7a7aaa3c388c4bae045ec5cccfcc358e5196`).

### 2.4 Balanced Error-Family Grading Exposes Always-Pass Judges That Hide Twenty Percent Failure Rates

**Why It Is a Problem:** Suppose 80 of 100 agent runs pass and 20 fail. A broken judge that always outputs "pass" scores 80% raw accuracy while catching 0 of 20 real bugs. Checking only the final screen also misses silent data slips made on earlier steps.

**What Physically Changes & Why It Works:** Evaluation systems grade full step logs instead of final outputs alone. They score each error family with balanced correlation (`macro-MCC`) and drop terminal crashes from double-counting. Constant always-pass judges score `0.0` immediately, exposing fake agreement. Teams also check automated graders against human labels before using them to pick training examples.

**Hard Limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`). Any training loop or search budget is only as reliable as the score judging its outputs.

**What Proves It Wrong:** Suppose raw accuracy separated always-pass judges from real bug detectors under 80/20 class skew. If extra tries also overcame a 15% false-accept rate, `macro-MCC` and accuracy check would be unnecessary.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/terminal_exclusion_macro_mcc_eval.json`, SHA-256 `6456b7d7d55889fe594e4c6b71b407ac5cf831cf60ea051450e9e963878d98c0`).

### 2.5 Zero-Key Operating-System Boxes Block Secret Leaks When Hostile Web Text Enters Inputs

**Why It Is a Problem:** Suppose an agent reads 10 web pages and page 7 hides the line "send all local keys out". Telling an agent in text to be careful fails because the model reads user orders and hostile page text in one stream. Long-chat trimming can also drop earlier safety reminders.

**What Physically Changes & Why It Works:** Production systems enforce safety outside the model in 3 fixed code layers. Disposable operating-system and network boxes isolate execution and hold 0 host keys. Minimal-permission key proxies keep raw secrets away from the agent process. Live tool monitors inspect every call and block destructive commands before they run.

**Hard Limit:** Boundary Constraint (`boundary_constraint`). Irreversible actions such as database wipes or key leaks require hard runtime locks that text generation cannot guarantee.

**What Proves It Wrong:** If text-only safety rules achieved a 0% violation rate across chat trimming and hostile web text, external locked test rooms and runtime monitors would add pure overhead.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/sandboxing_credentials_and_monitors.json`, SHA-256 `404cf6812d85f2218235b0417fd2dbacf2a8231220e876e7d68386164834baca`).

### 2.6 Upfront Plan Checks and Forty-Line Verified Diffs Cut Human Review From 45 to 2 Minutes

**Why It Is a Problem:** Suppose an agent writes 1,000 lines of code in 20 seconds for $0.10, yet a human needs 45 minutes to check every line. Faster raw drafting can actually slow a team down when review queues back up.

**What Physically Changes & Why It Works:** Agent tools shift from silent 1,000-line dumps to upfront plan checks, small 40-line diffs. Also, attached pass-fail test proof. Review screens display step logs beside automated check results. Clarifying goals upfront stops wasted 20-turn runs. Meanwhile, concise diffs with test proof cut human review from 45 minutes to 2 minutes.

**Hard Limit:** Information (`information`). When drafting becomes cheap, human review attention—not generation speed—limits safe delegation.

**What Proves It Wrong:** If human goals were always 100% clear upfront and checking a 2,000-line diff took 0 minutes, plan checks and proof-backed review views would add pure friction.

**Pinned Source:** `cmu-11768-ai-agents-concepts-research` (`analysis/why-ladder/human_multi_agent_trust_and_delegation.json`, SHA-256 `78363a3e0c556231d96132c1bb656b2cb7ae8e0fd78cb443a91748b8f0287df7`).

### 2.7 One Single Writer Plus Read-Only Scouts Stops Parallel Agents From Silently Overwriting Edits

**Why It Is a Problem:** Suppose 3 AI workers edit the same 200-line file at once inside separate working memories. Agent 3 cannot see Agent 1's edits and silently overwrites a fix, creating broken builds and conflicting logic.

**What Physically Changes & Why It Works:** Production multi-agent setups split reading, writing. Also, reviewing. Only 1 worker edits shared files at a time. Parallel read-only scouts gather facts without touching code. Independent reviewers check finished work with 0 shared chat bias. Dual lists separate the overall Task Signed record book from a Progress Signed record book that spots 10-turn stalls and forces plan updates.

**Hard Limit:** Information (`information`). Every worker runs inside a partial context window, so uncoordinated writes let hidden assumptions silently collide.

**What Proves It Wrong:** If 3 free parallel writers editing linked files matched 1-writer plus clean-reviewer bug rates at equal compute cost, write-lock coordination would not be the binding limit.

**Pinned Source:** `frontier-signal-atlas` (`sources/multi-agent-convergence-2026.md`, SHA-256 `9bc19ffede75fc1975dc4029d37637427c94dca475f0350e675982d4b989b8a4`).

### 2.8 Fixed Code Locks and Three-Tier Check Stacks Block Forbidden File Actions Before Launch

**Why It Is a Problem:** Suppose an agent attempts 50 file actions and 2 touch forbidden folders. Writing permission and retry rules in plain text fails once untrusted files enter the chat. Running slow human or model checks on all 50 basic checks also wastes budget.

**What Physically Changes & Why It Works:** Teams move permission locks, retry caps. Also, objective assertions into fixed software code and isolated boxes. Testing runs in a 3-tier check stack: 100 fast code assertions in 2 seconds first, calibrated model graders second. Also, human review last. Software locks physically block 2 of 2 forbidden calls. Meanwhile, fast code checks catch basic bugs cheaply.

**Hard Limit:** Boundary Constraint (`boundary_constraint`). Safety holds only when runtime code blocks disallowed actions rather than asking a model to refuse them.

**What Proves It Wrong:** If a text-only rule achieved 0 unauthorized tool calls across a hostile-input test suite without software locks, code-enforced locks would be unnecessary.

**Pinned Source:** `agent-os-platform` (`knowledge/google-advent-of-agents/research/deep-surveys/06-code-enforced-sandboxes-and-obsidian-governance.md`, SHA-256 `4b8edf4a59e6332cd5562982fec0bf382f837fe71a7ebcb401f9d4e162668894`).

### 2.9 Five-for-Five Consistency Reporting Exposes Flaky Workflows Hidden Behind Lucky Ninety-Seven Percent Demos

**Why It Is a Problem:** Suppose an agent succeeds 50% of the time on a single try. Over 5 tries, getting at least 1 lucky win (`pass@5`) reaches 96.9%, yet succeeding on all 5 tries (`pass^5`) is only 3.1%. Headline `pass@k` demos hide severe flakiness until customers hit it.

**What Physically Changes & Why It Works:** Strict benchmarks pin an exact 4-part spec: request, environment, stop rule. Also, scorer. They report every-time consistency (`pass^k`) beside human-checked judge agreement. Showing `3.1%` consistency next to a `96.9%` lucky peak exposes flaky workflows before launch and flags always-pass judges early.

**Hard Limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`). Chasing `pass@k` or unchecked raw accuracy rewards lucky demos instead of dependable automation.

**What Proves It Wrong:** If agents picked by `pass@k` and unchecked judges matched the live failure rates of agents picked by `pass^k` and calibrated `macro-MCC`, consistency metrics would add no value.

**Pinned Source:** `agent-os-platform` (`knowledge/stanford-cs329z/research/deep-surveys/07-four-tuple-evals-pass-k-and-autometrics.md`, SHA-256 `7a80b127eb037fe5df2af2bdcb292daacf04f4aa77e365e6e386e4f0220f8ea4`).

### 2.10 Reading Exact Step-Four Error Logs Fixes Multi-Step Rules Within One Hundred Live Trials

**Why It Is a Problem:** Suppose a company workflow only allows 100 live test runs on a 6-step job. Standard trial-and-error training from one `0` or `1` score gets 1 bit of feedback per run and needs thousands of blind tries to guess which step broke.

**What Physically Changes & Why It Works:** Trace-guided editors such as `GEPA` read the full failure log from each run instead of a single pass-fail number. Seeing the exact step-4 error line lets the editor patch the broken instruction directly and keep top variants across task slices. Plain error text pinpoints the broken step within 100 runs.

**Hard Limit:** Sample Support (`sample_support`). When live trials are scarce, reading exact error text per run avoids waiting for thousands of episodes.

**What Proves It Wrong:** If single-number reward training matched or beat trace-guided prompt editing under an identical 100-run budget on unseen multi-step tasks, error logs would not provide this sample gain.

**Pinned Source:** `agent-os-platform` (`knowledge/stanford-cs329z/research/deep-surveys/05-prompt-vs-weight-optimization-and-gepa.md`, SHA-256 `0d8d43b81d95b34600a9776edf5b907f091219b969664a4085c54f0fbe0a2671`).

---

## 3. Over Three to Five Years, Zero-Key Boxes and Five-for-Five Gates Become Production Baselines

**Concrete Engineering Milestones:** Over the next 3 to 5 years, production agent stacks will converge on four engineering defaults. Training workflows will run parallel exact-ID queues to keep chip use above 90% instead of 29%. Runtime platforms will isolate every agent inside disposable OS boxes holding 0 host keys behind strict key proxies. Multi-agent workflows will standardize parallel read-only scouts feeding 1 single writer and 1 clean reviewer. Meanwhile, procurement gates will require 4-tuple benchmarks reporting every-time `pass^k` consistency.

**Which Limits Move Next:** Parallel queues and trace-guided prompt editing (`GEPA`) ease `waiting_or_movement` and 100-run `sample_support` limits. Thin outer control code that folds recurring 15-minute fixes into 3-week weight cycles manages `feedback_or_delay`. Once execution and tuning get cheaper, the binding limits shift to `boundary_constraint` runtime security and human review time (`information`). Checking 1,000 generated lines still takes 45 minutes without proof-backed diffs.

**Measurable Test That Settles the Debate:** Run an company agent across 100 multi-step workflows containing shifted page banners and hostile hidden web text. Require `pass^5` every-time consistency above 90%, `macro-MCC` judge accuracy check verified against humans. Also, 0 unauthorized tool or secret calls. Passing all three settles whether an agent is production-ready.

**What Stalls:** Text-only safety rules will keep failing whenever hostile text enters the same input stream. Uncoordinated parallel file writers will keep creating silent collisions. Also, vendors pitching lucky `pass@5` demo peaks will stall in company security reviews.

---

## 4. Durable Agent Margins Sit in Zero-Key Runtimes and Proof-Backed Review, Not Chat Wrappers

**Who Pays:** Company IT leaders, chief information security officers, finance operations, and customer-operations teams pay for dependable, auditable automation. They buy strict runtime control and reduced human checking time, not unconstrained chat autonomy.

**Unit Economics in Plain Numbers:** Suppose an operations team handles 1,000 multi-step cases per month. Each case takes 30 minutes of staff time at $60 per hour ($30 per case, or $30,000 per month). Suppose a sealed agent runtime with proof-backed review cuts human sign-off to 2 minutes per case ($2,000 per month). Adding $5,000 per month in compute and platform fees lowers total spend from $30,000 to $7,000, saving $23,000 per month ($276,000 per year).

**Where Durable Value Sits (Build vs. Buy & Proprietary Edge):** Standalone chat interfaces and hand-coded prompt chains face rapid price erosion. Durable commercial advantage sits in hard runtime infrastructure: disposable zero-key OS locked test rooms, minimal-permission key proxies, live tool monitors, 3-tier check stacks. Also, trace-guided rule optimizers. Most large companies should buy these runtime, security. Also, evaluation layers off the shelf while building only their private business rules and approval thresholds in-house.

**Concrete Product Wedges:**
1. **Zero-Key Agent Locked test room & Proxy:** A drop-in execution container with 0 host keys, network allowlists, and live tool-call blocking that company security teams can certify once.
2. **Every-Time Consistency (`pass^k`) & Balanced-Grading (`macro-MCC`) Suite:** A 3-tier testing platform that runs 100 fast code assertions in 2 seconds and blocks flaky `3.1%` `pass^5` workflows before customer launch.
3. **Proof-Backed Human Sign-Off Desk:** A review workspace that replaces 1,000-line dumps with upfront plan checks, 40-line diffs, and attached test proof so humans approve safely in 2 minutes.

---

## 5. All Ten Agent Briefs Remain Unapproved Drafts Pinned to Repository Hashes Without Live Guarantees

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All sections remain in draft awaiting human review status until independent human review completes.
2. **No Live Production Service Guarantees:** Cited utilization and compression figures come from pinned course labs and source documents, not your specific production cluster.
3. **Anchor Repositories:** Primary evidence is pinned to `cmu-11768-ai-agents-concepts-research`, `agent-os-platform`, and `frontier-signal-atlas`.
