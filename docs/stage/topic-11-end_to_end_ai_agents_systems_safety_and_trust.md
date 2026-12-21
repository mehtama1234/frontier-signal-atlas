---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# End-to-End AI Agents: Systems, Safety & Trust
## A Zero-Background, First-Principles Keynote (Topic 11)

- **10** source-pinned frontier subtopics across agent training, harnesses, security, and testing
- **Anchor Repos:** `cmu-11768-ai-agents-concepts-research`, `agent-os-platform`, `frontier-signal-atlas`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome to Topic 11 on end-to-end AI agents. Today we look at what happens when an AI program stops just writing text and starts running tools, clicking screens, and editing live files. Every slide starts from zero background and pins its claims to real repository hashes. -->

---

# Start From Zero: What an AI Agent Actually Does

- A basic text model reads one prompt and prints one reply.
- An **AI agent** runs in a loop: read state, call a tool, read the tool result, and repeat.
- Tools let the program run terminal commands, query databases, click buttons, or edit code.
- Because each turn changes the world, one wrong step feeds directly into the next turn.
- Safe agents depend on outer software rules, isolated test boxes, and honest pass-fail checks.

<!-- Speaker Notes: Let us start from zero background. An agent is simply a model inside a software loop that can call external tools. Once a program can act across ten or fifty turns, small errors compound and plain polite instructions stop working. -->

---

# 1. Agentic RL Systems: TITO, Sequence Extension & Async GRPO

- **Problem:** Training chips sit idle waiting for slow multi-turn runs, and converting text back to word-pieces breaks math updates.
- **What Changes:** Systems send exact word-piece IDs (TITO), stitch shared conversation prefixes, and run rollouts asynchronously from weight updates.
- **Why It Works:** Exact IDs prevent rounding drift, stitched prefixes skip repeat reads, and async queues keep training chips busy during slow runs.
- **Hard Limit:** `waiting_or_movement` — CMU 11-768 lab shows sync waits drop use to 29.0% versus 92.4% with async overlap.
- **Disproof Test:** If synchronous text-logged runs match async TITO speed and stability under uneven episode lengths, async transport adds no value.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `inflecting` | `sha256:17ab3e88da55209d7689daf90acc90a0898c8795bd04e95702fab60ab01a63f9`

*Visual Cue: 2.5D Isometric Cutaway — Async Rollout Workers → Exact Token-ID Queue → Continuous Trainer Pool.*

<!-- Speaker Notes: Multi-turn practice runs finish at wildly different speeds. If you wait for the slowest run before updating weights, most chips sit idle. Sending exact token IDs across an asynchronous queue keeps the training chips fed without text round-trip bugs. -->

---

# 2. Harness-vs-Weights Migration & Automated Harness Optimization

- **Problem:** When an agent keeps failing, teams struggle to decide between patching outer control code today or retraining weights later.
- **What Changes:** Teams keep a thin, measurable outer control loop with stable prefixes, pinned compaction rules, and automated harness edits.
- **Why It Works:** Outer code fixes errors in minutes instead of weeks, while logging structured failure records for the next weight training run.
- **Hard Limit:** `feedback_or_delay` — fast product fixes must bridge slow GPU retraining cycles without leaving brittle rules behind.
- **Disproof Test:** If retraining weights were as fast and cheap as editing outer code, harness-first migration would not be needed.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `inflecting` | `sha256:2e14f2e0819d0d2693344edbb2f1d9fb8bb3d93c94c1330a141b8edaa2e2bb30`

*Visual Cue: 2.5D Isometric Cutaway — Thin Outer Control Loop → Structured Failure Log → Next Weight Training Cycle.*

<!-- Speaker Notes: Never hard-code permanent workarounds into a sprawling prompt wrapper. Keep the outer loop thin so you can patch bugs today, log every failure cleanly, and migrate recurring fixes into model weights on the next training cycle. -->

---

# 3. Computer-Use (GUI) & Multi-Hop Deep-Research Vertical Agents

- **Problem:** Screen-clicking and web-research agents pass short demos yet miss buttons or key footnotes during real tasks.
- **What Changes:** Agents combine raw screen pixels with structured UI element trees and run multi-step searches that check sources before acting.
- **Why It Works:** UI trees anchor clicks when layouts shift, and multi-step queries fetch cross-referenced facts missing from turn one.
- **Hard Limit:** `information` — a program cannot click a hidden control or cite a fact that never entered its observation stream.
- **Disproof Test:** If pure pixel clicking never failed on popups and single queries found all cross-referenced facts, hybrid grounding would only add delay.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `deploying` | `sha256:8496276ecd83d001a688125135ef7a7aaa3c388c4bae045ec5cccfcc358e5196`

*Visual Cue: 2.5D Isometric Cutaway — Screen Pixels + Structured UI Tree → Multi-Hop Evidence Check → Safe Action.*

