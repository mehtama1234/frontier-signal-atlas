# Paper Finding: Verifiable-Reward RL vs. Learned Preference Hacking in Multi-Step Reasoning

- **Slug:** `rlvr-verifiable-rewards-reasoning` | **Year:** `2026` | **Lens:** `industrial_lab` | **Venue / Source:** rl-first-principles & CS329A Verifiable Reasoning Literature
- **Fundamental Limit:** `incentive_or_proxy_gap` | **North-Star OS:** `atlas-os`, `agent-os`
- **Pinned Provenance:** `rl-first-principles/source-passes/deepseek-r1.md` (`sha256:37589fc96076`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Replacing soft learned preference judges with executable binary checks prevents best-of-N search from exploiting grader loopholes.
2. **Mechanism Delta:** Moves reward supervision from a learned proxy scorer to deterministic unit-test and proof-checker execution.
3. **What It Establishes:** Establishes that verifier-gated rollouts keep true pass rate rising as search budget scales where noisy proxy judges peak and fall.
4. **What It Does Not Establish:** Does not establish how to build zero-false-positive binary checks for open-ended creative or subjective policy tasks.
5. **Product Implication:** Powers AtlasOS Meaning-Review gating and AgentOS verifier-caged execution loops.

## Linked Atlas Nodes
- **Themes:** `test_time_compute_and_self_improvement`
- **Trends:** `rlvr-verifiable-reasoning`, `verifier-proxy-hacking`, `test-time-search-coverage`
- **Collision Bets:** `memory-bounded-test-time-search`, `verifier-gated-continual-memory-flywheels`
