---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Distributed Consensus, Parallel Silicon & Production AI Assurance
## A plain-words slide deck on one frontier topic (`distributed_consensus_parallel_silicon_and_production_ai`)

This deck explains how live AI services run across many chips and servers without losing speed, data or correctness. It is for anyone who runs, pays for or depends on such a service, with or without a technical background. You will learn where chips wait on memory, how servers agree on one record, and which checks catch silent failures after launch.

- **Subtopics in this deck:** 4 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 2
  - Feedback or Delay Limit (`feedback_or_delay`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 3
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Distributed Consensus, Parallel Silicon & Production AI Assurance. It holds 4 subtopics (Measured). They draw on 4 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Distributed Consensus, Parallel Silicon & Production AI Assurance

### Plain-English Topic Primer (Zero Background Needed)

Production AI services run across many chips and servers at once. They must handle flaky networks, retries and shifting user traffic. This topic covers how to arrange reads from chip memory. It covers how to keep shared state in step across machines, so a retried action never runs twice. It also covers how to test live models on narrow groups of users. A small mismatch between training data and live data can silently break a service. So can a single uncoordinated retry. Dependable systems combine memory layouts fitted to the hardware, strict majority-vote state logs and constant real-world checks.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | IO-Aware Kernels, Cache Tiling & Operator Fusion at the Roofline | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Sharded State Parallelism, Amdahl Ceilings & Surface-to-Volume Locality | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 3 | Majority-Vote Consensus, Idempotency Keys & Linearizable Agent State | `inflecting` | Information Limit (`information`) |
| 4 | Production AI Assurance: Feature Parity, Sliced Evals & Exploration Loops | `deploying` | Feedback or Delay Limit (`feedback_or_delay`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`stanford-cs336-lm-from-scratch-concepts-research`, `stanford-cs149-parallel-computing-concepts-research`, `mit-65840-distributed-systems-concepts-research`, `cmu-mlip-ai-engineering-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 4 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (4 terms)

| Word or term | What it means |
| --- | --- |
| `raft` | A majority-vote coordination rule across servers that keeps an ordered log of actions consistent even when machines crash or messages retry. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `idempotent` | An operation that produces the exact same end state whether a flaky network runs it once or retries it several times. |
| `mcp` | Model Context Protocol, a standard typed interface that lets an AI agent call external tools and data sources under explicit schemas. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 4: IO-Aware Kernels, Cache Tiling & Operator Fusion at the Roofline
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `stanford-cs336-lm-from-scratch-concepts-research` | `claims_allowed: false`

- **What this is:** A kernel is a small program that runs one math step on an AI chip. An IO-aware kernel is written to cut how often data moves between the chip's large slow memory and its small fast memory. The roofline is a chart of the two speed limits: math speed and memory speed.
- **Why It Is a Problem:** Reordering the same additions and multiplications into fused blocks can make an AI chip run about ten times faster. The math stays the same. Only the data movement changes.
- **When This Answer Flips:** If a block grows too large for fast on-chip memory, numbers spill back to slow memory. The speedup then vanishes.
- **What teams change:** Teams used to run each step as its own kernel and write large in-between results back to main chip memory. Now they fuse chains of simple steps into one kernel. SRAM is the small fast memory inside the chip. Teams split attention and matrix multiplication into tiles that fit in SRAM and in registers.
- **Why the Mechanism Works:** Each block is loaded once and reused B times while it sits in fast memory. Attention scores stay on the chip instead of going out to main memory. The source reports this cuts slow memory traffic by 16x–32x (Assumed: the source reports it, not checked here). The output is mathematically the same.
- **The limit underneath (Waiting or Movement Limit):** Chip math speed has grown far beyond memory speed. A kernel that is not fused spends most of its time waiting for data to arrive. The math units sit idle during that wait.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Stanford CS336 (Spring 2026), CMU 10-714 (Fall 2026) and Stanford CS149 show what sets kernel speed. Arithmetic intensity, the math done per byte moved, matters more than peak math speed. This motivates FlashAttention with tiles in SRAM, matrix multiplication blocked to fit the cache, and fusing simple steps.
  - *Research labs:* AI compiler and kernel teams design fused, tiled kernels. They also use views that read data in place without copying it. The aim is to remove round trips to main chip memory. The source names Triton, FlashAttention-3/4, torch.compile and Cutlass.
  - *Companies:* Serving teams cut chip cluster bills by 2x–5x (Assumed: the source reports it, not checked here). They replace separate PyTorch steps, and plain attention whose cost grows with the square of the input length, with IO-aware fused kernels. They do not change a single model weight.
  - *The gap between them:* Practitioners still count math operations on paper and ignore the bytes moved through memory. A layer with fewer math operations that reads main memory twice often runs slower. A fused kernel that does more math but stays in SRAM can finish first.
- **Disproof Test:** how to prove it wrong. Make a fused kernel whose working values overflow the per-thread registers or the SRAM tile size. If values then spill back to slow memory and the speedup disappears, the gain depends on fitting in fast memory.
- **Source file and its SHA-256 fingerprint:** `d1dae4cc4f0a1a77a310b8c1bd6711b400a49365427e2768ad252658fbe6a290` (`stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/flash-attention-tiling.json`)

<!-- Speaker Notes: IO-Aware Kernels, Cache Tiling & Operator Fusion at the Roofline. Chips do math far faster than they can move numbers from main memory into their small fast memory. Running steps separately, or saving large tables, forces many trips to main memory while the math units wait. Combining steps and working on small blocks that fit in fast memory cuts those trips, with the same math. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: d1dae4cc4f0a1a77 (claims_allowed: false). -->

---

# Subtopic 2 of 4: Sharded State Parallelism, Amdahl Ceilings & Surface-to-Volume Locality
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `stanford-cs149-parallel-computing-concepts-research` | `claims_allowed: false`

- **What this is:** Sharded training splits a model's training state across many chips, so no chip holds a full copy. Amdahl's law says the part of a job that must run in sequence caps the total speedup. Surface-to-volume locality means cutting work so chips share little data at the edges of their pieces.
- **Why It Is a Problem:** Teams often scale a training job from 8 chips to 1,000 chips and hit a speed limit (Assumed: the source's example, not checked here). Adding chips then stops helping. Money spent on the extra chips is wasted.
- **When This Answer Flips:** Grow the total job size along with the cluster, and keep the serial setup tiny. Then useful output keeps scaling much further.
- **What teams change:** Teams used to copy the whole training state onto every chip. The optimizer state is the extra numbers the training rule keeps for each weight. Now teams split it across chips, with methods named FSDP and ZeRO. They overlap communication with computing. They also cut work into multi-dimensional pieces with small edges, so little data crosses between pieces.
- **Why the Mechanism Works:** Splitting the state removes repeated copies of memory on each chip. Group data exchanges run while computing continues. Compact pieces keep slow wires between servers from stalling the fast compute cores.
- **The limit underneath (Waiting or Movement Limit):** Any serial step that cannot run in parallel caps how busy the whole cluster can be. So does a slow communication wait. Adding more chips does not lift either cap.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Stanford CS149 and CS336 (Spring 2026) measure the hard rules of scaling across many servers. They cover Amdahl's serial limit, state splitting with FSDP and ZeRO, and keeping groups of threads in step. They also cover how much data crosses piece edges in 2D and 3D splits.
  - *Research labs:* Leading training systems combine several kinds of splitting, which the source calls 3D parallelism. They split by data with FSDP, inside layers, across layer stages, and along the input length. Group data exchanges overlap with computing. The source reports this keeps 10,000+ chips above 40% MFU (Assumed: the source reports it, not checked here). MFU is the share of peak math speed actually used.
  - *Companies:* Companies that scale training from 1 node to 16 nodes often get 3x speedups instead of 16x (Assumed: the source reports it, not checked here). A node is one server. Common causes are single-threaded data loaders, data exchanges that do not overlap computing, and slow straggler chips. Each one triggers Amdahl's cap.
  - *The gap between them:* Teams buy bigger chip clusters before they measure their serial share and their network-to-compute ratio. Then they hit Amdahl's limit at once. With a 10% serial share, 1,000 cores give at most a 9.9x speedup (Assumed: the source's worked figure, not checked here).
- **Disproof Test:** how to prove it wrong. Lower the bandwidth between servers below the layer's ratio of communication to computing. An all-gather is a step where every chip collects pieces from all the others. If overlapping then fails, every chip stalls waiting on all-gather packets.
- **Source file and its SHA-256 fingerprint:** `a0ef5e5f89b62b99efd8c82937057e2e17ba85d5639355729a5501f5bfec4d17` (`stanford-cs149-parallel-computing-concepts-research` -> `analysis/why-ladder/amdahls-law-serial-bottleneck.json`)

<!-- Speaker Notes: Sharded State Parallelism, Amdahl Ceilings & Surface-to-Volume Locality. A serial step that takes ten percent of the time caps the speedup at ten times, even on a thousand chips. Copying large states onto every chip overflows memory. Badly shaped splits force heavy data traffic across slow wires. Splitting state, shrinking shared edges and removing serial waits keep large clusters busy. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: a0ef5e5f89b62b99 (claims_allowed: false). -->

---

# Subtopic 3 of 4: Majority-Vote Consensus, Idempotency Keys & Linearizable Agent State
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-65840-distributed-systems-concepts-research` | `claims_allowed: false`

- **What this is:** Consensus is how several servers agree on one shared record. A quorum is a majority of the servers. An idempotency key is a unique ID on a request, so a retried request does not run twice.
- **Why It Is a Problem:** Simple retry loops in AI agents and cloud apps can cause double charges. When a reply is lost, the caller cannot tell whether the job ran. Servers must also agree on one record without splitting into rival groups.
- **When This Answer Flips:** A server may forget its table of request IDs across a restart. Or more than half the servers may crash. Then safety or availability breaks until the state is recovered.
- **What teams change:** Systems used to retry calls blindly. Now durable agent and storage systems attach a unique idempotency key to every call that changes something outside. They commit shared state through a log copied to several servers and kept in step by majority vote. Raft is one such rule.
- **Why the Mechanism Works:** With unique request IDs, a server returns the saved result on a retry instead of running the job twice. Any two majorities of the same servers share at least one server. So two rival leaders can never both be in charge.
- **The limit underneath (Information Limit):** On a real network, a lost reply looks the same as a lost request. A cut cable looks the same as a crashed server. The caller does not have the information to tell them apart.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* MIT 6.5840, also numbered 6.824, proves that a dropped request looks the same as a dropped reply on an unreliable network. So systems need majority quorums to avoid a split, and idempotency keys for safe retries. A shard is one piece of a split database. All-or-nothing commits across shards need 2PC, meaning two-phase commit, or Raft.
  - *Research labs:* Agent-runtime teams build durable execution engines and MCP tool gateways. MCP is a standard way for AI agents to call outside tools. These teams adopt idempotent tool-call keys and copied state logs. So long multi-step agents survive crashes without double charges or broken state.
  - *Companies:* Production AI agents retry timed-out billing, email or ticket services without idempotency keys. As a result, they often carry out the same action twice. These are classic distributed-systems failures from the 1990s, now inside modern language-model loops.
  - *The gap between them:* Agent frameworks treat tool calls as reliable local Python functions and add simple retry loops. This breaks the at-most-once rule taught in MIT 6.5840. Under network timeouts, it triggers duplicate outside actions.
- **Disproof Test:** how to prove it wrong. Make a server wipe its table of request IDs after a crash, before clients finish retrying. If duplicate charges then run a second time, safety depends on keeping that table.
- **Source file and its SHA-256 fingerprint:** `311e8eda33b8d503a6f8b1353175e097ce853729184398e6a421452d1544ff1b` (`mit-65840-distributed-systems-concepts-research` -> `analysis/why-ladder/raft-majority-quorum-split-brain.json`)

<!-- Speaker Notes: Majority-Vote Consensus, Idempotency Keys & Linearizable Agent State. When a reply is lost on a network, the caller cannot tell whether the job ran or never arrived. Stamping every request with a unique ID lets the server return the saved answer on any retry. Requiring more than half the servers to agree stops two rival groups from splitting the record. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 311e8eda33b8d503 (claims_allowed: false). -->

---

# Subtopic 4 of 4: Production AI Assurance: Feature Parity, Sliced Evals & Exploration Loops
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `cmu-mlip-ai-engineering-concepts-research` | `claims_allowed: false`

- **What this is:** Production AI assurance is the set of checks that keep a live AI model working after launch. It covers matching data paths, tests on small user groups, and fixed limits on outputs.
- **Why It Is a Problem:** A model can score 95% in offline testing and still fail silently in live use (Assumed: the source's example, not checked here). It never crashes, so nobody is warned. It gives confident wrong answers instead.
- **When This Answer Flips:** A fixed offline batch job may use one shared script and outside true labels on every item. Then data mismatch and blind feedback loops do not arise.
- **What teams change:** Teams used to build separate data steps for training and for live serving, and test only overall averages. Now they share one set of data steps for both. They gate releases on results for each user subgroup. They wrap outputs in fixed guard rules. They keep a small, bounded share of random choices to keep learning about other options.
- **Why the Mechanism Works:** Shared data steps remove silent mismatches in units or missing values. Tests split by subgroup show failures that the overall average hides. A 5% share of random exploration breaks the blind feedback loop (Assumed: the source reports it, not checked here). Without it, the model only sees outcomes of the options it already picks.
- **The limit underneath (Feedback or Delay Limit):** A statistical model never throws an error when it gets mismatched units or shifted traffic. It gives confident wrong answers until system checks catch them.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* CMU MLiP (Spring 2026) shows three silent failures in deployed models. Training and serving data drift apart. Failures in minority groups hide inside majority averages. Closed feedback loops starve the model of new outcomes. None of these causes a software crash, so fixed guard rules and bounded exploration are needed.
  - *Research labs:* AI-engineering and evaluation teams pair shared feature pipelines with gates that release to small slices first. They replay live traffic in the background to check that both paths match. They also route requests through a fast cheap model, with a heavy model as backup.
  - *Companies:* Organizations launching machine-learning and language-model features still spend heavily on offline leaderboard tuning. They spend too little on matching logged features, p99 delay budgets and drift tracking after launch. A p99 delay is the delay that all but the slowest one percent of requests stay under.
  - *The gap between them:* Offline test sets are frozen snapshots. They have no mismatch between data paths and no blind feedback loops. Live systems fail silently when feature code drifts apart, or when the model stops trying options it rejected.
- **Disproof Test:** how to prove it wrong. Replay logged live inputs through the offline training pipeline. If any transformed column disagrees, the replay catches the data mismatch at once.
- **Source file and its SHA-256 fingerprint:** `a5030de55604d54dbd5846c6649f75e26578ad81d2ef87a35bd31b6646217de5` (`cmu-mlip-ai-engineering-concepts-research` -> `analysis/why-ladder/training-serving-skew.json`)

<!-- Speaker Notes: Production AI Assurance: Feature Parity, Sliced Evals & Exploration Loops. Separate offline and live data paths bring in silent unit mismatches that never cause a crash. Overall averages hide failing rare groups. Retraining only on past approvals creates a blind loop. Sharing one data path, checking every critical group, keeping a small exploration share and wrapping outputs in hard guards keep live systems dependable. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: a5030de55604d54d (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 4 subtopics in `distributed_consensus_parallel_silicon_and_production_ai` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `stanford-cs336-lm-from-scratch-concepts-research` -> `analysis/why-ladder/flash-attention-tiling.json` (fingerprint starts `d1dae4cc4f0a1a77`)
  - `stanford-cs149-parallel-computing-concepts-research` -> `analysis/why-ladder/amdahls-law-serial-bottleneck.json` (fingerprint starts `a0ef5e5f89b62b99`)
  - `mit-65840-distributed-systems-concepts-research` -> `analysis/why-ladder/raft-majority-quorum-split-brain.json` (fingerprint starts `311e8eda33b8d503`)
  - `cmu-mlip-ai-engineering-concepts-research` -> `analysis/why-ladder/training-serving-skew.json` (fingerprint starts `a5030de55604d54d`)
- **The longer write-up of this topic:** `docs/whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
