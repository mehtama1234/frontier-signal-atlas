# Paper Finding: Verifier-Filtered Synthetic Data & Episodic Memory Against Model Collapse

- **Slug:** `continual-memory-vs-model-collapse` | **Year:** `2026` | **Lens:** `industrial_lab` | **Venue / Source:** Stanford CS329A / CS329H Data Provenance & Continual Learning Literature
- **Fundamental Limit:** `sample_support` | **North-Star OS:** `atlas-os`, `agent-os`
- **Pinned Provenance:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`, `selected_sections_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Recursively training on unfiltered synthetic outputs erases tail facts, while verifier-gated episodic memory preserves fresh grounding with clear provenance.
2. **Mechanism Delta:** Gates every synthetic trace and episodic memory write on executable verification and SHA-256 provenance tracking.
3. **What It Establishes:** Establishes that filtering synthetic data through hard checks prevents tail-distribution collapse across generations.
4. **What It Does Not Establish:** Does not eliminate provenance drift when upstream human preference distributions shift silently.
5. **Product Implication:** Governs the AtlasOS-to-AgentOS closed-loop data flywheel.

## Linked Atlas Nodes
- **Themes:** `data_flywheels_continual_learning_and_memory`
- **Trends:** `verifier-filtered-synthetic-data-vs-collapse`, `continual-learning-and-episodic-agent-memory`, `preference-data-drift-and-data-provenance`
- **Collision Bets:** `verifier-gated-continual-memory-flywheels`
