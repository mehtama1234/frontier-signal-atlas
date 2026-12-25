# IO-Aware Tiled Attention & Roofline Bandwidth Limits in Long-Context Serving

- **Slug:** `io-aware-flash-attention-roofline` | **Year:** `2026` | **Lens:** `academia` | **Venue / Source:** Stanford CS336 / CMU 10-714 / MIT 6.5940 Systems Literature
- **Fundamental Limit:** `waiting_or_movement` | **North-Star OS:** `fabric-os`
- **Pinned Provenance:** `stanford-course-concepts-research/analysis/lectures/cme295-01.md` (`sha256:715a9984f5de`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Core Finding
1. **Core Claim:** Single-user decode and long-context attention are capped by off-chip HBM byte movement rather than arithmetic FLOPs.
2. **Mechanism Delta:** Tiles attention blocks inside fast on-chip SRAM so intermediate matrices never round-trip to slow HBM.
3. **What It Establishes:** Establishes that fusing memory-bound chip math steps and paging saved-context blocks cuts wall-clock latency proportionally to bytes avoided.
4. **What It Does Not Establish:** Does not remove compute saturation when batch sizes or dense prefills push arithmetic intensity past the chip ridge point.
5. **Product Implication:** Defines the core roofline planner equations inside FabricOS (`/fabric`).

## Linked Atlas Nodes
- **Themes:** `distributed_consensus_parallel_silicon_and_production_ai`, `efficient_ai_systems_and_hardware_codesign`, `representation_geometry_and_efficient_models`
- **Trends:** `attention-memory-movement-wall`, `io-aware-kernels-and-roofline-tiling`, `paged-kv-and-sparse-long-context-serving`
- **Collision Bets:** `roofline-fused-serving-with-idempotent-quorum-state`
