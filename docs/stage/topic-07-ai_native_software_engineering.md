---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI-Native Coding, Specs, Harnesses & Verification
## Why Fast Code Generation Breaks Without Strict Checkers

- **Topic 07** | **5** source-pinned frontier subtopics
- **Hard Limits Covered:** `incentive_or_proxy_gap` (2) · `waiting_or_movement` (1) · `information` (1) · `boundary_constraint` (1)
- **Anchor Repository:** `stanford-cs146s-modern-software-dev-concepts-research`
- **Review Gate:** `claims_allowed: false` (human verification required before final approval)

<!-- Speaker Notes: Welcome to Topic 7 on AI-native software engineering. Writing code is now cheap and fast, which exposes five real bottlenecks: bloated tool menus, conflicting documents, noisy reviewers, leaky public benchmarks, and the shift toward machine-checked proofs. Every claim stays gated at claims_allowed: false until human review. -->

---

# Start From Zero: What Happens When Code Gets Cheap

- A coding agent reads repository files, calls developer tools, and proposes code changes.
- Every tool description and document you load upfront uses limited prompt space on every turn.
- Generating twice as many pull requests does not ship software twice as fast if humans must still verify every line.
- Five concrete questions govern reliable coding agents:
  1. How do you load only the tools needed right now?
  2. Which file wins when two project docs disagree?
  3. Why do noisy AI scanners slow human reviewers down?
  4. Why do public coding leaderboards mislead engineering teams?
  5. How can formal verifiers check critical code with zero false alarms?

<!-- Speaker Notes: Start from zero. A coding agent is a loop of reading context, calling tools, writing edits, and running checks. When generation speeds up, every flaw in context loading, documentation, and verification becomes the main bottleneck. -->

---

# 1. Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills

- **Problem:** Loading dozens of raw tool schemas upfront bloats every prompt, slows replies, and causes wrong tool picks.
- **What Changes:** Pair compact typed MCP tools with progressive-disclosure skills (`SKILL.md`) that load full steps only when triggered.
- **Why It Works:** Keeping unused schemas out of default context cuts recurring token overhead from 22,800 to 3,780 tokens per turn in lab tests.
- **Hard Limit (`waiting_or_movement`):** Every always-loaded schema pays a prompt latency and attention tax on every single turn.
- **Disproof Test:** Load 100+ raw schemas on every turn; if token latency, cost, and wrong-tool errors stay flat, lazy loading adds no value.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` · SHA-256 `0f343391a961fc7ad6289a89d27aae60a579fd497cb60edba785f76c4395edf5`

*Visual Cue: 2.5D Isometric Cutaway — 120 Loaded Schemas Crowding Context vs. Compact Triggered Skill Loader.*

<!-- Speaker Notes: Early harnesses dumped every vendor API into the prompt upfront. Our deterministic CS146S lab shows 120 always-on schemas burn 22,800 tokens per turn versus 3,780 with progressive disclosure. Separate clean typed tools from on-demand procedural checklists. -->

---

# 2. Context Engineering, Spec-Driven Dev & Authority Maps

- **Problem:** When a root guide file contradicts a newer architecture decision, a coding agent often obeys the stale rule.
- **What Changes:** Add an explicit Authority Map ranking runtime contracts, tests, and dated accepted ADRs above prose guides, plus short one-page specs.
- **Why It Works:** Explicit precedence tells the agent which rule wins during conflicts, while short specs lock non-goals before multi-file edits begin.
- **Hard Limit (`information`):** Without a clear ranking rule, contradictory text leaves the agent guessing which instruction reflects true system behavior.
- **Disproof Test:** If agents ignore stale `AGENTS.md` files and follow newer ADRs without an Authority Map, explicit precedence rules are unnecessary.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` · SHA-256 `59a95f9eb00f81f79d72fceb0db185f8c8760e90654e419bdaa6fca95e621820`

*Visual Cue: 2.5D Isometric Cutaway — Conflicting Stale Guide vs. Ranked Authority Stack (Tests → ADRs → Docs).*

<!-- Speaker Notes: Adding a root instruction file does not guarantee clean context. In the CS146S Switchyard codebase, a stale root file contradicted two accepted ADRs on delivery guarantees and ID assignment. An Authority Map prevents stale prose from poisoning generated code. -->

---

# 3. Agentic Code Review, Security Noise & The Understanding Bottleneck