<!-- Speaker Notes: Clicking by raw pixel coordinates breaks the moment a banner or popup shifts the page by twenty pixels. Pairing screen images with the underlying page tree gives the agent exact coordinates and missing context. -->

---

# 4. Multi-Step Agent Evals, Macro-MCC & Trajectory Distillation

- **Problem:** An automated judge can score 80% accuracy while missing every real bug, and retrying more times still fails.
- **What Changes:** Testing moves from simple pass rates to balanced error-family correlation (`macro-MCC`) over full action traces and calibrated verifiers.
- **Why It Works:** Balanced correlation exposes rubber-stamp judges that always say pass, and full trace inspection catches silent data errors hidden in final outputs.
- **Hard Limit:** `incentive_or_proxy_gap` — every training run and search loop can only be as honest as the checker grading it.
- **Disproof Test:** If raw accuracy cleanly separated rubber-stamp judges from real bug detectors under class imbalance, balanced correlation would be unnecessary.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `bottlenecked` | `sha256:6456b7d7d55889fe594e4c6b71b407ac5cf831cf60ea051450e9e963878d98c0`

*Visual Cue: 2.5D Isometric Cutaway — Full Action Trace → Balanced Macro-MCC Matrix → Calibrated Verifier Score.*

<!-- Speaker Notes: If eighty percent of runs pass, a broken judge that always outputs pass gets eighty percent accuracy while catching zero failures. Balanced correlation scores that rubber-stamp judge at zero immediately. -->

---

# 5. Agentic Security: Sandboxing, Credential Isolation & Runtime Monitors

- **Problem:** Writing polite safety rules inside a prompt does not stop an agent from deleting files or leaking keys.
- **What Changes:** Safety moves outside the model into isolated OS sandboxes, minimal-permission credential proxies, and live tool-call monitors.
- **Why It Works:** External code locks cannot be overwritten by hostile text inside web pages, emails, or long compacted chats.
- **Hard Limit:** `boundary_constraint` — irreversible file deletion or key leaks require hard physical blocks, not polite text requests.
- **Disproof Test:** If prompt-only safety rules achieved 0% violation across hostile text injections and long sessions, sandboxes would be pure overhead.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `bottlenecked` | `sha256:404cf6812d85f2218235b0417fd2dbacf2a8231220e876e7d68386164834baca`

*Visual Cue: 2.5D Isometric Cutaway — Agent Process Inside Sealed OS Sandbox → Credential Proxy → Runtime Tool Monitor.*

<!-- Speaker Notes: A model reads your instructions and untrusted external text in the exact same input stream. That is why safety cannot live inside the prompt alone. Hard OS sandboxes and permission proxies block damage even when the model is tricked. -->

---

# 6. Human-Agent Delegation, Verification Asymmetry & Post-IDE Interfaces

- **Problem:** Making an AI agent write code and reports faster can actually slow down the human team checking its work.
- **What Changes:** Interfaces shift from huge silent code dumps to plan-first questions, small scoped diffs, and attached automated test proof.
- **Why It Works:** Clarifying vague goals early stops wasted twenty-turn runs, and attached test proof lets reviewers check outcomes in seconds.
- **Hard Limit:** `information` — when writing 1,000 lines costs pennies, human review attention sets the true speed limit.
- **Disproof Test:** If human goals were always exact upfront and checking 2,000 lines took zero effort, plan-first review screens would add pure friction.
- **Evidence Pin:** `cmu-11768-ai-agents-concepts-research` | `emerging` | `sha256:78363a3e0c556231d96132c1bb656b2cb7ae8e0fd78cb443a91748b8f0287df7`

*Visual Cue: 2.5D Isometric Cutaway — Plan Clarification Gate → Scoped Minimal Diff + Test Proof → Fast Human Sign-Off.*

<!-- Speaker Notes: Generating code is now cheap, but verifying code still consumes human attention. If an agent dumps two thousand unchecked lines, you have shifted the bottleneck onto the reviewer instead of solving the work. -->

---

# 7. Multi-Agent Convergence: Single-Writer Orchestration, Dual Ledgers & In-Model Swarms

