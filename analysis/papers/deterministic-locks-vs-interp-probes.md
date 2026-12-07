# Paper Finding: Least-Privilege Deterministic Tool Locks vs. Mechanistic Activation Probes

- **Slug:** `deterministic-locks-vs-interp-probes` | **Year:** `2026` | **Lens:** `industrial_lab` | **Venue / Source:** AI Safety, Mechanistic Interpretability & Agent Sandboxing Literature
- **Fundamental Limit:** `information` | **North-Star OS:** `agent-os`, `atlas-os`
- **Pinned Provenance:** `ai-safety-mechanistic-interp-concepts-research/analysis/why-ladder/causal-activation-patching.json` (`sha256:0bebfa68c7ba`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Hard permission boundaries guarantee zero unauthorized tool execution, whereas activation probes remain secondary monitors requiring strict false-alarm calibration.
2. **Mechanism Delta:** Separates hard capability enforcement (scoped credentials/sandboxes) from probabilistic causal-patched internal monitoring.
3. **What It Establishes:** Establishes 0% unauthorized tool execution under hard locks while flagging probe false-refusal calibration as an active WATCH bottleneck.
4. **What It Does Not Establish:** Does not solve semantic misuse inside already-authorized read-only queries.
5. **Product Implication:** Mandates hard least-privilege boundaries in AgentOS and AtlasOS security policies.

## Linked Atlas Nodes
- **Themes:** `end_to_end_ai_agents_systems_safety_and_trust`, `preference_alignment_interpretability_and_safety`
- **Trends:** `superposition-saes-and-causal-patching`, `defense-in-depth-and-elicitation-evals`, `agentic-sandboxing-credentials-monitoring`
- **Collision Bets:** `interpretability-probes-vs-deterministic-locks`
