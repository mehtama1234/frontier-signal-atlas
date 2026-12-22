# Paper Finding: Disaggregated Prefill/Decode Pools & Shared Prefix KV-Cache Fabrics

- **Slug:** `disaggregated-prefill-decode-kv-fabric` | **Year:** `2026` | **Lens:** `industrial_lab` | **Venue / Source:** AI Infrastructure Serving & Async RLVR Systems Literature
- **Fundamental Limit:** `waiting_or_movement` | **North-Star OS:** `fabric-os`
- **Pinned Provenance:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`, `selected_sections_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Separating compute-heavy prompt prefill from memory-bound token decode stops long repo prompts from stalling interactive streams.
2. **Mechanism Delta:** Routes prefills and decodes to specialized worker pools connected by a shared prefix KV cache and regime-aware router.
3. **What It Establishes:** Establishes that shared prefix caches eliminate repeated 32K prompt prefills across parallel coding-agent rollouts.
4. **What It Does Not Establish:** Does not establish universal gains when interconnect bandwidth makes KV transfer latency exceed >15 ms.
5. **Product Implication:** Guides FabricOS serving topology recommendations and RooflineOS Mission Control handoffs.

## Linked Atlas Nodes
- **Themes:** `ai_infrastructure_training_and_serving`, `autonomous_software_factories_and_ops`, `efficient_ai_systems_and_hardware_codesign`
- **Trends:** `disaggregated-prefill-decode-kv-fabrics`, `speculative-decoding-and-disaggregated-serving`, `coding-agent-inference-cache-speculative-economics`
- **Collision Bets:** `disaggregated-rlvr-kv-fabric-co-design`, `efficient-serving-disaggregation-speculation`