- **Problem:** AI writes neat code quickly, yet doubling pull requests while adding noisy AI scanners clogs review queues and misses bugs.
- **What Changes:** Put low-noise deterministic checks (SAST, SCA, locked tests) in the blocking path and use comprehension checks (`explain-diff`) before merge.
- **Why It Works:** Removing ~85% false-alarm noise stops alert fatigue, smaller diffs unclog reviewers, and walkthrough checks expose uncomprehended side effects.
- **Hard Limit (`incentive_or_proxy_gap`):** Clean syntax and noisy AI scanners look safe on dashboards while letting production defects slip through rubber-stamped reviews.
- **Disproof Test:** If uncalibrated LLM scanners hit under 5% false positives and doubled PR volume causes no review delay, review is not the wall.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/ai-security-scanning-false-positive-trap.json` · SHA-256 `47f2d39a4ff38f17bc8fb959a9b5b3b2e32cd71fccb50d5b2acb95f3d1098440`

*Visual Cue: 2.5D Isometric Cutaway — Flooded Review Queue With 85% False Alarms vs. Locked Deterministic Gate.*

<!-- Speaker Notes: Many teams buy coding agents expecting instant shipping speed, then drown their senior engineers. Putting an 85% false-positive AI scanner in the blocking path trains reviewers to click approve blindly. Keep deterministic checks blocking and require real human comprehension. -->

---

# 4. Coding Evals, Benchmark Contamination & Private Repo Regression Suites

- **Problem:** A coding agent can top a famous public leaderboard and still fail most real pull requests inside a private company repo.
- **What Changes:** Move from static public benchmarks to live refreshed tasks, history-sanitized offline containers, and private internal PR regression suites.
- **Why It Works:** Stripping leaked git history and auditing test scripts stops memorized fixes and loose graders from hiding poor real-world merge rates.
- **Hard Limit (`incentive_or_proxy_gap`):** Static public scores reward memorization; in Lab 6, a leaky specialist scored 77.9% publicly yet merged only 22.4% privately.
- **Disproof Test:** If static public leaderboard ranks reliably predict private repo merge rates without history cleaning, private regression suites are redundant.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` · SHA-256 `77d1f394b6bfc37a9390b8b2905293ef9877b9648fee4ed62d89be9207fa38a4`

*Visual Cue: 2.5D Isometric Cutaway — Public Scoreboard Rising While Private Merge Gate Rejects Patches.*

<!-- Speaker Notes: Public coding leaderboards broke as a buying guide once models absorbed public git histories. In our Lab 6 simulation, a contaminated specialist beat a generalist 77.9% to 64.2% publicly, then lost 22.4% to 38.2% on private maintainer merges. Measure on your own private PR history. -->

---

# 5. Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding)

- **Problem:** Unit tests only check sampled inputs, and AI code reviewers produce 82% to 86% false alarms on critical logic.
- **What Changes:** Pair LLM code generators with machine-checked verifiers (Dafny, Verus/Rust, Lean 4) inside automated retry loops.
- **Why It Works:** A formal verifier rejects every invalid proof with zero false positives, turning cheap retries into guarantees across all valid inputs.
- **Hard Limit (`boundary_constraint`):** The machine checker never fatigues, though humans must still write and audit specifications that match real intent.
- **Disproof Test:** If generated proofs pass Dafny, Verus, or Lean while breaking the stated rule, or spec authoring always exceeds outage risk, vericoding fails.
- **Source Pin:** `stanford-cs146s-modern-software-dev-concepts-research` · `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` · SHA-256 `7fd1eb790c998125192ac2835db9f36578bcae556fd52b1b17b956d63401d7a6`

*Visual Cue: 2.5D Isometric Cutaway — LLM Code Generator → Formal Proof Gate (Zero False Alarms) → Verified Module.*

<!-- Speaker Notes: Vericoding flips the economics of formal methods. Instead of humans writing tedious proofs by hand, agents iterate against an unforgiving mathematical checker until the proof compiles. The human job shifts from hunting syntax bugs to writing clear, non-trivial specifications. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All five subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Universal Enterprise Telemetry:** Token counts (22,800 vs. 3,780) and benchmark splits (77.9% vs. 22.4%) come from pinned CS146S deterministic labs, not a live company rollout.
- **No Automated Spec Truthfulness:** Formal verifiers prove code matches a written spec, not that the human wrote the right spec.
- **Pinned Anchor Repository:**
  - `stanford-cs146s-modern-software-dev-concepts-research` (5 pinned Why-Ladder briefs)

<!-- Speaker Notes: To close honestly: these numbers come from pinned course labs and case studies, not an unverified vendor survey. Every subtopic remains at claims_allowed: false until a human reviewer verifies the claims and boundaries. Thank you. -->
