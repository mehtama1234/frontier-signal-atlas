---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI Clusters Stall on Memory Wires, Slow Cables, and Rack Power, Not Raw Math
## Moving numbers across chips and electrical racks limits real AI speed far more than multiplication

- Why separating prompt reading from word-by-word writing cuts serving worst-case wait time.
- How low-precision math, fused on-chip programs, and async host queues keep chips busy.
- Where datacenter power, liquid cooling, and network links set hard cluster ceilings.
- Practical infrastructure choices for teams operating at multi-chip scale.

<!-- Speaker Notes: Welcome to this session on AI infrastructure, distributed training, and live serving. Today we trace the physical limits inside chips, memory cables, and power racks that govern real AI speed. -->

---

# Reading Numbers From Chip Memory Takes Twenty Times Longer Than Multiplying Them

- Running or training a large model splits arithmetic across thousands of math chips linked by cables.
- Suppose a chip multiplies 1,000 numbers in 1 nanosecond, but fetching those numbers from main chip memory takes 20 nanoseconds.
- **Reading a long prompt** uses heavy math all at once. **Writing one word** waits on memory wires.
- If 1 slow chip or 1 screen-print command pauses a 1,000-chip group, 999 chips sit idle.
- Real speed comes from matching number sizes, memory trips, network overlaps, and rack power budgets.

<!-- Speaker Notes: Let us start from zero background. Most people think AI clusters wait on raw multiplication speed. In practice, clusters lose most of their time waiting on memory wires, network barriers, and rack power ceilings. -->

---

# 1. Splitting Prompt Reading From Word Writing Stops One Long Document From Stalling Twenty Chats

- **Problem:** One long user prompt can freeze word-by-word replies for every other user on the same server.
- **What Changes:** Serving systems split prompt reading and word writing onto separate chip pools linked by fast memory cables.
- **Concrete Math:** Suppose reading a 30,000-word prompt takes 400 milliseconds. Meanwhile, 20 active chats each need 1 word every 20 milliseconds. Putting both on 1 chip delays all 20 chats by 400 milliseconds. Splitting pools keeps chats at 20 milliseconds.
- **Why It Works:** Prompt reading fills math units, while word writing waits on memory wires. Separating them stops heavy reads from stalling live chats.
- **Hard Limit:** `waiting_or_movement` — mixing heavy math jobs with wire-bound word loops causes severe wait-time stalls on shared chips.
- **Disproof Test:** If shared chips match split pools in tail word delay under mixed 30,000-word prompts, splitting pools adds pure overhead.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Dedicated Prompt-Reading Compute Pool → High-Speed Saved-Prompt Wire Fabric → Dedicated Word-Writing Memory Pool.*

<!-- Speaker Notes: Reading a thirty-thousand-word prompt and writing one word at a time place opposite loads on hardware. Putting them on separate chip pools stops one heavy document upload from freezing twenty live chat sessions. -->

---

# 2. Async Practice Queues Keep Training Chips Busy Instead of Waiting Forty Seconds for Stragglers

- **Problem:** Training chips sit mostly idle during test-checked practice while waiting for slow verification checks to finish.
- **What Changes:** Stacks split answer generation and code checks onto serving chips. Finished examples stream asynchronously to training chips with bounded version lag.
- **Concrete Math:** Suppose 63 practice runs finish in 2 seconds. Meanwhile, 1 coding run takes 40 seconds. In lockstep mode, 63 workers sit idle for 38 seconds each, wasting 2,394 worker-seconds per round. Async queues keep trainers busy continuously.
- **Why It Works:** Training chips update weights nonstop instead of pausing while one long coding run finishes its unit tests.
- **Hard Limit:** `feedback_or_delay` — slow outlier runs starve lockstep barriers, yet letting model versions drift too far destabilizes updates.
- **Disproof Test:** If all practice runs took an equal 2 seconds with zero checker delay, or 1-step lag broke updates, async training would not win.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Serving Practice Pool + Test Locked test room → Async Queue → Continuous Weight Update Pool.*

<!-- Speaker Notes: When training models with verifiable tests, sixty-three runs may finish in two seconds while one run takes forty seconds. Decoupling generation from weight updates keeps training silicon busy while bounding version lag. -->

---

# 3. Small-Block Eight-Bit Scaling Halves Memory Traffic Without Crushing Small Numbers Under Rare Spikes

