---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Fast Code Generation Stalls Until Test setups, Authority Rules, and Proof Gates Replace Typing Speed
## On-demand tool loading, ranked specs, low-noise review, private tests, and proof checkers remove real choke points

- Why generating code quickly shifts the slowest step to review, tests, and ownership.
- How clean tool test setups, written specs, and strict types keep coding agents on track.
- Why public coding scores mislead when private repositories carry hidden rules.
- Where mathematical proof checkers and private test suites turn cheap drafts into safe software.

<!-- Speaker Notes: Welcome to this session on AI-native software engineering. Writing code is now cheap and fast, which exposes five real choke points: bloated tool menus, conflicting documents, noisy reviewers, leaky public tests, and the shift toward machine-checked proofs. Every claim stays gated at claims_allowed: false until human review. -->

---

# Cheap Code Shifts the Shipping Slowest step to Prompt Bloat, Stale Docs, and Review Queues

- An AI coding assistant reads project files, runs commands, and edits software.
- Every tool manual loaded upfront fills limited working prompt space on every single turn.
- Writing 20 code changes instead of 10 does not double shipping speed if humans must check every line.
- Five concrete questions govern reliable coding assistants:
 1. How do you cut prompt bloat from 22,800 word units down to 3,780 per turn?
 2. Which file wins when 1 stale guide disagrees with 2 newer decisions?
 3. Why do 85% false-alarm AI security scanners slow human reviewers down?
 4. Why did a 77.9% public leaderboard winner drop to 22.4% on private code?
 5. How do proof checkers verify 100% of valid inputs with 0% false alarms?

<!-- Speaker Notes: Start from zero. A coding assistant loops through reading files, calling tools, writing edits, and running checks. When code writing speeds up, every flaw in prompt loading, documentation, and verification becomes the main wall. -->

---

# 1. On-Demand Skill Loading Cuts Per-Turn Prompt Bloat 6x From 22,800 to 3,780 Word Units

- **Problem:** Loading 120 tool manuals upfront burns 22,800 word units on every single turn (`120 * 190 = 22,800`), slowing replies.
- **What Changes:** Keep short 1-line triggers in default context and load full skill checklists (`SKILL.md`) only when a task matches.
- **Why It Works:** Lazy loading cuts overhead from 22,800 to 3,780 word units per turn (6x less), saving 380,400 units over 20 turns.
- **Hard Limit (`waiting_or_movement`):** Every always-loaded manual pays a repeated reading and wait tax on every turn inside a fixed prompt budget.
- **Disproof Test:** Load 100+ raw tool manuals every turn; if wait time, cost, and wrong-tool picks stay flat, lazy loading adds no value.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` · verified source fingerprint `0f343391a961fc7ad6289a89d27aae60a579fd497cb60edba785f76c4395edf5`

*Visual Cue: 2.5D Isometric Cutaway — 120 Loaded Manuals (22,800 Units) vs. Compact Triggered Loader (3,780 Units).*

<!-- Speaker Notes: Early wrappers dumped every tool manual into the prompt upfront. The pinned CS146S lab shows 120 always-on manuals burn 22,800 word units per turn versus 3,780 with on-demand loading. Separate compact tool interfaces from triggered checklists. -->

---

# 2. Three-Tier Authority Maps Rank Passing Tests Above Stale Guides to Stop 50/50 Rule Guesses

- **Problem:** When 1 stale root guide (`AGENTS.md`) contradicts 2 newer system design decisions, a coding assistant often obeys the stale rule.
- **What Changes:** Add a 3-tier Authority Map ranking passing tests (1) and dated accepted decisions (2) above prose guides (3), plus 1-page specs.
- **Why It Works:** Explicit rank resolves 50/50 document clashes automatically, while 1-page specs lock non-goals before multi-file edits start.
- **Hard Limit (`information`):** Without a clear ranking rule, contradictory text leaves the assistant guessing which rule matches real system behavior.
- **Disproof Test:** If assistants ignore stale `AGENTS.md` files and follow newer decisions without an Authority Map, ranking rules are unnecessary.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` · verified source fingerprint `59a95f9eb00f81f79d72fceb0db185f8c8760e90654e419bdaa6fca95e621820`

