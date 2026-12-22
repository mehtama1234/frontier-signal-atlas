---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI-Native Coding, Specs, Harnesses & Verification
## Frontier Topic Conference Deck (`ai_native_software_engineering`)

- **Subtopic Count:** 5 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `boundary_constraint` (1), `waiting_or_movement` (1), `incentive_or_proxy_gap` (2)
- **Maturity Distribution:** `bottlenecked` (2), `deploying` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for AI-Native Coding, Specs, Harnesses & Verification. We cover 5 pinned subtopics anchored to 1 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: AI-Native Coding, Specs, Harnesses & Verification

### Plain-English Topic Primer (Zero Background Needed)

Writing real software is not just typing code; it requires reading large existing folders, obeying project rules, running tests, and preventing security bugs. This topic studies how to wrap coding programs inside strict file rules, isolated test environments, and automated pass-fail checks. Without those checks, an AI program can produce thousands of lines of plausible code faster than humans can verify it. Reliable software automation shifts the human job from reading raw text to writing clear rules and running strict automated tests.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills | `inflecting` | `waiting_or_movement` |
| 2 | Context Engineering, Spec-Driven Dev & Authority Maps | `deploying` | `information` |
| 3 | Agentic Code Review, Security Noise & The Understanding Bottleneck | `bottlenecked` | `incentive_or_proxy_gap` |
| 4 | Coding Evals, Benchmark Contamination & Private Repo Regression Suites | `bottlenecked` | `incentive_or_proxy_gap` |
| 5 | Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding) | `emerging` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`stanford-cs146s-modern-software-dev-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 5 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `boundary_constraint` (1), `waiting_or_movement` (1), `incentive_or_proxy_gap` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for AI-Native Coding, Specs, Harnesses & Verification so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (4 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |
| `sast` | Static Application Security Testing, an automated scanner that inspects source code for security bugs without executing the program. |
| `smt` | Satisfiability Modulo Theories, an automated logic solver that checks whether math and software constraints can ever be violated. |
| `formal verification` | Using machine-checked mathematical proofs to guarantee that critical code satisfies its safety rules for every allowed input. |

<!-- Speaker Notes: Define only the exact technical words that appear in the AI-Native Coding, Specs, Harnesses & Verification slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/5: Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does giving a coding helper fewer tools up front make it pick the right tool and finish faster?
- **When This Answer Flips:** If the short trigger line is written poorly, the helper either misses the right skill or triggers it on near-miss tasks where it does not belong.
- **What Actually Changes:** Coding agent harnesses shifted from loading dozens of verbose raw-API tool definitions upfront to pairing typed. Minimal-output MCP tools with progressive-disclosure Agent Skills (SKILL.md) that stay tiny until triggered.
- **Why the Mechanism Works:** Keeping unused tool schemas and multi-page checklists out of default context eliminates recurring prompt-token overhead, lowers tool-selection crowding. In addition, injects exact commands plus decision judgment only when a matching task arrives.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** It directly relieves the waiting_or_movement limit of finite context windows and attention budgets. Every always-loaded schema pays a token latency and confusion tax on every single turn.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Systems and agent-evaluation courses (Stanford CS146S, CMU 11-768) show that agent reliability hinges on harness design. Tool schemas, structured error recovery, and context budget—rather than base-model weights alone.
  - *Industrial Lab:* Labs and tool builders converged on lightweight on-demand SKILL.md folders plus deferred tool search after observing multi-MCP setups load 100+ tool schemas into every turn. Details: Anthropic Claude Code, Cursor, agentskills.io.
  - *Industry:* Production teams wrapping internal APIs via MCP hit severe token bloat, wrong-tool selection, and stalled sessions from raw JSON dumps, Python tracebacks, and interactive OAuth popups.
  - *Gap Diagnosis:* Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront. CS146S Weeks 1–3 and our deterministic lab show that loading 120 always-on schemas consumes 22,800 tokens/turn vs. 3,780 tokens with progressive-disclosure skills, forcing teams to separate ergonomic typed APIs from lazy-loaded procedural judgment.
- **Disproof Test:** If loading 100+ raw MCP tool schemas and full runbooks on every turn produced no measurable increase in token latency, cost. Or wrong-tool selection compared with lazy-loaded skills, progressive disclosure would fail to justify its trigger-testing overhead.
- **SHA-256 Source Pin:** `0f343391a961fc7ad6289a89d27aae60a579fd497cb60edba785f76c4395edf5` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json`)

