---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI Infrastructure, Distributed Training & Inference Serving
## A Zero-Background, First-Principles Keynote (Topic 13)

- **6** source-pinned frontier subtopics across serving pools, async training, low-precision math, chip kernels, datacenter walls, and host dispatch
- **Anchor Repos:** `frontier-signal-atlas`, `jax-ml-scaling-book-concepts-research`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome to Topic 13 on AI infrastructure, distributed training, and inference serving. Today we trace the physical limits inside chips, memory cables, and power racks that determine how fast modern AI systems actually run. -->

---

# Start From Zero: Where Time Actually Goes Inside an AI Cluster

- Running or training a large model splits work across thousands of specialized chips connected by cables.
- Inside each chip, multiplying numbers is very fast, while moving numbers from memory or across cables is slow.
- **Reading a long prompt** uses heavy math all at once, while **writing one word** waits on memory wires.
- If one slow chip or one screen-print command pauses the group, thousands of other chips sit idle.
- Real speed comes from matching math formats, memory trips, network overlaps, and power budgets together.

<!-- Speaker Notes: Let us start from zero background. Most people think AI clusters are limited by raw multiplication speed. In practice, clusters lose most of their time waiting on memory wires, network barriers, and physical power and cooling ceilings. -->

---

# 1. Disaggregated Prefill/Decode Serving & KV-Cache Fabrics

- **Problem:** One long user prompt can freeze word-by-word replies for every other user sharing the same AI server.
- **What Changes:** Serving systems split prompt reading (prefill) and word writing (decode) onto separate chip pools linked by fast memory-transfer fabrics.
- **Why It Works:** Prompt reading fills math units while word writing waits on memory wires, so separating them stops long prompts from stalling active chats.
- **Hard Limit:** `waiting_or_movement` — mixing heavy math jobs with wire-bound word loops causes severe wait-time interference on shared chips.
- **Disproof Test:** If colocated prefill and decode match split pools in tail word latency under mixed 32K prompts, splitting pools adds pure overhead.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Dedicated Prefill Compute Pool → High-Speed KV-Cache Wire Fabric → Dedicated Decode Memory Pool.*

<!-- Speaker Notes: Reading a thirty-thousand-word prompt and writing one word at a time have completely opposite hardware needs. Putting them on separate chip pools stops one heavy document upload from freezing every live chat session. -->

---

# 2. Asynchronous & Disaggregated RLVR Post-Training Infrastructure

- **Problem:** Training chips sit mostly idle during reasoning-model practice while waiting for slow verification checks to finish.
- **What Changes:** Stacks split answer generation and verification onto serving chips, feeding finished traces asynchronously to training chips with bounded version lag.
- **Why It Works:** Training chips process verified examples continuously instead of stalling while one long 32K-token coding run finishes its unit tests.
- **Hard Limit:** `feedback_or_delay` — slow outlier runs starve synchronous training barriers, yet letting model versions drift too far destabilizes updates.
- **Disproof Test:** If all practice runs had equal short lengths with zero checker delay, or 1-step lag diverged updates, async training would not win.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Serving Rollout Pool + Verifier Sandbox → Async Queue → Continuous Policy Update Pool.*

<!-- Speaker Notes: When training models with verifiable tests, one run finishes in two seconds and another takes forty seconds. Decoupling generation from weight updates keeps training silicon busy as long as version lag stays tightly bounded. -->

---

# 3. FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training

- **Problem:** Shrinking stored numbers to 8 bits or 4 bits speeds up math, yet naive rounding causes training spikes and network stalls.
- **What Changes:** Training uses small-block FP8 scaling (`128x128` weight tiles and `1x128` activation tiles) paired with overlapped compute and cross-node transfers.
- **Why It Works:** Small block scales isolate rare giant numbers so math stays accurate, while bidirectional scheduling hides network wait time behind active math.
- **Hard Limit:** `waiting_or_movement` — multi-thousand-chip training stalls on both off-chip memory traffic and cross-node expert routing cables.
- **Disproof Test:** If whole-tensor FP8 matched blockwise stability at 600B+ scale and cross-node routing never stalled steps, co-design would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — 128x128 Block-Scaled FP8 Tiles + Bidirectional Compute/Network Overlap Pipeline.*