- **Problem:** Teams of AI agents break down when editing shared files at once, yet succeed when reading, writing, and checking stay separate.
- **What Changes:** Architectures enforce one single writer, parallel read-only scouts, zero-shared-context reviewers, and separate task and progress ledgers.
- **Why It Works:** One writer stops hidden edit collisions across isolated context windows, clean reviewers avoid writer bias, and progress ledgers detect loops.
- **Hard Limit:** `information` — each subagent sees only partial context, so uncoordinated parallel writes silently overwrite conflicting assumptions.
- **Disproof Test:** If unconstrained parallel writers match single-writer plus clean-reviewer defect rates at equal token cost, write isolation is not the limit.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:9bc19ffede75fc1975dc4029d37637427c94dca475f0350e675982d4b989b8a4`

*Visual Cue: 2.5D Isometric Cutaway — Parallel Read-Only Scouts → Single-Writer Lock + Dual Ledgers → Isolated Clean Reviewer.*

<!-- Speaker Notes: Multiple agents editing the same codebase at once do not share each other's working memory. Separating parallel reading from one single writer and an independent reviewer stops silent collisions and loop stalls. -->

---

# 8. Code-Enforced AI Harnesses, Sandboxes & Three-Tier Evaluation Pyramids

- **Problem:** A safety rule written in plain text fails when an agent reads outside files, while the same rule in code holds.
- **What Changes:** Teams move permission locks, retry limits, and objective grading into deterministic software harnesses with a three-tier test pyramid.
- **Why It Works:** Software rules physically block bad tool calls, and fast automated code checks catch objective bugs before slow human reviews run.
- **Hard Limit:** `boundary_constraint` — safety holds only when runtime software blocks disallowed actions instead of hoping a model refuses.
- **Disproof Test:** If prompt-only rules stopped 100% of unauthorized tool calls under hostile inputs without software locks, code harnesses would be unnecessary.
- **Evidence Pin:** `agent-os-platform` | `maturing` | `sha256:4b8edf4a59e6332cd5562982fec0bf382f837fe71a7ebcb401f9d4e162668894`

*Visual Cue: 2.5D Isometric Cutaway — Deterministic Code Harness → Three-Tier Pyramid (Fast Code Checks → Model Check → Human Gate).*

<!-- Speaker Notes: Put deterministic rules in deterministic code. Run cheap automated unit checks first, use model checkers second, and save expensive human review for final judgment. -->

---

# 9. 4-Tuple Agent Benchmarks & Pass@k vs. Pass^k Reliability

- **Problem:** An agent can look nearly perfect across five demo tries yet still fail most real customer runs.
- **What Changes:** Tests pin the exact four-part setup (request, environment, stop rule, scorer) and report every-time consistency (`pass^k`) instead of best-of-five luck (`pass@k`).
- **Why It Works:** Every-time consistency exposes flaky runs before launch, and auditing scorers against human labels catches inflated headline percentages.
- **Hard Limit:** `incentive_or_proxy_gap` — chasing once-in-five luck hides reliability failures until real users hit them.
- **Disproof Test:** If agents ranked highest by once-in-five `pass@k` match the live incident rates of `pass^k`-selected agents, consistency metrics add no value.
- **Evidence Pin:** `agent-os-platform` | `maturing` | `sha256:7a80b127eb037fe5df2af2bdcb292daacf04f4aa77e365e6e386e4f0220f8ea4`

*Visual Cue: 2.5D Isometric Cutaway — 4-Tuple Test Spec → 5-Run Consistency Bar (`pass@k` Lucky Peak vs. `pass^k` Strict Floor).*

<!-- Speaker Notes: Passing once out of five tries is fine for a stage demo, but terrible for a live workflow. Always ask whether a reported score measures at-least-once luck or every-single-time consistency. -->

---

# 10. Reflective Prompt Evolution (GEPA) vs. Scalar-Reward RL

- **Problem:** When an agent fails a multi-step job and you only have 100 tries, tuning weights from one score is too slow.
- **What Changes:** Optimizers read the exact failure logs from each run, edit instructions directly, and keep top prompt variants across task slices.
- **Why It Works:** Reading the actual error text names the exact broken step instead of guessing from a single pass-fail number across thousands of runs.
- **Hard Limit:** `sample_support` — with only dozens or hundreds of real runs, rich error text carries far more learning signal than one scalar score.
- **Disproof Test:** If scalar-reward RL matches trace-guided prompt evolution under the same 100-run budget on unseen tasks, error text offers no sample advantage.
- **Evidence Pin:** `agent-os-platform` | `emerging` | `sha256:0d8d43b81d95b34600a9776edf5b907f091219b969664a4085c54f0fbe0a2671`

*Visual Cue: 2.5D Isometric Cutaway — Failed Multi-Step Log → Exact Error Line Extraction → Targeted Prompt Update Frontier.*

<!-- Speaker Notes: A single zero or one tells you the run failed, not why. When you only have a hundred real trials, reading the exact error trace gives you direct diagnostic signal that scalar reinforcement learning needs thousands of runs to infer. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 10 subtopics remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Unverified Live Deployment Guarantees:** Sandbox, verifier, and reliability numbers reflect pinned research briefs, not a live customer audit.
- **Pinned Anchor Repositories:** `cmu-11768-ai-agents-concepts-research`, `agent-os-platform`, and `frontier-signal-atlas`.
- **Full Provenance:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: We close by stating the exact boundary of this deck. All ten subtopics are pinned to real repository hashes and stay at claims_allowed: false until a human reviewer verifies them. Thank you. -->
