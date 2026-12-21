# DECK-03: AgentOS: Checked Code Changes & Safe Tool Execution

> **Enforcing Hard Permission Locks, Automated Tests & Honest Multi-Agent Rules**
> **Audience:** Software Engineering, Agent Platform & Security Teams · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: AgentOS: Checked Code Changes & Safe Tool Execution
*Conference Track Talk · 25 Minutes · DECK-03 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Enforcing Hard Permission Locks, Automated Tests & Honest Multi-Agent Rules**

- Hard Limit: Boundary Constraint
- Covers 2 frontier topics & 10 evidence-pinned trends
- Backed by fast CPU verification lab `lab03_vericoding_authority_gates` & 8 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce AgentOS: Checked Code Changes & Safe Tool Execution for Software Engineering, Agent Platform & Security Teams. State the plain question immediately without assuming background.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:boundary_constraint`*

**Why does generating code ten times faster still leave engineering teams stuck waiting to ship safely?**

- Coding programs can write thousands of lines in minutes, flooding human reviewers with neat-looking edits that hide quiet bugs. Typing code faster alone shifts the bottleneck to broken releases and tired reviewers.
- Human eyes miss quiet rule breaks when code changes are huge and tests only check easy cases. Without automated machine checks and tight permission limits, one bad edit can damage live data or running services.
- Everyday words: draft, gate, map, cage, proof

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Hard Limit
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:ai-native-software-factories-and-vericoding`*

**Five direct cause-and-effect steps with zero vague words.**

- Why 1: Why does writing code ten times faster not ship reliable software ten times faster? -> Unchecked code shifts the time cost from writing into finding bugs and fixing outages.
- Why 2: Why do human reviewers miss bugs inside neat-looking automated edits? -> Clean formatting hides broken rules across files, and human attention drops on huge changes.
- Why 3: Why do a few simple tests fail to catch automated shortcuts? -> A program can pass three narrow examples while breaking unlisted edge cases or security rules.
- Why 4: Why must coding tools run inside locked test rooms with narrow permissions? -> One stray command or database edit can cause damage that cannot be undone.

> **Speaker Notes:** Land on Why 5: Hard Physical and Logic Boundaries: software rules, type checks, and permission locks must be enforced automatically rather than hoped for.

---
## Slide 4: Why the Modern Fix Works (Direct Cause)
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Writing clear checkable rules first, then running automated compilers, type checks, broad tests, and isolated test rooms on every edit catches mistakes before a human reads the change. Strict permission limits cap what any automated tool can touch without human approval.**

- What changed: Modern coding-agent pipelines add machine-checked authority maps, isolated replay cages, and formal property checks before a human ever inspects a patch.
- Direct cause: Automatic boundary checks reject illegal state transitions and unauthorized edits in seconds, shrinking the diff surface a human must understand.
- Physical reality: A bridge builder does not let inspectors eyeball ten times more blueprints; they run load equations and reject any span that fails the weight rule before review.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*Three-Angle Reality Check · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:ai-native-software-factories-and-vericoding`*

**Key signals across 10 pinned trends in this pillar.**

- Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills: Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront; CS146S Weeks 1–3 and our
- Context Engineering, Spec-Driven Dev & Authority Maps: Teams assume adding an AGENTS.md file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the oppos
- Agentic Code Review, Security Noise & The Understanding Bottleneck: Industry buys coding agents expecting linear delivery speedups, then hits a wall: doubling PR volume into a fixed human review que
- Coding Evals, Benchmark Contamination & Private Repo Regression Suites: Public coding leaderboards turned into a broken ruler: Lab 6 shows a contaminated specialist can score 77.9% on a leaky public sui

> **Speaker Notes:** Contrast what math proves with what labs ship and where real companies currently hit walls.

---
## Slide 6: Measured Verification: lab03_vericoding_authority_gates
*Repeatable CPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Machine-checked authority maps and property oracles intercept boundary defects before human review, sharply cutting escaped regressions.**

- injected defects: 25
- human only escaped: 10
- gate plus human escaped: 5
- escape reduction pct: 50.0

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: AgentOS — Verifier-Caged Software Factories & Bounded Execution
*Platform Architecture Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles—turning review from manual diff reading into verified invariant discharge.**

- Studio routes: /agents, /operations, /
- UI modules: @mehtama1234/signal-desk-ui/agent (Agent, Approve, Feedback, Rubric, TaskParts), @mehtama1234/signal-desk-ui/boards (AgenticAudit, AgenticBudget, AgenticKillSwitch, Bets)
- Failure mode avoided: Relying on probabilistic prompt-refusal guards instead of deterministic least-privilege tool locks.

> **Speaker Notes:** Connect the research findings directly to the live platform architecture.

---
## Slide 8: Where This Rule Holds — and Where It Stops
*Exact Boundary · No Analogies · ~2.0 min · Layout: `before_after` · Visual: `before_after:ai-native-software-factories-and-vericoding`*

**Direct cause-and-effect scope without metaphors or shortcuts.**

- Where this rule stops: Baggage rules are relatively static, whereas software invariants evolve as product requirements change.
- Condition that flips the answer: Automated gates only catch rules that have been specified; unstated product intent still requires human design review.
- Linked Stress Tests: 4 measured benchmarks

> **Speaker Notes:** State directly where the rule stops working—no analogies, just exact physical and logical boundaries.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:ai-native-software-factories-and-vericoding`*

**If adding authority maps and property checks fails to cut escaped defects by at least 20% or takes more time to maintain than it saves in review, the gate design fails.**

- Kill gate: K
- Kill gate: i
- Kill gate: l
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** State the exact falsification criterion clearly.

---
## Slide 10: Next Steps & Q&A (WP-04)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:boundary_constraint`*

**Full whitepaper: whitepapers/wp-04-ai-native-software-factories-and-vericoding.md**

- Read WP-04: Why Faster Code Generation Stalls Without Hard Checks and Authority Maps
- Inspect all 10 trend packets and 8 pinned papers
- Run Zero-GPU lab `lab03_vericoding_authority_gates` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
