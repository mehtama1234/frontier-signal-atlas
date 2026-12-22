# Paper Finding: Token-In-Token-Out (TITO) Verified Trace Logging Into Bounded-Staleness Async RL

- **Slug:** `tito-async-rl-harness-flywheel` | **Year:** `2026` | **Lens:** `industrial_lab` | **Venue / Source:** CMU 11-768 AI Agents & Agentic RL Infrastructure Literature
- **Fundamental Limit:** `waiting_or_movement` | **North-Star OS:** `agent-os`, `fabric-os`
- **Pinned Provenance:** `cmu-11768-ai-agents-concepts-research/analysis/why-ladder/async_grpo_stragglers_and_prefix_trees.json` (`sha256:17ab3e88da55`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Logging exact token-level tool traces from executable FAIL_TO_PASS tasks lets bounded-staleness async RL distill harness skills directly into weights.
2. **Mechanism Delta:** Preserves exact token trajectories and importance weights across asynchronous rollout workers with staleness caps.
3. **What It Establishes:** Establishes solve-rate gains and per-task token reductions over static prompt-patched harnesses.
4. **What It Does Not Establish:** Does not establish stability when policy staleness exceeds bounded importance-sampling caps.
5. **Product Implication:** Connects AgentOS verified run logs to FabricOS post-training compute plans.

## Linked Atlas Nodes
- **Themes:** `ai_infrastructure_training_and_serving`, `end_to_end_ai_agents_systems_safety_and_trust`
- **Trends:** `agentic-rl-systems-tito-async`, `harness-vs-weights-migration`, `async-rlvr-post-training-infra`
- **Collision Bets:** `harness-to-weights-async-rl-flywheel`
