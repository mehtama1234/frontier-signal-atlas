# DECK-03: AgentOS: Verifier-Guided Software Factories & Safe Tool Execution

> **Enforcing Hard Boundaries, Small Blast Radius & Incentive-Aligned Multi-Agent Rules**
> **Audience:** Software Engineering, Agent Platform & Security Teams · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: AgentOS: Verifier-Guided Software Factories & Safe Tool Execution
*Conference Track Talk · 25 Minutes · DECK-03 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Enforcing Hard Boundaries, Small Blast Radius & Incentive-Aligned Multi-Agent Rules**

- Binding Fundamental Limit: Boundary Constraint
- Covers 2 SOTA themes & 10 evidence-pinned trends
- Backed by Zero-GPU lab `lab03_vericoding_authority_gates` & 8 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce AgentOS: Verifier-Guided Software Factories & Safe Tool Execution for Software Engineering, Agent Platform & Security Teams. State the plain question immediately.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:boundary_constraint`*

**Why does generating code ten times faster still leave engineering teams stuck waiting to ship safely?**

- Coding agents can write thousands of lines in minutes, flooding human reviewers with plausible changes that hide subtle edge-case bugs. Faster code writing alone shifts the bottleneck to broken releases and review fatigue.
- Human eyes miss silent contract breaks when diffs are huge and tests only check the happy path. Without hard machine checks and small blast-radius limits, one bad edit can corrupt live data or production systems.
- Everyday words: draft, gate, map, cage, proof

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Wall
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:ai-native-software-factories-and-vericoding`*

**Five causal steps with zero circular words.**

- Why 1: Why does generating code ten times faster not automatically ship reliable software ten times faster? -> Unchecked code shifts the time cost from typing into debugging, review, and incident recovery.
- Why 2: Why do human code reviewers miss bugs inside clean-looking agent patches? -> Plausible syntax hides broken assumptions across files, and human attention drops on large diffs.
- Why 3: Why do simple example tests fail to catch agent shortcuts? -> An agent can satisfy three narrow unit tests while breaking unlisted edge cases or security rules.
- Why 4: Why must code agents run inside strict sandboxes with narrow permissions? -> A single stray shell command or migration script can cause irreversible damage outside the repo.

> **Speaker Notes:** Land on Why 5: The Hard Boundary Constraint: software invariants, type contracts, and blast-radius airlocks must be enforced mechanically rather than hoped for.

---
## Slide 4: Why the Modern SOTA Mechanism Works
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Writing machine-checkable specs first, running compilers, type checkers, property tests, and isolated sandboxes on every edit filters defects before a human ever reads the diff. Authority gates cap what an agent can touch without approval.**

- What changed: Modern coding-agent pipelines add machine-checked authority maps, isolated replay cages, and formal property checks before a human ever inspects a patch.
- Causal mechanism: Automatic boundary checks reject illegal state transitions and unauthorized edits in seconds, shrinking the diff surface a human must understand.
- Physical picture: A bridge builder does not let inspectors eyeball ten times more blueprints; they run load equations and reject any span that fails the weight rule before review.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*3-Lens SOTA Triangulation · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:ai-native-software-factories-and-vericoding`*

**Key signals across 10 pinned trends in this pillar.**

- Agent Harnesses, Tool Ergonomics & Progressive-Disclosure Skills: Industry initially treated MCP as a universal plug-and-play bus by exposing raw vendor endpoints upfront; CS146S Weeks 1–3 and our
- Context Engineering, Spec-Driven Dev & Authority Maps: Teams assume adding an AGENTS.md file automatically fixes context errors, yet CS146S Week 6's Switchyard codebase proves the oppos
- Agentic Code Review, Security Noise & The Understanding Bottleneck: Industry buys coding agents expecting linear delivery speedups, then hits a wall: doubling PR volume into a fixed human review que
- Coding Evals, Benchmark Contamination & Private Repo Regression Suites: Public coding leaderboards turned into a broken ruler: Lab 6 shows a contaminated specialist can score 77.9% on a leaky public sui

> **Speaker Notes:** Contrast what theorems prove with what labs ship and where production teams currently hit walls.

---
## Slide 6: Measured Verification: lab03_vericoding_authority_gates
*Deterministic Zero-GPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Machine-checked authority maps and property oracles intercept boundary defects before human review, sharply cutting escaped regressions.**

- injected defects: 25
- human only escaped: 10
- gate plus human escaped: 5
- escape reduction pct: 50.0

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: AgentOS — Verifier-Caged Software Factories & Bounded Execution
*Platform North Star Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Runs autonomous coding and operations agents inside least-privilege tool locks, authority maps, immutable replay cages, and formal property oracles—turning review from manual diff reading into verified invariant discharge.**

- Studio routes: /agents, /operations, /
- signal-desk-ui modules: @mehtama1234/signal-desk-ui/agent (Agent, Approve, Feedback, Rubric, TaskParts), @mehtama1234/signal-desk-ui/boards (AgenticAudit, AgenticBudget, AgenticKillSwitch, Bets)
- Anti-pattern avoided: Relying on probabilistic prompt-refusal guards instead of deterministic least-privilege tool locks.

> **Speaker Notes:** Connect the research findings directly to the production platform architecture and Signal-Desk UI boards.

---
## Slide 8: Everyday Mental Model — And Where It Stops
*Analogy & Honest Boundary · ~2.0 min · Layout: `before_after` · Visual: `before_after:ai-native-software-factories-and-vericoding`*

**Every analogy illuminates a mechanism and hides a limit.**

- Familiar situation: Airport baggage scanners automatically flag prohibited items so human officers only open flagged bags instead of hand-searching every suitcase.
- What the analogy does NOT preserve: Baggage rules are relatively static, whereas software invariants evolve as product requirements change.
- Linked Collision Bets: 4 measured bets

> **Speaker Notes:** Explicitly call out what the analogy does not preserve—this prevents audience over-generalization.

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
