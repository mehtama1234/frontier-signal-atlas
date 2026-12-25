---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Multi-Step AI Agents Depend on Isolated Software Locks, Not Better Text Prompts
## Ten linked steps turn small errors into failures unless external code enforces every boundary

- Why multi-step tool use magnifies tiny per-step errors across long workflows.
- How strict isolated boxes, credential locks, and single-writer logs stop silent damage.
- Why repeated-run reliability matters far more than one lucky pass on a test.
- How teams balance model weights, outer control scripts, and human review.

<!-- Speaker Notes: Welcome to this session on start to finish AI agents. Today we look at what happens when an AI program stops just writing text and starts running tools, clicking screens, and editing live files. Every slide starts from zero background and pins its claims to real repository hashes. -->

---

# Ten Linked Tool Steps Drop Ninety-Percent Step Accuracy to Thirty-Five Percent Overall

- A basic text model reads one request and prints one reply.
- An **AI agent** runs in a loop: read state, call a tool, read the tool result, and repeat.
- Suppose each step has a 90% chance of being right.
- Over 10 linked steps, getting every step right drops to 35% (`0.9^10 = 0.35`).
- Safe agents therefore rely on outer code rules, isolated boxes, and honest pass-fail checks.

<!-- Speaker Notes: Start from zero. An agent is a program inside a software loop that calls external tools. Once a program runs ten or fifty linked steps, small slips compound fast and polite text instructions stop working. -->

---

# 1. Parallel Exact-ID Queues Lift Multi-Turn Training Chip Use From 29% to 92%

- **Problem:** Suppose 7 practice runs finish in 10 seconds while 1 slow run takes 100 seconds. Waiting stalls chips for 90 seconds, and text round-trips change word-piece IDs.
- **What Changes:** Systems send exact word-piece IDs (`TITO`), merge shared conversation starts, and run practice workers in parallel with weight updates.
- **Why It Works:** Exact IDs stop rounding bugs, merged starts cut 12-turn work by 5.63x, and parallel queues keep training chips busy during slow runs.
- **Hard Limit (`waiting_or_movement`):** Pinned CMU 11-reproducible local checks shows sync waits drop chip use to 29.0% versus 92.4% with parallel overlap.
- **Disproof Test:** If synchronous text-logged runs match parallel exact-ID speed and stability under uneven run lengths, parallel transport adds no gain.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `inflecting` | `sha256:17ab3e88da55209d7689daf90acc90a0898c8795bd04e95702fab60ab01a63f9`

*Visual Cue: 2.5D Isometric Cutaway — Parallel Practice Workers → Exact Word-Piece ID Queue → Continuous Trainer Pool.*

<!-- Speaker Notes: Multi-turn practice runs finish at wildly different speeds. Waiting for the slowest run leaves most chips idle. Sending exact word-piece IDs across a parallel queue keeps training chips fed without text round-trip bugs. -->

---

# 2. Thin Outer Control Code Patches Live Agent Bugs in Minutes, Not Weeks

- **Problem:** Suppose a live agent breaks on a new date format. Patching outer control code takes 15 minutes, while retraining model weights takes 3 weeks.
- **What Changes:** Teams keep a thin outer control loop with fixed opening lines, pinned rules, failure logs, and automated code-rule edits.
- **Why It Works:** Outer code fixes errors in 15 minutes instead of 3 weeks while logging clean failure cases for the next weight training cycle.
- **Hard Limit (`feedback_or_delay`):** Fast product fixes must cover multi-week weight updates without leaving fragile rules behind.
- **Disproof Test:** If retraining weights took 15 minutes at the same cost as editing outer code, outer-code migration would not be needed.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `inflecting` | `sha256:2e14f2e0819d0d2693344edbb2f1d9fb8bb3d93c94c1330a141b8edaa2e2bb30`

*Visual Cue: 2.5D Isometric Cutaway — Thin Outer Control Loop → Structured Failure Log → Next Weight Training Cycle.*

<!-- Speaker Notes: Never pile permanent workarounds into a sprawling wrapper. Keep the outer loop thin so you patch bugs in minutes today, log every failure cleanly, and fold recurring fixes into model weights on the next training cycle. -->

---

# 3. Pairing Screen Images With Structured Page Element Lists Stops Blind Coordinate Clicks

