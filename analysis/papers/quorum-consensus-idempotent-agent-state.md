# Paper Finding: Idempotent Raft Quorum Ledgers for Lossy Multi-Step Agent State

- **Slug:** `quorum-consensus-idempotent-agent-state` | **Year:** `2026` | **Lens:** `academia` | **Venue / Source:** MIT 6.5840 Distributed Systems & Parallel Silicon Literature
- **Fundamental Limit:** `information` | **North-Star OS:** `fabric-os`, `agent-os`
- **Pinned Provenance:** `mit-65840-distributed-systems-concepts-research/analysis/why-ladder/raft-majority-quorum-split-brain.json` (`sha256:311e8eda33b8`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Stamping every external agent mutation with an idempotency key inside a Raft quorum ledger eliminates duplicate side effects under packet drops.
2. **Mechanism Delta:** Commits external tool intents through an append-only quorum log before execution so retries replay the recorded receipt.
3. **What It Establishes:** Establishes 0 duplicate external mutations under 15% packet drop with <10% quorum latency overhead.
4. **What It Does Not Establish:** Does not protect external third-party APIs that lack idempotency keys or compensating rollback semantics.
5. **Product Implication:** Directly backs AgentOS durable run event ledgers and FabricOS state guarantees.

## Linked Atlas Nodes
- **Themes:** `distributed_consensus_parallel_silicon_and_production_ai`
- **Trends:** `quorum-consensus-idempotency-and-agent-state`, `sharded-training-and-surface-to-volume-locality`
- **Collision Bets:** `roofline-fused-serving-with-idempotent-quorum-state`