<!-- Speaker Notes: You cannot scale a whole giant matrix by one single number when a few outlier values are fifty times larger than the rest. Scaling small blocks separately protects precision while overlapping cable transfers with active math hides network waits. -->

---

# 4. Hardware-Aware GPU Kernels & ML Compiler Stacks

- **Problem:** Two programs running the exact same mathematical equations can differ hugely in real speed on the exact same chip.
- **What Changes:** Frameworks replace separate step-by-step operations with fused, tile-scheduled kernels that keep live temporary numbers inside tiny fast on-chip memory.
- **Why It Works:** Fusing steps eliminates repeated round-trips to slower main chip memory, keeping the fast matrix calculators fed continuously.
- **Hard Limit:** `waiting_or_movement` — main chip memory speed grows far slower than calculator speed, so skipping off-chip reads drives real speedups.
- **Disproof Test:** If unfused standard tensor ops matched fused on-chip kernels in tokens per second on long prompts, custom kernel fusion would not matter.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Slow Off-Chip HBM Bypassed → Fast On-Chip SRAM Tile Loop → Saturated Matrix Calculator.*

<!-- Speaker Notes: Every time a naive program writes a temporary result out to main chip memory and reads it right back, it wastes precious wire bandwidth. Fused kernels keep those temporary tiles inside tiny fast on-chip memory until the whole block finishes. -->

---

# 5. Datacenter Power, Cooling, HBM & Interconnect Walls

- **Problem:** Even as individual chips compute faster every year, giant clusters hit hard physical walls in electricity, heat, memory size, and cables.
- **What Changes:** Teams co-design sparse models and compact memory formats directly around rack power limits, liquid cooling loops, and high-speed chip links.
- **Why It Works:** Matching model math to physical rack power and fast local links raises tokens per watt and avoids slow cross-building cable cliffs.
- **Hard Limit:** `boundary_constraint` — no software patch can bypass a missing electrical substation, an overheated rack, or a saturated copper link.
- **Disproof Test:** If expanding a cluster ten times scaled speed linearly with zero power, cooling, or cable redesigns, datacenter walls would not bind.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Electrical Power Feed + Liquid Cooling Manifold → Dense Rack Links → Cross-Hall Optical Cliff.*

<!-- Speaker Notes: At massive scale, AI infrastructure stops being purely a software problem. Rack power delivery, liquid cooling capacity, and high-speed link domains are hard physical walls that shape which model architectures can actually run. -->

---

# 6. Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap

- **Problem:** Printing one single number to the host screen inside a training loop can stall a thousand AI chips at once.
- **What Changes:** Systems compile whole computation graphs, queue future steps asynchronously from the host CPU, and schedule cross-chip transfers explicitly with `shard_map`.
- **Why It Works:** Queuing work ahead keeps chip pipelines full, while explicit transfer placement overlaps network communication with math instead of triggering silent stalls.
- **Hard Limit:** `feedback_or_delay` — forcing accelerators to pause and wait for host CPU feedback drains the execution queue and wastes cluster time.
- **Disproof Test:** If eager per-step host printing matched compiled async dispatch with overlapped transfers in a 100-step benchmark, dispatch delay is not the cause.
- **Evidence Pin:** `jax-ml-scaling-book-concepts-research` | `deploying` | `sha256:b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a`

*Visual Cue: 2.5D Isometric Cutaway — Async Host CPU Queue → Compiled Graph Execution Stream → Overlapped `shard_map` Network Transfer.*

<!-- Speaker Notes: A single synchronous print statement forces the accelerator cluster to drain its queue and send a number back to the host CPU. Compiling the graph and queuing steps asynchronously keeps the silicon working nonstop. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 6 subtopics remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Attached Live GPU Cluster Measurements:** All infrastructure trade-offs derive from pinned source briefs and deterministic scaling analysis, not live cluster telemetry.
- **Pinned Anchor Repositories:** `frontier-signal-atlas` and `jax-ml-scaling-book-concepts-research`.
- **Full Provenance:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: Every infrastructure mechanism on these slides is pinned to its repository source hash and stays at claims_allowed: false until independent human review. Thank you. -->