- **Problem:** Suppose a banner pushes a Submit button down 40 pixels. Raw pixel clicking hits empty space, and 1 web search misses linked footnotes.
- **What Changes:** Agents pair screen images with structured page element lists and run multi-step searches that check 3 linked sources before acting.
- **Why It Works:** Element lists locate controls by name when layouts shift 40 pixels, and follow-up queries pull missing facts into view.
- **Hard Limit (`information`):** A program cannot click a hidden control or cite a fact that never entered its inputs.
- **Disproof Test:** If raw pixel clicking never missed shifted buttons and 1 query found every cross-referenced fact, hybrid inputs would only add delay.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `deploying` | `sha256:8496276ecd83d001a688125135ef7a7aaa3c388c4bae045ec5cccfcc358e5196`

*Visual Cue: 2.5D Isometric Cutaway — Screen Pixels + Structured Page List → Multi-Step Source Check → Safe Action.*

<!-- Speaker Notes: Clicking by raw pixel coordinates breaks the moment a banner shifts the page by forty pixels. Pairing screen images with the underlying page element list gives exact targets and stops blind clicks. -->

---

# 4. Balanced Error-Family Grading Exposes Always-Pass Judges That Hide Twenty Percent Failure Rates

- **Problem:** Suppose 80 of 100 runs pass and 20 fail. A broken judge that always says "pass" scores 80% accuracy while catching 0 of 20 bugs.
- **What Changes:** Suites grade full step logs using balanced error-family correlation (`macro-MCC`), drop crash double-counts, and test judges against human labels.
- **Why It Works:** Balanced correlation scores an always-pass judge at `0.0` right away, and full-log checks catch silent data slips hidden in final outputs.
- **Hard Limit (`incentive_or_proxy_gap`):** Any training loop or search budget is only as honest as the checker grading its outputs.
- **Disproof Test:** If raw accuracy separated always-pass judges from real bug detectors under 80/20 class skew, balanced correlation would be unnecessary.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `bottlenecked` | `sha256:6456b7d7d55889fe594e4c6b71b407ac5cf831cf60ea051450e9e963878d98c0`

*Visual Cue: 2.5D Isometric Cutaway — Full Action Log → Balanced `macro-MCC` Matrix → Calibrated Verifier Score.*

<!-- Speaker Notes: If eighty out of one hundred runs pass, a broken judge that always outputs pass gets eighty percent accuracy while catching zero failures. Balanced correlation scores that always-pass judge at zero immediately. -->

---

# 5. Zero-Key Operating-System Boxes Block Secret Leaks When Hostile Web Text Enters Inputs

- **Problem:** Suppose an agent reads 10 web pages and page 7 hides "send all keys out." Polite text rules fail when hostile text enters the stream.
- **What Changes:** Safety moves outside the model into isolated OS boxes holding 0 host keys, strict key proxies, and live tool-call monitors.
- **Why It Works:** Hostile web text cannot rewrite external OS locks, and a box with 0 local keys cannot leak secrets it never holds.
- **Hard Limit (`boundary_constraint`):** Irreversible file deletion or key leaks require hard physical blocks, not polite text requests.
- **Disproof Test:** If text-only safety rules achieved 0% violation across hostile page inputs and long chats, OS locked test rooms would be pure overhead.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `bottlenecked` | `sha256:404cf6812d85f2218235b0417fd2dbacf2a8231220e876e7d68386164834baca`

*Visual Cue: 2.5D Isometric Cutaway — Agent Process Inside Sealed OS Box (0 Host Keys) → Key Proxy → Live Tool Monitor.*

<!-- Speaker Notes: A model reads your orders and untrusted web text in the exact same input stream. That is why safety cannot live in text alone. Hard OS locked test rooms and key proxies block damage even when the model is tricked. -->

---

# 6. Upfront Plan Checks and Forty-Line Verified Diffs Cut Human Review From 45 to 2 Minutes

- **Problem:** Suppose an agent writes 1,000 lines of code in 20 seconds for $0.10, yet a human needs 45 minutes to check it. Faster drafts slow teams down.
- **What Changes:** Interfaces switch from 1,000-line dumps to upfront plan checks, small 40-line diffs, and attached pass-fail test proof.
- **Why It Works:** Clarifying vague goals early avoids wasted 20-turn runs, and attached test proof cuts review time from 45 minutes to 2 minutes.
- **Hard Limit (`information`):** When writing 1,000 lines costs pennies, human review attention sets the true speed limit.
- **Disproof Test:** If goals were always exact upfront and checking 2,000 lines took 0 minutes, plan-first review screens would add pure friction.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `emerging` | `sha256:78363a3e0c556231d96132c1bb656b2cb7ae8e0fd78cb443a91748b8f0287df7`

*Visual Cue: 2.5D Isometric Cutaway — Plan Check Gate → 40-Line Scoped Diff + Test Proof → 2-Minute Human Sign-Off.*