- **Problem:** Shrinking stored numbers to 8 bits or 4 bits cuts memory traffic, yet naive rounding causes training spikes and network stalls.
- **What Changes:** Training scales small blocks separately (`128x128` weight tiles and `1x128` live-value tiles) and overlaps cable transfers with active math.
- **Concrete Math:** Suppose 127 numbers sit between 0.1 and 2.0. Meanwhile, 1 rare spike equals 100. One shared scale crushes 0.1 down to 0. Splitting into small blocks keeps 0.1 accurate and halves memory bytes from 16 bits to 8 bits.
- **Why It Works:** Small block scales isolate rare spikes so math stays accurate. Overlapped scheduling hides cable wait time behind active multiplication.
- **Hard Limit:** `waiting_or_movement` — multi-thousand-chip training stalls on both off-chip memory traffic and cross-node expert routing cables.
- **Disproof Test:** If whole-table 8-bit scaling matched blockwise stability at 600-billion-weight scale and cross-node routing never stalled steps, co-design would be unnecessary.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — 128x128 Block-Scaled 8-Bit Tiles + Bidirectional Compute/Network Overlap Workflow.*

<!-- Speaker Notes: One giant outlier value fifty times larger than its neighbors ruins whole-table scaling. Scaling small blocks separately preserves small values while overlapping cable transfers with active math hides network waits. -->

---

# 4. Fusing Three Math Steps Inside Fast On-Chip Memory Cuts Main Memory Traffic Three Times

- **Problem:** Two programs running the exact same math equations can differ hugely in real speed on the exact same chip.
- **What Changes:** Frameworks merge separate step-by-step operations into fused, tile-scheduled on-chip routines that keep temporary numbers inside tiny fast on-chip memory.
- **Concrete Math:** Suppose 3 math steps each read and write a 100-megabyte table to main chip memory. Unfused code moves 600 megabytes across slow wires. One fused on-chip program moves only 200 megabytes, cutting memory traffic by 3 times.
- **Why It Works:** Fusing steps removes repeated round-trips to slower main chip memory, keeping fast matrix calculators fed nonstop.
- **Hard Limit:** `waiting_or_movement` — main chip memory speed grows far slower than calculator speed, so skipping off-chip reads drives real speedups.
- **Disproof Test:** If unfused standard operations matched fused on-chip programs in words per second on long prompts, custom step fusion would not matter.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Slow Main Chip Memory Bypassed → Fast On-Chip Tile Loop → Saturated Matrix Calculator.*

<!-- Speaker Notes: Writing temporary results out to main chip memory and reading them right back wastes precious wire speed. Fused on-chip routines keep temporary tiles inside tiny fast on-chip memory until all three steps finish. -->

---

# 5. Rack Power, Liquid Cooling, and Local Copper Cable Domains Cap Real Multi-Chip Cluster Speed

- **Problem:** Even as individual chips compute faster each year, giant clusters hit hard physical limits in electricity, heat, memory size, and cables.
- **What Changes:** Teams co-design sparse models and compact memory formats directly around rack power limits, liquid cooling loops, and high-speed chip links.
- **Concrete Math:** Suppose 1 rack draws 100 kilowatts and holds 72 chips linked by fast local copper. Adding a second rack forces traffic over optical links that are 4 times slower, capping group speed unless model traffic fits inside 1 rack.
- **Why It Works:** Matching model traffic to physical rack power and fast local links raises words per watt and avoids slow cross-hall cable drops.
- **Hard Limit:** `boundary_constraint` — no software patch can bypass a missing electrical substation, an overheated rack, or a saturated copper link.
- **Disproof Test:** If expanding a cluster 10 times scaled speed linearly with zero power, cooling, or cable redesigns, datacenter limits would not bind.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Electrical Power Feed + Liquid Cooling Pipes → Dense Rack Links → Slow Cross-Hall Optical Link.*

<!-- Speaker Notes: At massive scale, AI infrastructure is a physical power and heat problem. Rack electricity, liquid cooling capacity, and high-speed cable domains determine which model designs can actually run. -->

---

# 6. Compiled Async Host Queues Stop One Screen Printout From Stalling One Thousand Training Chips

