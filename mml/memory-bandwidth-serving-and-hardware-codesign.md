# Why Moving Data Costs More Time Than Doing the Math on Modern Chips

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** wires, memory, trip, batch, wait

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why do fast computer chips spend most of their time waiting when writing one word at a time?

Doing math inside a chip is fast, while hauling stored numbers over wires from main memory is slow. When a chip writes one word at a time, it spends almost every beat waiting on that memory trip instead of doing math. Splitting reading from writing and grouping work into a batch cuts wasted waiting.

## 5-Rung Why-Ladder (Fundamental Limit: `waiting_or_movement`)
1. **What changed:** Modern serving stacks combine memory-bound compute routines, compress weights to low bit-widths, separate prompt reading from word-by-word writing, and reuse shared prefix caches.
2. **Why it helps:** Fusing operations keeps intermediate values in fast on-chip memory, and sharing prefix caches eliminates repeated reads of the same long prompt across parallel workers.
3. **Why that matters:** It relieves the waiting_or_movement wall where off-chip memory traffic dictates wall-clock latency long before compute units saturate.
4. **Simple picture:** Hauling billions of stored numbers across wires from main chip memory takes far longer than multiplying them inside the processor, leaving fast math circuits idle on single-word replies.
5. **What would disprove it:** If doubling arithmetic speed while holding memory bandwidth fixed cuts single-user word-step latency by nearly half, memory movement is not the bottleneck.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Carrying a full crate of parts to a workbench once instead of walking back to the storage room for every single screw.
- **Where the analogy breaks:** Chip memory has strict byte capacities, so overflowing on-chip scratchpad forces extra trips that a physical workbench rarely punishes as sharply.
- **Boundary / counterexample:** At very large batch sizes or long dense prefills, arithmetic units saturate first and memory compression stops speeding up execution.
- **Transfer puzzle:** A warehouse robot can pick 100 items per minute once at a bin, but takes 40 seconds to drive between aisles. Management buys a robot arm that picks 200 items per minute. *Why does order throughput barely change, and what operational change actually speeds it up?*
  - *Strong answer:* Identifies aisle travel as the binding movement limit and recommends batching orders per aisle or caching popular items near packing stations.
  - *Common misconception:* Assumes doubling the arm speed will double total warehouse throughput.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Roofline Model** (Comparing math speed against shelf-trip speed to see which caps throughput.), **IO-Aware Fused Compute Routine (on-chip tiled attention)** (Keeping intermediate table entries on the fast counter instead of writing them back to the shelf.), **Disaggregated Prefill/Decode** (Giving prompt-reading and word-by-word writing separate lanes so neither stalls the other.)
- **Source:** `research/deep-surveys/memory-bandwidth-serving-and-hardware-codesign.md` (SHA-256: `d0c3ef5d9b9350be…`)
- **What proof does not establish:** Analytical roofline and zero-GPU latency models do not replace silicon-specific profiling across custom interconnect topologies.