<!-- Speaker Notes: Direct system explanation for Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills: Every tool description you load up front fills limited working space on every turn. When that space gets crowded, the helper slows down and makes the wrong choice. Keeping only a short trigger line visible until a matching job arrives keeps the desk clear. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 0f343391a961fc7a... (claims_allowed: false). -->

---

# Subtopic 2/5: Context Engineering, Spec-Driven Dev & Authority Maps
**Maturity:** `deploying` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When two files in a real codebase give opposite rules, why does a coding helper often obey the wrong one?
- **When This Answer Flips:** If the human team itself has not agreed which document is current. No ranking rule can resolve the clash until someone settles and prunes the stale rule.
- **What Actually Changes:** Engineering workflows shifted from ad-hoc chat prompts and unverified root READMEs to spec-driven development plus explicit Authority Maps that rank runtime contracts, tests. In addition, dated accepted ADRs above prose summaries.
- **Why the Mechanism Works:** Naming which artifact wins when documents disagree stops the agent from obeying stale instructions, while short one-page specs lock constraints and non-goals before multi-file generation starts.
- **Fundamental Limit (`information` — Information Limit):** It resolves the information limit of contradictory context. Without an explicit precedence rule, an agent treats a prominent stale instruction file as ground truth.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Coursework in CS146S Fall 2026 (Weeks 2, 4, 6) classifies context degradation into four distinct failure modes. Poisoning, distraction, confusion, and conflict—and constructs Switchyard to test how stale AGENTS.md rules actively sabotage agents.
  - *Industrial Lab:* Agent builders (Cognition, Anthropic, Basis) promote concise repo context files (~1 page), executable specs (RePPIT), and explicit Authority Maps ranking accepted ADRs and schemas above prose summaries.
  - *Industry:* Real production repositories accumulate years of stale READMEs, outdated wiki pages, and superseded conventions. Teams adopting AGENTS.md often copy generic 400-line rules that drift out of sync within weeks.
  - *Gap Diagnosis:* Teams assume adding an AGENTS.md file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the opposite. When AGENTS.md claims 'at-most-once' and 'API assigns IDs' while accepted ADR-0009/0008 require 'at-least-once' and 'router assigns IDs', an unranked root file becomes an active context-poisoning vector.