*Visual Cue: 2.5D Isometric Cutaway — Conflicting Stale Guide vs. 3-Tier Authority Stack (Tests → Decisions → Docs).*

<!-- Speaker Notes: Adding a root instruction file does not guarantee clean guidance. In the CS146S Switchyard codebase, a stale root file contradicted two accepted decisions on delivery rules and ID assignment. An Authority Map stops stale prose from breaking new code. -->

---

# 3. Replacing 85% False-Alarm Scanners With Locked Tests and Diff Walkthroughs Clears Review Queues

- **Problem:** Doubling weekly code changes from 10 to 20 while running a scanner with 85 false alarms per 100 alerts clogs human review.
- **What Changes:** Put low-noise rule checks and locked tests in the blocking gate, and require a short behavioral walkthrough (`explain-diff`) before merge.
- **Why It Works:** Cutting 85% false-alarm noise stops alert fatigue, smaller diffs shorten queues, and walkthroughs catch uncomprehended side effects.
- **Hard Limit (`incentive_or_proxy_gap`):** Neat syntax and noisy scanners look safe on dashboards while real defects slip past tired reviewers.
- **Disproof Test:** If uncalibrated AI scanners drop below 5% false alarms and doubled change volume adds zero review delay, noise is not the wall.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/ai-security-scanning-false-positive-trap.json` · verified source fingerprint `47f2d39a4ff38f17bc8fb959a9b5b3b2e32cd71fccb50d5b2acb95f3d1098440`

*Visual Cue: 2.5D Isometric Cutaway — Flooded Review Queue (85/100 False Alarms) vs. Locked Repeatable Gate.*

<!-- Speaker Notes: Many teams buy coding assistants expecting instant shipping speed, then flood senior engineers. Putting an 85% false-alarm scanner in the blocking path trains reviewers to click approve blindly. Keep exact rule checks blocking and verify real human understanding. -->

---

# 4. Leaked Public History Inflates Scores to 77.9% While Private Company Merges Drop to 22.4%

- **Problem:** In CS146S Lab 6, a leaky specialist scored 77.9% on a public test yet merged only 22.4% of private company changes.
- **What Changes:** Replace static public tests with freshly pulled issues, history-cleaned offline containers, and private internal change suites.
- **Why It Works:** Stripping leaked git history and auditing test scripts stops memorized fixes from beating stronger generalists (38.2% private merge).
- **Hard Limit (`incentive_or_proxy_gap`):** Static public scores reward recall of leaked history, creating a 55.5-point gap between public score and private merges.
- **Disproof Test:** If static public ranks reliably predict private merge rates without history cleaning, private regression suites are redundant.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` · verified source fingerprint `77d1f394b6bfc37a9390b8b2905293ef9877b9648fee4ed62d89be9207fa38a4`

*Visual Cue: 2.5D Isometric Cutaway — Public Score (77.9%) vs. Private Merge Gate (22.4%).*

<!-- Speaker Notes: Public coding scoreboards broke once models absorbed public git histories. In Lab 6, a contaminated specialist beat a generalist 77.9% to 64.2% publicly, then lost 22.4% to 38.2% on private merges. Measure on your own private change history. -->

---

# 5. Pairing Code Writers With Zero-False-Alarm Proof Checkers Verifies 100% of Valid Program Inputs

