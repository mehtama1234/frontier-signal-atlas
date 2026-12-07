# Paper Finding: Zero-False-Positive Formal Property Oracles for High-Risk Agent Diffs

- **Slug:** `formal-property-oracles-vericoding` | **Year:** `2026` | **Lens:** `academia` | **Venue / Source:** CS146S & Topology/Verification Neuro-Symbolic Coding Literature
- **Fundamental Limit:** `boundary_constraint` | **North-Star OS:** `agent-os`, `atlas-os`
- **Pinned Provenance:** `stanford-cs146s-modern-software-dev-concepts-research/analysis/why-ladder/formal-verification-types-neuro-symbolic-code.json` (`sha256:7fd1eb790c99`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Encoding core state-machine invariants as executable property oracles lets coding agents self-repair before a human ever reads the PR.
2. **Mechanism Delta:** Pairs LLM patch generation with formal invariant/property checkers (Dafny/Verus/Hypothesis) that emit concrete counterexamples.
3. **What It Establishes:** Establishes that deterministic counterexamples cut human review time sharply on retry and idempotency state machines.
4. **What It Does Not Establish:** Does not establish low authoring cost for UI-heavy or loosely specified business logic.
5. **Product Implication:** Defines the verification oracle contract for high-risk AgentOS state transitions.

## Linked Atlas Nodes
- **Themes:** `ai_native_software_engineering`, `scientific_discovery_and_structure_recovery`
- **Trends:** `formal-verification-types-neuro-symbolic-code`, `automated-conjecture-verification`
- **Collision Bets:** `formal-property-oracles-for-coding-agents`