- **Problem:** Printing one single number to the host screen inside a training loop can stall 1,000 AI chips at once.
- **What Changes:** Systems compile whole math graphs, queue future steps asynchronously from the host processor, and schedule cross-chip transfers explicitly with `shard_map`.
- **Concrete Math:** Suppose each training step takes 5 milliseconds. Meanwhile, pausing to print 1 number to the host processor adds a 2-millisecond stall. Printing every step wastes 200 milliseconds over 100 steps. Logging once every 50 steps wastes only 4 milliseconds.
- **Why It Works:** Queuing work ahead keeps chip workflows full. Explicit transfer placement overlaps network sync with math instead of triggering silent stalls.
- **Hard Limit:** `feedback_or_delay` — forcing chips to pause and wait for host processor feedback drains the execution queue and wastes cluster time.
- **Disproof Test:** If step-by-step host printing matched compiled async dispatch with overlapped transfers in a 100-step test, dispatch delay is not the cause.
- **Evidence Pin:** `jax-ml-scaling-book-concepts-research` | `deploying` | `sha256:b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a`

*Visual Cue: 2.5D Isometric Cutaway — Async Host Queue → Compiled Graph Execution Stream → Overlapped `shard_map` Network Transfer.*

<!-- Speaker Notes: A single synchronous print statement forces the entire chip cluster to drain its queue and talk back to the host processor. Compiling the graph and queuing steps asynchronously keeps the silicon working nonstop. -->

---

# Over Three to Five Years, Split Pools and Four-Bit Math Shift Limits Onto Grid Power

- **Milestones:** Split prompt-reading and word-writing pools become default, while 4-bit block-scaled math and optical chip links enter main racks.
- **Limits That Move Next:** Memory wire limits (`waiting_or_movement`) shrink inside each rack, while electrical substations and cooling pipes (`boundary_constraint`) stay hard ceilings.
- **Concrete Math:** Suppose a rack holds 100 kilowatts. Cutting energy per reply from 10 joules to 2 joules multiplies replies per rack by 5x.
- **What Settles the Debate:** Measure steady live words per watt across 72-chip racks under mixed 30,000-word prompts and short chats.
- **What Stalls:** Brute-force giant clusters without local rack fit or overlap scheduling stall behind slow cross-hall cables and long utility waitlists.

*Visual Cue: 2.5D Isometric Cutaway — 100-Kilowatt Liquid-Cooled Rack Shifting From 10-Joule Replies to 2-Joule Optical-Linked Replies.*

<!-- Speaker Notes: Over the next three to five years, split serving pools and 4-bit block scaling move from rare custom code into standard cluster defaults. Raw chip math keeps growing, so electrical power per rack and optical link speed decide which system designs survive. -->

---

# Raising Chip Busy Time From 25% to 75% Cuts Live Serving Bills by Two-Thirds

- **Who Pays:** Cloud providers, large software platforms, and company teams running high-volume live chat, search, and code generation services.
- **Plain Unit Economics:** Suppose serving 1,000,000 replies costs $200 in chip rent at 25% utilization. Reaching 75% utilization cuts that bill to $67.
- **Where Durable Value Sits:** Open serving engines handle basic routing, while durable value sits in automated workload schedulers, power-aware compilers, and fast memory fabrics.
- **Build vs. Buy:** Most application teams should buy managed split-pool serving. Only multi-million-dollar cluster buyers gain from writing custom chip math loops.
- **Concrete Product Wedges:** Automated rack-power workload routers, zero-stall host profilers, and drop-in saved-prompt memory caches for long-document company chat.

*Visual Cue: 2.5D Isometric Cutaway — Cloud Billing Meter Dropping From $200 to $67 Per Million Replies via Automated Workload Routing.*

<!-- Speaker Notes: Commercial value shifts away from hand-tuned one-off scripts toward automated scheduling and memory-fabric software. Raising cluster utilization from twenty-five percent to seventy-five percent cuts live serving bills by two-thirds without buying a single extra chip. -->

---

# All Six Infrastructure Briefs Remain Unapproved Drafts Without Live Cluster Measurements Attached

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All sections remain in draft awaiting human review until independent human sign-off.
- **No Attached Live Cluster Measurements:** All infrastructure trade-offs derive from pinned source briefs and repeatable scaling analysis, not live cluster live measurements.
- **Pinned Anchor Repositories:** `frontier-signal-atlas` and `jax-ml-scaling-book-concepts-research`.
- **Full Source Record:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded verified source fingerprint.

<!-- Speaker Notes: Every infrastructure mechanism on these slides is pinned to its repository source hash and stays at claims_allowed: false until independent human review. Thank you. -->