- **Problem:** Unit tests check only sampled cases (say 50 inputs out of billions), and AI reviewers produce 82% to 86% false alarms.
- **What Changes:** Pair AI code writers with mathematical proof checkers (`Dafny`, `Verus` for Rust, `Lean 4`) inside automated retry loops.
- **Why It Works:** A mathematical proof checker rejects every invalid proof with 0% false alarms, turning 10 cheap retries into guarantees over 100% of valid inputs.
- **Hard Limit (`boundary_constraint`):** The machine checker never tires, though humans must still write specifications that match real business intent.
- **Disproof Test:** If invalid code passes `Dafny`, `Verus`, or `Lean 4` while breaking its stated rule, or spec cost beats outage cost, proof-backed coding fails.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` · verified source fingerprint `7fd1eb790c998125192ac2835db9f36578bcae556fd52b1b17b956d63401d7a6`

*Visual Cue: 2.5D Isometric Cutaway — AI Code Writer → Mathematical Proof Gate (0% False Alarms) → Verified Module.*

<!-- Speaker Notes: Proof-backed coding flips the cost of mathematical proofs. Instead of humans writing long proofs by hand, assistants retry against an exact mathematical checker until the proof compiles. The human job shifts from hunting syntax bugs to writing clear specifications. -->

---

# Next 3–5 Years: Private Rolling Test Suites and Proof-Checked Core Modules Replace Public Scoreboards

- **Engineering Milestones:** Coding wrappers will standardize on-demand skill loading, automatic stale-doc detectors, private rolling test suites, and proof-checked core libraries.
- **Walls That Move Next:** On-demand tool loading eases the `waiting_or_movement` prompt tax. The main slowest step shifts to human specification clarity (`boundary_constraint`) and private review truth (`incentive_or_proxy_gap`).
- **Measurable Debate Test:** Track private company merge rates and post-merge bug rates over 12 months; tools that cut review hours without adding outages settle the debate.
- **What Stalls:** Static public coding scoreboards lose value due to leaked git history, and noisy 85% false-alarm AI scanners get removed from blocking merge paths.

*Visual Cue: 2.5D Isometric Cutaway — Rolling Private Test Suite + Spec Check Gate → Proof-Checked Core Modules.*

<!-- Speaker Notes: Over the next three to five years, raw code typing stops being the differentiator. Progress moves to private rolling regression suites, automatic document-conflict alerts, and machine-checked proofs on high-risk modules. Static public leaderboards and noisy security scanners stall out because teams measure real merge rates and incident counts instead. -->

---

# Cutting Four Review Hours Weekly Across 50 Engineers Returns 6.7x on $150,000 Verification Software

- **Who Pays:** Mid-size and large software teams pay for verified merge speed, security compliance, and lower senior-engineer review load.
- **Plain Unit Economics:** Suppose 50 engineers each save 4 review hours per week at $100 per hour (`50 * 4 * 50 * $100 = $1,000,000` per year). Paying $150,000 per year for low-noise verification returns 6.7x.
- **Where Durable Value Sits:** Generic code-typing wrappers face fast price drops; durable advantage sits in private company test test setups, rule-authority systems, and proof-checked compliance layers.
- **Concrete Product Wedges:** Teams buy private regression runners, low-noise blocking gates, and proof-checked payment or auth module generators while building internal business specs in-house.

*Visual Cue: 2.5D Isometric Cutaway — 50 Engineers' Review Queue → Low-Noise Verification Product ($150k/yr) → $1M Saved Review Time.*

<!-- Speaker Notes: Code generation models are rapidly becoming interchangeable commodities. Buyers pay real budgets to remove the human review slowest step and prove that changes are safe. Durable products own the private test test setup, authority ranking, and proof-checking workflow rather than the chat box alone. -->

---

# Scope Boundary: Draft Lab Numbers Require Human Specs Because Proof Checkers Only Verify Written Rules

- **No Human-Approved Production Claims (`claims_allowed: false`):** All sections stay in draft awaiting human review until human sign-off.
- **No Live Company Rollout Measurements:** Word-unit counts (22,800 vs. 3,780) and test splits (77.9% vs. 22.4%) come from pinned CS146S repeatable labs.
- **No Automated Spec Truthfulness:** Proof checkers confirm code matches a written rule, not that the human wrote the right rule.
- **Pinned Anchor Repository:**
 - `stanford-cs146s-modern-software-dev-concepts-research` (5 pinned Why-Ladder briefs)

<!-- Speaker Notes: To close honestly: these numbers come from pinned course labs and case studies, not an unverified vendor survey. Every subtopic remains at claims_allowed: false until a human reviewer verifies the claims and boundaries. Thank you. -->
