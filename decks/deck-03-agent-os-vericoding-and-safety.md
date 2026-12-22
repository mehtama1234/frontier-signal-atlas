# DECK-03: AgentOS: Checked Code Changes & Safe Tool Execution

> **Enforcing Hard Permission Locks, Automated Tests & Honest Multi-Agent Rules**
> **Audience:** Software Engineering, Agent Platform & Security Teams · **Duration:** 25 min (11 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: AgentOS: Checked Code Changes & Safe Tool Execution
*Conference Track Talk · 25 Minutes · DECK-03 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Enforcing Hard Permission Locks, Automated Tests & Honest Multi-Agent Rules**

- Hard Limit: Boundary Constraint
- Covers 2 frontier topics & 10 evidence-pinned trends
- Verified by CPU lab `lab03_vericoding_authority_gates` & 8 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce AgentOS: Checked Code Changes & Safe Tool Execution for Software Engineering, Agent Platform & Security Teams. State the plain question immediately without assuming background.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:boundary_constraint`*

**Why does generating code ten times faster still leave engineering teams stuck waiting to ship safely?**

- Problem: Typing code faster alone shifts the bottleneck to broken releases and tired reviewers
- Why it is hard: Human eyes miss quiet rule breaks when code changes are huge and tests only check easy cases
- Everyday words: draft, gate, map, cage, proof

> **Speaker Notes:** Full context: Coding programs can write thousands of lines in minutes, flooding human reviewers with neat-looking edits that hide quiet bugs. Typing code faster alone shifts the bottleneck to broken releases and tired reviewers. Human eyes miss quiet rule breaks when code changes are huge and tests only check easy cases. Without automated machine checks and tight permission limits, one bad edit can damage live data or running services.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Hard Limit
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:ai-native-software-factories-and-vericoding`*

**Five direct cause-and-effect steps with zero vague words.**

- Why 1: Unchecked code shifts the time cost from writing into finding bugs and fixing outages
- Why 2: Clean formatting hides broken rules across files, and human attention drops on huge changes
- Why 3: A program can pass three narrow examples while breaking unlisted edge cases or security rules
- Why 4: One stray command or database edit can cause damage that cannot be undone

> **Speaker Notes:** Full 5-Whys landing on Why 5: Why 5: What hard limit sits at the bottom? Hard Physical and Logic Boundaries: software rules, type checks, and permission locks must be enforced automatically rather than hoped for.

---
## Slide 4: Why the Modern Fix Works (Direct Cause)
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Strict permission limits cap what any automated tool can touch without human approval**

- What changed: Modern coding-agent pipelines add machine-checked authority maps, isolated replay cages, and formal property checks before a human ever inspects a patch
- Direct cause: Automatic boundary checks reject illegal state transitions and unauthorized edits in seconds, shrinking the diff surface a human must understand
- Physical rule: Running automated rule checks and isolated test rooms on every code draft filters out broken edits before a human reviewer ever opens the change

> **Speaker Notes:** Walk left-to-right across the 2.5D plate. Full mechanism: Writing clear checkable rules first, then running automated compilers, type checks, broad tests, and isolated test rooms on every edit catches mistakes before a human reads the change. Strict permission limits cap what any automated tool can touch without human approval.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*Three-Angle Reality Check · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:ai-native-software-factories-and-vericoding`*

**Key gaps across 10 pinned trends in this pillar.**

- Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills — inflecting (waiting or movement)
- Context Engineering, Spec-Driven Dev & Authority Maps — deploying (information)
- Agentic Code Review, Security Noise & The Understanding Bottleneck — bottlenecked (incentive or proxy gap)
- Coding Evals, Benchmark Contamination & Private Repo Regression Suites — bottlenecked (incentive or proxy gap)

> **Speaker Notes:** Gap diagnoses (SHA-256 pinned): Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills [sha256:0f343391]: Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront; CS146S Weeks 1–3 and our deterministic lab show that loading 120 always-on schemas consumes 22,800 tokens/turn vs. 3,780 tokens with progressive-disclosure skills, forcing teams to separate ergonomic typed APIs from lazy-loaded procedural judgment. | Context Engineering, Spec-Driven Dev & Authority Maps [sha256:59a95f9e]: Teams assume adding an AGENTS.md file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the opposite: when AGENTS.md claims 'at-most-once' and 'API assigns IDs' while accepted ADR-0009/0008 require 'at-least-once' and 'router assigns IDs', an unranked root file becomes an active context-poisoning vector.

---
## Slide 6: Measured Verification: lab03_vericoding_authority_gates
*Repeatable CPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Machine-checked authority maps and property oracles intercept boundary defects before human review, sharply cutting escaped regressions.**

- Test bugs planted in code: 25
- Bugs missed by human review alone: 10
- Bugs missed with automated checks + review: 5
- Reduction in escaped bugs: 50.0%

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: AgentOS — Verifier-Caged Software Factories & Bounded Execution
*Platform Architecture Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles**

- Live workspaces: /agents, /operations, /
- Failure avoided: Relying on probabilistic prompt-refusal guards instead of deterministic least-privilege tool locks
- Next 2-week target: Enforce least-privilege tool locks + authority maps + TITO verified trace logging in durable AgentOS runs

> **Speaker Notes:** Full North Star thesis: Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles—turning review from manual diff reading into verified invariant discharge.

---
## Slide 8: Where This Rule Holds — and Where It Stops
*Exact Boundary · No Analogies · ~2.0 min · Layout: `before_after` · Visual: `before_after:ai-native-software-factories-and-vericoding`*

**Direct cause-and-effect scope without metaphors or shortcuts.**

- Where this rule stops: Automated gates only catch rules that have been specified; unstated product intent still requires human design review
- Hard limit that governs this boundary: Boundary Constraint
- Linked Stress Tests: 4 measured benchmarks

> **Speaker Notes:** Full boundary: Automated gates only catch rules that have been specified; unstated product intent still requires human design review.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:ai-native-software-factories-and-vericoding`*

**If adding authority maps and property checks fails to cut escaped defects by at least 20% or takes more time to maintain than it saves in review, the gate design fails**

- Kill gate: Kill formal-oracle authoring if invariant maintenance exceeds 3 engineer-days/module or auto-discharge falls below 60%
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Full disproof test: If adding authority maps and property checks fails to cut escaped defects by at least 20% or takes more time to maintain than it saves in review, the gate design fails.

---
## Slide 10: Where This Field Is Headed — and Who Pays
*Next 3 to 5 Years & Commercial Opportunity · ~2.5 min · Layout: `three_lens` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Automated verification airlock that runs isolated sandbox tests, permission checks, and invariant proofs on every AI-generated change before merge**

- Year 1–3 shift: Engineers spend most of their week writing plain specifications, invariants, and test suites while sandboxed coding agents handle routine edits and upgrades
- Year 5 horizon: Self-healing production operations detect regressions, isolate the bad change, generate a verified patch, and wait for one-click human sign-off
- Who pays: CTOs, VP Engineering leaders, DevSecOps teams, and regulated software companies in banking, defense, and healthcare
- Business model: Per-repository or per-engineer platform license tied to automated verification runs and compliance audit trails

> **Speaker Notes:** Year 1: Engineering teams shift from manual line-by-line review to automated check pipelines that block unverified AI pull requests before humans see them. Budget pain: AI coding assistants doubled pull-request volume while production incidents and senior-engineer review fatigue surged. Stall risk: Legacy codebases with zero automated tests, or organizations that measure developer output by lines of code written instead of defect-free releases.

---
## Slide 11: Next Steps & Q&A (WP-04)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:boundary_constraint`*

**Full whitepaper: whitepapers/wp-04-ai-native-software-factories-and-vericoding.md**

- Read WP-04: Why Faster Code Generation Stalls Without Hard Checks and Authority Maps
- Inspect all 10 trend packets and 8 pinned papers
- Run Zero-GPU lab `lab03_vericoding_authority_gates` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