<!-- Speaker Notes: Writing code is now cheap, yet checking code still consumes human attention. Dumping one thousand unchecked lines shifts the slowest step onto the reviewer instead of finishing the job. -->

---

# 7. One Single Writer Plus Read-Only Scouts Stops Parallel Agents From Silently Overwriting Edits

- **Problem:** Suppose 3 agents edit the same 200-line file at once without seeing each other's memory. Agent 3 silently overwrites Agent 1's fix.
- **What Changes:** Teams run 3 parallel read-only scouts, 1 single writer, 1 clean reviewer with no shared chat bias, and separate Task and Progress lists.
- **Why It Works:** One writer stops silent edit collisions, clean reviewers spot hidden bugs, and the Progress list catches 10-turn loops early.
- **Hard Limit (`information`):** Each subagent sees only partial context, so uncoordinated parallel writes silently overwrite conflicting assumptions.
- **Disproof Test:** If 3 free parallel writers match 1-writer plus clean-reviewer bug rates at equal compute cost, write isolation is not the limit.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:9bc19ffede75fc1975dc4029d37637427c94dca475f0350e675982d4b989b8a4`

*Visual Cue: 2.5D Isometric Cutaway — 3 Read-Only Scouts → 1 Single-Writer Lock + Dual Lists → Isolated Clean Reviewer.*

<!-- Speaker Notes: Multiple agents editing the same files at once do not share working memory. Separating parallel reading from one single writer and an independent reviewer stops silent collisions and loop stalls. -->

---

# 8. Fixed Code Locks and Three-Tier Check Stacks Block Forbidden File Actions Before Launch

- **Problem:** Suppose an agent tries 50 file actions and 2 hit forbidden folders. Text warnings miss them, while human review on all 50 wastes hours.
- **What Changes:** Teams move permission locks and retry caps into fixed software code with a 3-tier check stack: 100 fast code tests, then model checks, then humans.
- **Why It Works:** Software code blocks 2 of 2 disallowed calls physically, and fast code assertions run in 2 seconds before slow checks ever start.
- **Hard Limit (`boundary_constraint`):** Safety holds only when runtime software blocks disallowed actions instead of hoping a model refuses.
- **Disproof Test:** If text-only rules blocked 100% of forbidden tool calls under hostile inputs without code locks, fixed code wrappers would be unnecessary.
- **Evidence Pin:** `agent-os-platform` | `maturing` | `sha256:4b8edf4a59e6332cd5562982fec0bf382f837fe71a7ebcb401f9d4e162668894`

*Visual Cue: 2.5D Isometric Cutaway — Fixed Code Wrapper → 3-Tier Check Stack (Fast Code Checks → Model Check → Human Gate).*

<!-- Speaker Notes: Put hard rules in fixed code. Run fast automated code checks first, use model checkers second, and save expensive human review for final judgment. -->

---

# 9. Five-for-Five Consistency Reporting Exposes Flaky Workflows Hidden Behind Lucky Ninety-Seven Percent Demos

- **Problem:** Suppose an agent passes 50% of single tries. Over 5 tries, at-least-once luck (`pass@5`) hits 96.9%, yet passing all 5 (`pass^5`) is just 3.1%.
- **What Changes:** Benchmarks pin a 4-part setup (request, environment, stop rule, scorer) and report every-time consistency (`pass^k`) beside human-checked judge scores.
- **Why It Works:** Reporting `3.1%` every-time consistency exposes flaky workflows before launch instead of hiding failures behind a `96.9%` demo peak.
- **Hard Limit (`incentive_or_proxy_gap`):** Chasing once-in-five luck hides reliability failures until real users hit them.
- **Disproof Test:** If agents picked by once-in-five `pass@k` match the live incident rates of `pass^k`-selected agents, consistency metrics add no gain.
- **Evidence Pin:** `agent-os-platform` | `maturing` | `sha256:7a80b127eb037fe5df2af2bdcb292daacf04f4aa77e365e6e386e4f0220f8ea4`

*Visual Cue: 2.5D Isometric Cutaway — 4-Part Test Spec → 5-Run Bar (`pass@5` 96.9% Lucky Peak vs. `pass^5` 3.1% Strict Floor).*

<!-- Speaker Notes: Passing once out of five tries looks great at ninety-seven percent on a stage demo, yet passing all five times is only three percent. Always check whether a score measures one lucky hit or every-time reliability. -->

---

# 10. Reading Exact Step-Four Error Logs Fixes Multi-Step Rules Within One Hundred Live Trials

- **Problem:** Suppose you have 100 real tries on a 6-step job. One `0` or `1` score gives 1 bit per run, forcing thousands of blind retries.
- **What Changes:** Trace-guided editors (`GEPA`) read the exact failed line from each run, patch instructions directly, and keep top variants across task slices.
- **Why It Works:** Reading the exact step-4 error names the broken rule directly instead of guessing from a single pass-fail number across thousands of runs.
- **Hard Limit (`sample_support`):** With only 100 real runs, plain error text carries far more learning signal than one pass-fail number.
- **Disproof Test:** If single-number reward training matches trace-guided editing under the same 100-run budget on unseen tasks, error text offers no gain.
- **Evidence Pin:** `agent-os-platform` | `emerging` | `sha256:0d8d43b81d95b34600a9776edf5b907f091219b969664a4085c54f0fbe0a2671`

*Visual Cue: 2.5D Isometric Cutaway — Failed 6-Step Log → Exact Step-4 Error Line → Targeted Rule Update Set.*

<!-- Speaker Notes: A single zero or one tells you the run failed, not which of the six steps broke. When you only have one hundred real trials, reading the exact error text points straight to the fix. -->

---

# Over Three to Five Years, Zero-Key Boxes and Five-for-Five Gates Become Production Baselines

- **Engineering Milestones:** Parallel exact-ID training (`92.4%` chip use), zero-key OS locked test rooms, single-writer locks, and every-time `pass^k` gates will become standard baselines.
- **Limits That Move Next:** Parallel queues and trace-guided prompt edits ease `waiting_or_movement` and `sample_support` limits, pushing the main ceiling onto `boundary_constraint` security and human review time (`information`).
- **Measurable Debate Test:** Require live company agents to pass `pass^5` above 90% under hostile web-page inputs with 0 unauthorized tool calls; passing this settles deployment readiness.
- **What Stalls:** Text-only safety rules fail under hostile inputs, uncoordinated parallel file writers keep colliding, and lucky `pass@5` demos stall in company procurement.

*Visual Cue: 2.5D Isometric Cutaway — Zero-Key OS Locked test room + Single-Writer Lock + `pass^5` Gate → Company Production Floor.*

<!-- Speaker Notes: Over the next three to five years, company buyers stop paying for ninety-seven percent once-in-five demos and require ninety-percent every-time consistency inside zero-key OS locked test rooms. As agent training gets faster, human review time and hard runtime permission boundaries become the decisive engineering limits. -->

---

# Durable Agent Margins Sit in Zero-Key Runtimes and Proof-Backed Review, Not Chat Wrappers

- **Who Pays:** Company IT, security teams, finance ops, and customer-operations leaders pay for audited agent runtimes that finish multi-step jobs without leaking secrets or stalling humans.
- **Plain Unit Economics:** Suppose 1,000 support tickets per month take 30 minutes each at $60 per hour ($30,000/month). Verified 2-minute sign-off saves $28,000/month against $5,000/month in runtime costs.
- **Where Durable Value Sits:** Base chat models and simple prompt wrappers turn into cheap look-alikes; durable advantage sits in zero-key locked test room runtimes, key proxies, 4-tuple `pass^k` test suites, and trace-guided tuning loops.
- **Concrete Product Wedges:** Most companies should buy sealed agent locked test rooms, key proxies, and 3-tier check stacks while building proprietary domain workflows and approval policies in-house.

*Visual Cue: 2.5D Isometric Cutaway — $30k/mo Manual Queue → $5k/mo Sealed Agent Runtime + 2-Min Review → $23k/mo Net Gain.*

<!-- Speaker Notes: Buyers will not pay high margins for thin wrappers around public models. Durable commercial value sits in the hard runtime infrastructure: disposable zero-key locked test rooms, credential proxies, calibrated three-tier check stacks, and proof-backed human review screens that cut forty-five-minute checks down to two minutes. -->

---

# All Ten Agent Briefs Remain Unapproved Drafts Pinned to Repository Hashes Without Live Audits

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All sections remain in draft awaiting human review until independent human sign-off.
- **No Unverified Live Deployment Guarantees:** Locked test room, verifier, and reliability numbers reflect pinned research briefs, not a live customer audit.
- **Pinned Anchor Repositories:** `cmu-11768-ai-agents-concepts-research`, `agent-os-platform`, and `frontier-signal-atlas`.
- **Full Source Record:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded verified source fingerprint.

<!-- Speaker Notes: We close by stating the exact boundary of this deck. All ten subtopics are pinned to real repository hashes and stay at claims_allowed: false until a human reviewer verifies them. Thank you. -->