- **Disproof Test:** If coding agents reliably ignored stale AGENTS.md rules in favor of newer ADRs without an Authority Map. Or if bare prompts matched one-page specs in architectural consistency, explicit authority hierarchies and specs would be redundant.
- **SHA-256 Source Pin:** `59a95f9eb00f81f79d72fceb0db185f8c8760e90654e419bdaa6fca95e621820` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json`)

<!-- Speaker Notes: Direct system explanation for Context Engineering, Spec-Driven Dev & Authority Maps: Every aging project holds stale notes that no one cleaned up. When a top-level guide and a newer decision record clash, a helper trusts whichever file sits first in view. Setting a clear rank of truth and a short plan up front stops the helper from building on old rules. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 59a95f9eb00f81f7... (claims_allowed: false). -->

---

# Subtopic 3/5: Agentic Code Review, Security Noise & The Understanding Bottleneck
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** If AI writes clean-looking code twice as fast, why do reviews take nearly twice as long and still miss bugs?
- **When This Answer Flips:** If a change is isolated behind complete automated checks that prove every real behavior, humans do not need to read every line by hand.
- **What Actually Changes:** AI-native review pipelines split verification into deterministic low-noise gates (SAST/SCA + locked tests), targeted adversarial AI critique filtered by evidence. In addition, active human comprehension checks (`explain-diff`) instead of raw blocking LLM scanners.
- **Why the Mechanism Works:** Removing 80%+ false-alarm noise from the blocking path prevents alert fatigue, shrinking diffs relieves human queue congestion. In addition, behavioral walkthrough quizzes expose uncomprehended side effects before merge.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** It confronts the incentive_or_proxy_gap directly. Neat AI syntax and noisy proxy scanners create an illusion of safety. That collapses under production incidents unless verified by deterministic rules and genuine human ownership.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* CS146S Weeks 6–7 and CS329A's verifier-selection-gap work show that generating plausible diffs is now cheap while accurate, low-noise verification and human comprehension remain the hard limits.
  - *Industrial Lab:* Tool builders (Semgrep, Cognition, Graphite) pair deterministic SAST/SCA with adversarial second-agent critics. It also comprehension workflows like Geoffrey Litt's explain-diff to filter AI-authored patches before humans read them.
  - *Industry:* Empirical production data from Faros shows high-AI-adoption teams merged 98% more PRs while PR review time rose 91%. In addition, Semgrep's 11-repo study found Claude Code caught 46 real vulnerabilities alongside an 82–86% false-positive rate and non-determinism.
  - *Gap Diagnosis:* Industry buys coding agents expecting linear delivery speedups, then hits a wall. Doubling PR volume into a fixed human review queue while adding an ~85% false-positive AI scanner saturates reviewer capacity and induces rubber-stamping. Proving that raw generation throughput without deterministic verification gates breaks trust.
- **Disproof Test:** If uncalibrated LLM security scanners ran deterministically with under 5% false positives and doubling AI PR volume did not increase human review wait times or escaped defects. Verification and understanding would not be the bottleneck.
- **SHA-256 Source Pin:** `47f2d39a4ff38f17bc8fb959a9b5b3b2e32cd71fccb50d5b2acb95f3d1098440` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/ai-security-scanning-false-positive-trap.json`)

<!-- Speaker Notes: Direct system explanation for Agentic Code Review, Security Noise & The Understanding Bottleneck: Sending twice as many changes into the same review queue makes work pile up. Noisy AI security tools raise too many false alarms, which breaks trust and pushes tired people to skim neat diffs. Steady rule checks and short proof quizzes keep real flaws from slipping through. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 47f2d39a4ff38f17... (claims_allowed: false). -->

---

# Subtopic 4/5: Coding Evals, Benchmark Contamination & Private Repo Regression Suites
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why can a coding agent top a famous public leaderboard yet fail half its real pull requests at work?
- **When This Answer Flips:** If a public benchmark continuously pulls brand-new issues, strips future history, and audits its grading checks, it stays trustworthy for tracking broad progress.
- **What Actually Changes:** Coding evaluation shifted from static public issue benchmarks (SWE-bench Verified) to live refreshed tasks (SWE-bench-Live), history-sanitized offline containers (SWE-bench Pro V2), and private internal PR regression harnesses.
- **Why the Mechanism Works:** Removing leaked git commits, auditing test verifiers, and measuring on unindexed private repositories prevents memorized fixes and loose grading scripts from masking poor real-world mergeability.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** It exposes the incentive_or_proxy_gap directly. Optimizing coding agents against a contaminated or defective benchmark trains and selects models that pass toy checks while failing maintainer review.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Academic evaluation audits (arXiv:2512.10218, SWE-bench-Live, Epoch AI, DeepSWE) revealed widespread contamination, >20% scoring defects, and a 32% combined verifier error rate on widely cited coding leaderboards.
  - *Industrial Lab:* In February 2026 OpenAI formally stopped evaluating SWE-bench Verified (citing contamination and 59.4% flawed tests). At the same time, Scale AI shipped SWE-bench Pro V2 (642 offline tasks with sanitized git history) after Poolside disclosed future-commit leakage in Docker images.
  - *Industry:* METR demonstrated that roughly half of SWE-bench-passing PRs would never be merged by real maintainers. This forces engineering orgs to build private, history-sanitized internal regression suites from real company PRs.
  - *Gap Diagnosis:* Public coding leaderboards turned into a broken ruler. Lab 6 shows a contaminated specialist can score 77.9% on a leaky public suite (beating a generalist's 64.2%) while losing 22.4% vs. 38.2% on private maintainer merges.
- **Disproof Test:** If scores on static public coding leaderboards predicted private internal PR merge rates without git-history sanitization or verifier audits, private and live evaluation suites would be redundant.
- **SHA-256 Source Pin:** `77d1f394b6bfc37a9390b8b2905293ef9877b9648fee4ed62d89be9207fa38a4` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json`)

<!-- Speaker Notes: Direct system explanation for Coding Evals, Benchmark Contamination & Private Repo Regression Suites: Public tests get leaked into training data and often carry a broken ruler. When an agent recalls old fixes or slips past loose checks, its score climbs even though real teams would never merge the patch. Only fresh private tests with audited checks measure real skill. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 77d1f394b6bfc37a... (claims_allowed: false). -->

---

# Subtopic 5/5: Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding)
**Maturity:** `emerging` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `stanford-cs146s-modern-software-dev-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** When agents write code ten times faster, how can a team check critical logic with zero false alarms?
- **When This Answer Flips:** If the written rules are too weak or omit a real requirement, a valid proof still certifies the wrong behavior.
- **What Actually Changes:** Verification pipelines pair LLM code generators with machine-checked proof assistants and auto-active SMT verifiers (Dafny, Verus/Rust, Lean 4) in iterative repair loops.
- **Why the Mechanism Works:** A formal verifier mathematically rejects every invalid proof with zero false positives. This turns cheap LLM retries into certified guarantees over all inputs instead of sampled unit tests or noisy LLM critiques.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** It enforces a hard boundary_constraint that scales cleanly with high-volume agent coding. The checker never fatigues or rubber-stamps, though humans must still validate that the formal spec matches real intent.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Formal-methods and ML benchmarks measure LLM + prover loops, finding off-the-shelf success of 82% in Dafny, 44% in Verus/Rust, and 27% in Lean 4. Details: Vericoding 2025–2026, Stanford VeriBench at NeurIPS 2026, VERINA, ATLAS, SpecSyn.
  - *Industrial Lab:* Research labs pair frontier reasoning models with SMT/auto-active verifiers (Dafny, Verus) and interactive provers (Lean 4). A Nov 2026 Dafny study verified 37 complex graph/transition algorithms (including Hopcroft-Tarjan triconnectivity) in hours to days.
  - *Industry:* While whole-program proofs remain rare in CRUD apps, safety-critical infrastructure, ledger, and kernel teams adopt strong types, property-based testing. In addition, targeted formal invariants because they are the only zero-false-positive gates that scale with 10× agent diff volume.
  - *Gap Diagnosis:* Unit tests only sample a few paths and LLM security reviewers drown teams in 82–86% false positives. Neuro-symbolic verifiers eliminate false alarms completely, but shift the human bottleneck to authoring and auditing non-vacuous formal specifications.
- **Disproof Test:** If LLM-generated proofs routinely passed Dafny/Verus/Lean checking. At the same time, violating the stated invariant, or if formal spec authoring always cost more than production outage risk in critical modules, vericoding would not pay off.
- **SHA-256 Source Pin:** `7fd1eb790c998125192ac2835db9f36578bcae556fd52b1b17b956d63401d7a6` (`stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json`)

<!-- Speaker Notes: Direct system explanation for Formal Verification, Strong Types & Neuro-Symbolic Synthesis (Vericoding): Sample tests miss rare edge cases, and AI reviewers raise too many false alarms. A strict formal check forces the helper to supply a step-by-step proof that its code obeys every rule on every input. Humans then focus on checking the rules instead of hunting bugs line by line. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 7fd1eb790c998125... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 5 subtopics in `ai_native_software_engineering` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/agent-skills-vs-mcp-progressive-disclosure.json` (`0f343391a961fc7a...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/authority-maps-and-stale-doc-conflicts.json` (`59a95f9eb00f81f7...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/ai-security-scanning-false-positive-trap.json` (`47f2d39a4ff38f17...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/coding-evals-contamination-private-benchmarks.json` (`77d1f394b6bfc37a...`)
  - `stanford-cs146s-modern-software-dev-concepts-research` -> `analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` (`7fd1eb790c998125...`)
- **Companion Whitepaper:** `docs/whitepapers/ai_native_software_engineering.md`

<!-- Speaker Notes: Close the AI-Native Coding, Specs, Harnesses & Verification deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
