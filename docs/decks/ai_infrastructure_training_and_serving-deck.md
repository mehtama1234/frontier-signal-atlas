---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI Infrastructure, Distributed Training & Inference Serving
## What works today, where it breaks, and the hard limit underneath

This deck explains how large AI programs are trained and served on thousands of linked computer chips. It is for anyone who plans, pays for or runs such systems, with or without a technical background. You will learn where chips sit idle and waiting, what teams change to keep them busy. Also, which test would show that each change fails.

- **Subtopics in this deck:** 6 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Boundary Constraint (`boundary_constraint`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 3
  - Feedback or Delay Limit (`feedback_or_delay`): 2
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 3
  - `inflecting`, moving from lab tests into early real use: 2
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers AI Infrastructure, Distributed Training & Inference Serving. It holds 6 subtopics (Measured). They draw on 2 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# AI Infrastructure, Distributed Training & Inference Serving: The Core Problem and What Works Today

### What You Need to Know First

Large AI programs are trained and run on thousands of linked computer chips. They also need fast network cables, cooling systems and carefully timed data transfers. This topic studies how to split the work across machines. It also covers sending data over the network while the chips keep calculating. A third question is how to separate reading a long input from writing the reply one word-piece at a time. A word-piece is a short chunk of text, often part of a word. Chips often sit idle while they wait for power, cooling, memory reads or slow network links. Then extra raw calculating speed does not help. Good infrastructure keeps every chip supplied with work. It also stops one stalled machine from holding up the whole group of machines.

**The most common limit here is the Boundary Constraint.** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Asynchronous & Disaggregated RLVR Post-Training Infrastructure | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |
| 3 | FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 4 | Hardware-Aware GPU Kernels & ML Compiler Stacks | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |
| 5 | Datacenter Power, Cooling, high-bandwidth memory (HBM) & Interconnect Walls | `bottlenecked` | Boundary Constraint (`boundary_constraint`) |
| 6 | Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap | `deploying` | Feedback or Delay Limit (`feedback_or_delay`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`frontier-signal-atlas`, `jax-ml-scaling-book-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 6 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (12 terms)

| Word or term | What it means |
| --- | --- |
| `quantization` | Storing model numbers with fewer binary digits to shrink memory size and speed up reads, at the cost of small rounding error. |
| `kv cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `rlvr` | Reinforcement Learning with Verifiable Rewards, training a program with automatic pass-fail tests instead of loose human style ratings. |
| `fp8` | An 8-bit floating-point number format that halves memory transfers compared with 16-bit formats while keeping wide numeric range. |
| `fp4` | A 4-bit floating-point number format that cuts stored weight size roughly fourfold compared with 16-bit formats at higher rounding risk. |
| `hbm` | High Bandwidth Memory, the large main memory bank stacked beside an AI chip that holds billions of weights but moves data slower than on-chip memory. |
| `sram` | Static Random-Access Memory, tiny ultra-fast memory sitting directly inside the chip right next to the math units. |
| `nvlink` | A high-speed direct wire link between AI chips that lets them share numbers far faster than standard server network cables. |
| `prefill` | The first serving stage that reads an entire user prompt in parallel across the chip to build the initial saved prompt memory. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |
| `disaggregated` | Running prompt reading and one-by-one answer writing on separate pools of chips so long prompts do not stall live replies. |
| `grpo` | Group Relative Policy Optimization, a training rule that scores several candidate answers to the same question against their group average. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** An AI server does two kinds of work for each request. First it reads the whole prompt, which is called prefill. Then it writes the reply one word-piece at a time, which is called decode. Split serving runs these two jobs on separate groups of chips.
- **Why It Is a Problem:** Many users share one AI server. When one user sends a long prompt, reading it takes heavy calculation. On a shared chip, every other user's reply then pauses until that reading finishes.
- **When This Answer Flips:** Splitting stops paying off when prompts are short. It also stops paying off when the network link between the chip groups is slow. Then copying the saved prompt memory across the link takes longer than keeping both jobs on one chip.
- **What teams change:** Serving programs used to run prefill and decode on the same graphics processing units (GPUs), the chips most AI work runs on. Now they put each job on its own pool of GPUs. A fast transfer system copies the saved prompt memory between the pools. The source names Mooncake, LMCache and NVIDIA Dynamo as such systems.
- **Why the Mechanism Works:** Prefill keeps the chip's multiplication units fully busy. Decode mostly waits on reads from the chip's fast memory. When the two share a chip, one heavy prompt holds up the word-by-word replies of every active user. On separate GPUs, the reply pool keeps a steady pace. The prefill pool hands over the saved prompt memory, called the saved-memory cache, when it is done.
- **The limit underneath (Waiting or Movement Limit):** This is a waiting-or-movement limit. Two jobs with different needs compete for one chip, so one waits on the other. Splitting them removes the waiting at the slow end of reply times. That only pays off once traffic and prompt lengths are large enough to cover the cost of moving the saved memory.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The DistServe study (2024) separated prefill, which is limited by calculation, from decode, which is limited by memory speed. It reports serving up to 7.4 times more requests (Assumed: the source reports it, not checked here). Or it could meet time targets 12.6 times tighter (Assumed). It kept more than 90% of requests inside their time targets (Assumed).
  - *Research labs:* Mooncake won a Best Paper award at the FAST 2025 conference. It made pooled saved prompt memory a core part of serving for the Kimi service. DeepSeek split prefill and decode at large scale, using SGLang and its own transfer engines.
  - *Companies:* By 2026, NVIDIA Dynamo, vLLM, SGLang, llm-d and Ray Serve all ship split prefill and decode with Mooncake or LMCache storage. Small clusters of machines find a catch. Below a high level of many users with long prompts, the network cost of moving saved memory outweighs the gain.
  - *The gap between them:* Running prefill and decode on the same chip lets long prompts stall every other user's stream of reply words. Splitting removes that interference. But it swaps a fight over GPUs for a need for fast direct links between chips and machines. The source names RDMA and fast chip-to-chip wire as such links.
- **Disproof Test:** how to prove it wrong. Send mixed traffic: long prompts together with short chat messages. Measure the P99 gap between reply words, meaning the gap that only the slowest one percent of cases exceed. If one shared pool matches the split pools without stalling active streams, splitting only adds network cost.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Disaggregated Prefill/Decode Serving & Saved Prompt Memory Fabrics. Reading a huge prompt is heavy calculation. Writing each reply word is quick work that mostly waits on memory. On one shared chip, quick replies wait behind every heavy read. Splitting the two jobs onto separate chips, joined by a fast link, keeps replies at a steady pace. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Asynchronous & Disaggregated RLVR Post-Training Infrastructure
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** Reasoning models get extra training after their first training run. In one common method, the model makes many practice attempts and a program checks each answer automatically. This is called reinforcement learning with verifiable rewards (checked self-training). This subtopic is about the computer setup that runs that practice loop.
- **Why It Is a Problem:** In this practice loop, training chips often sit idle. They wait for the slowest practice attempt to finish. But updating the model too loosely, without waiting, can make training go wrong.
- **When This Answer Flips:** Sometimes every practice attempt finishes in about the same short time. Then the simple lockstep method is fine. Lockstep means every chip waits for all attempts before the next update. It also avoids errors from learning on outdated attempts.
- **What teams change:** Teams used to make practice attempts and update the model in one lockstep cycle. Now they split the work. Engines tuned for serving make the attempts. Also, outside checkers grade them. Separate training GPUs, the chips most AI work runs on, do the model updates. Queues that keep moving join the two sides. Fast channels send the new model weights, the stored numbers the model learns, back to the attempt makers.
- **Why the Mechanism Works:** The learning GPUs take checked attempts from the queue without pause. They no longer sit idle while one slow attempt finishes. A long coding attempt, for example, may still be running its unit tests in a sandbox. A sandbox is a closed test space where code runs without touching anything else.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit. In a lockstep loop with many turns, each update waits for the slowest attempt, called the straggler. Splitting the work keeps the cluster of machines busy. This holds only while the gap between old and new model versions stays small.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Systems research on this kind of training finds a steady pattern. In lockstep training, learner GPUs sit idle until the single longest coding or math attempt is done. This long last attempt is called the straggler tail.
  - *Research labs:* Frontier reports from 2025 and 2026 describe split training that does not run in lockstep. The source names DeepSeek-R1, DeepSeek-V3 and GigaChat 4 (November 2026). They separate fleets that make attempts, sandboxed code and math checkers. Also, workers that update the model. The model weights are copied across at set intervals.
  - *Companies:* Teams train tool-using coding agents with methods named group-scored policy training and checked self-training. They face two problems at once. Slow sandbox runs at the long end leave GPUs waiting. And too large a gap between the attempt weights and the learner weights makes the updates unstable.
  - *The gap between them:* Lockstep training wastes 40–70% of cluster hours on straggler attempts (Assumed: the source reports it, not checked here). Plain pipelines without lockstep bring their own error. The learner drifts because it trains on attempts made by an older model. Two controls hold this drift back. One is importance-ratio clipping, which caps how much one old attempt counts. The other is a strict limit on how old an attempt may be.
- **Disproof Test:** how to prove it wrong. The idea fails in two cases. First, all attempts might have the same short length and no checker delay. Second, updates with a strict age limit might break down in group-scored policy training even at a lag of one step. In either case, the split setup would not beat the lockstep loop.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Asynchronous & Disaggregated checked self-training Post-Training Infrastructure. In lockstep practice, every chip waits for the single slowest coding test to finish. Splitting practice workers from learning workers, with a queue that keeps moving, removes that idle wait. If the queue holds attempts that are too old, the learner trains on outdated habits and drifts. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# FP8/FP4 Mixed-Precision & 3D/4D MoE Parallel Training
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** Training a giant model means huge numbers of multiplications spread across thousands of chips. 8-bit and 4-bit are number formats that store each value in fewer bits than the usual BF16 or FP32 formats. A bit is the smallest unit of computer storage. This subtopic covers using these small formats safely while the model is split across many chips.
- **Why It Is a Problem:** Labs want to train giant models with half-sized numbers to save time and memory. Two things can go wrong. The calculations can blow up, or chips can sit waiting for each other.
- **When This Answer Flips:** Some parts of the model are sensitive, such as the master copy of the weights and the normalization steps. Weights are the stored numbers the model learns. Normalization rescales values to keep them in a steady range. If these parts are forced into small numbers, rounding errors pile up and ruin late training.
- **What teams change:** Large mixture-of-experts (specialist-router) training used to run in the BF16 format. An specialist-router model holds many expert sub-networks and sends each word-piece to only a few of them. Chips often stalled while waiting for pipeline stages and for all-to-all data exchange between machines. Now labs use 8-bit with a scale factor set for each small block of numbers. Weights use 128×128 blocks and activations use 1×128 blocks (Assumed: the source reports it, not checked here). Activations are the values the model computes along the way. Labs pair this with overlap of calculation and data exchange in both directions, which the source calls DualPipe and DeepEP.
- **Why the Mechanism Works:** Each small block gets its own scale factor. So one extreme value, called an outlier, only affects its own block. The low-precision multiplications stay accurate. The training loss, the error score that training lowers, does not spike. Meanwhile the specialist-router all-to-all transfers run during the forward and backward calculation. This hides the time spent waiting on the network.
- **The limit underneath (Waiting or Movement Limit):** This is a waiting-or-movement limit for training on thousands of GPUs, the chips most AI work runs on. Small numbers cut the traffic to and from memory. Overlap cuts the idle gaps while data crosses between machines. Both shrink at the same time.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research on spread-out training targets two sources of idle time. The source names Zero Bubble, DualPipe and blockwise 8-bit scaling. One source is pipeline bubbles, the gaps when a stage of chips has no work. The other is specialist-router all-to-all exchange between machines. Both otherwise sit directly on the path that sets total training time.
  - *Research labs:* DeepSeek-V3 is an specialist-router model with 671 billion stored numbers (Assumed: the source reports it, not checked here). Of these, 37 billion are active at a time (Assumed). It trained on 14.8 trillion word-pieces in 2.664 million H800 GPU hours (Assumed). The official run cost $5.576 million (Assumed). It used 8-bit scaling for each small block, DualPipe overlap. Also, expert balancing without an extra loss term. GigaChat 4 (November 2026) repeated this 8-bit recipe at 708 billion stored numbers (Assumed).
  - *Companies:* Companies that adopt 8-bit or 4-bit training find a common failure. Using one scale factor for a whole tensor, a whole array of numbers, causes loss spikes. It can also break the routing that sends word-pieces to experts. So they need a scale factor for each small block. They keep sensitive normalization steps and master weights in BF16 or FP32.
  - *The gap between them:* 8-bit and 4-bit units in the hardware promise 2–4 times the peak calculation rate (Assumed: the source reports it, not checked here). Real training speed-up depends equally on two other things. One is hiding specialist-router all-to-all exchange between machines. The other is stopping rounding outliers from upsetting late training.
- **Disproof Test:** how to prove it wrong. The idea fails if plain 8-bit with one scale per tensor stays as stable as block 8-bit above 600 billion stored numbers. It also fails if specialist-router all-to-all exchange never stalls a training step without DualPipe overlap. Then this fine-grained joint design of numbers and data flow would not be needed.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: compact 8-bit and 4-bit Mixed-Precision & 3D/4D specialist-router Parallel Training. Small number formats speed up the multiplications, but one huge outlier can upset a whole layer. Setting the scale in small local blocks keeps each spike inside its block. Sending data between chips while other calculation runs means chips seldom wait. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Hardware-Aware GPU Kernels & ML Compiler Stacks
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A kernel is a small program that runs one step of AI math on a GPU, the chip most AI work runs on. A machine-learning compiler is a tool that turns model code into such kernels automatically. This subtopic asks why two programs doing the same math can run at different speeds on one chip.
- **Why It Is a Problem:** Two programs can do the exact same AI math on the exact same chip, yet one runs far slower. The cause is how often each program moves data to and from memory.
- **When This Answer Flips:** A new chip generation changes the hardware layout. Then hand-tuned kernels break or lose speed until someone rewrites them. Portable compilers adjust automatically, but they run somewhat slower.
- **What teams change:** Core steps of Transformer and specialist-router models used to run as separate high-level operations. A Transformer is the common design of today's language models. An specialist-router model holds many expert sub-networks and uses only a few for each word-piece. Now these steps run as fused kernels that work through the data in tiles. The source names FlashMLA, DeepGEMM, Triton and ThunderKittens. These kernels keep in-between values in fast on-chip memory, the small fast memory inside the chip. They do not write them back out to the larger chip memory.
- **Why the Mechanism Works:** Fusing joins several steps into one kernel. The in-between results stay inside the chip instead of making trips out to the larger memory and back. The tensor cores, the chip's multiplication units, then stay busy. Steps that used to wait on memory become limited only by calculation speed.
- **The limit underneath (Waiting or Movement Limit):** This is a waiting-or-movement limit inside a single chip. Memory speed has grown far slower than the speed of the tensor cores. So avoiding reads from memory outside the calculating core is the main way to gain real speed.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Compiler and kernel research shows a common pattern. The source names Triton, ThunderKittens, FlashAttention and MLIR. Plain programs written in PyTorch, a popular AI programming toolkit, spend most of their time moving in-between data to and from chip memory. They spend less time doing tensor-core math.
  - *Research labs:* Frontier labs publish kernels tuned to their own model designs, such as DeepSeek's FlashMLA, DeepGEMM and DeepEP. These fuse three jobs into the chip's fastest memory. The jobs are attention, number compression and all-to-all communication between chips. Attention is the step where each word-piece weighs the others. Some labs even drop older GPU generations to use new 8-bit and 4-bit number formats.
  - *Companies:* Most companies use the TorchInductor and Triton compilers so their code runs on many kinds of chip. They pay a speed gap of 1.3–2 times on new attention and specialist-router steps (Assumed: the source reports it, not checked here). The gap lasts until vendor or open-source custom kernels catch up on each new chip generation.
  - *The gap between them:* Each new GPU generation changes the hardware faster than general compilers can follow. The source names the Hopper and Blackwell generations. Tensor-core shapes, copy engines and 4-bit and 8-bit units all change. This creates a repeating tension between portable compiler code and hand-tuned kernels.
- **Disproof Test:** how to prove it wrong. Run long-context inference, meaning answering with long inputs. Compare plain, unfused PyTorch steps against fused kernels that keep data in fast memory inside the chip, such as FlashMLA or Triton. If both reach the same word-pieces per second and the same memory use, kernel fusion would not matter.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Hardware-Aware GPU Kernels & ML Compiler Stacks. A chip can multiply numbers much faster than it can fetch them from main memory. Plain code makes wasted trips back and forth, so the multiplication units sit idle. Fused kernels do several steps inside the fast memory on the chip and match the chip's exact layout. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Datacenter Power, Cooling, high-bandwidth memory (HBM) & Interconnect Walls
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A datacenter is a building full of computers. This subtopic covers its physical limits for AI: electrical power, cooling, chip memory and the cables between machines. When these run out, extra chips cannot run at full speed.
- **Why It Is a Problem:** AI chips get faster every year. Yet giant datacenters still run short of power, cooling and cable capacity. Faster chips alone cannot fix a building that lacks these.
- **When This Answer Flips:** Some methods cut the energy needed for each word-piece sharply. Examples are sparse models that use only part of the model at a time. Also, quantization, which stores numbers in fewer bits. Local edge hardware, meaning chips close to the user, is another. Then existing power and cooling can serve far more users without new power plants.
- **What teams change:** AI growth used to be treated as a question of how many chips to buy. Now it is a joint design question for the whole physical building. That covers rack power, liquid cooling, chip memory capacity, the layout of fast chip-to-chip wire groups and optical networking. fast chip-to-chip wire is NVIDIA's fast direct link between chips. Optical networking sends data as light.
- **Why the Mechanism Works:** Teams design the model itself around rack power and fast chip-to-chip wire limits. The source names compressed-memory attention, specialist-router sparsity and 8-bit or 4-bit number formats as tools. compressed-memory attention compresses the saved prompt memory. specialist-router sparsity uses only a few expert parts of the model for each word-piece. This yields more useful word-pieces for each watt of power. It also avoids sudden drops in speed when traffic must cross between machines.
- **The limit underneath (Boundary Constraint):** This is a hard physical boundary limit. Software cannot replace a missing electrical substation. It cannot cool an overheated rack or add room to a full copper cable.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Computer-architecture and systems studies show a mismatch in growth. Chip math speed grew far faster than three other things. These are electrical signals leaving the chip, the factory yield of chip-memory packaging. Also, the grid power that can be connected.
  - *Research labs:* Labs design model architectures around the reach of fast chip links. They keep the expert parts of specialist-router models inside one fast chip-to-chip wire group. They compress the saved prompt memory with compressed-memory attention to use less chip memory. And they place clusters of machines near dedicated power supplies.
  - *Companies:* The largest cloud companies wait several years in queues for electrical transformers and grid connections. They refit buildings with liquid cooling for racks above 100kW, meaning 100 kilowatts of power (Assumed: the source reports it, not checked here). Networking costs also limit them as they grow split serving and training networks of 100K GPUs (Assumed).
  - *The gap between them:* Benchmarks of AI methods assume that computing power is free and can grow without limit. Real deployment in 2026 is held back by physical limits. These are megawatts of power per rack, liquid cooling, chip memory capacity and optical bandwidth between machines.
- **Disproof Test:** how to prove it wrong. Grow a cluster to 10 times its size. Suppose training and serving speed also grow 10 times, with no rack-power limits, cooling redesigns or link stalls. Then physical datacenter limits would not hold back AI growth. Also, the idea fails.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Datacenter Power, Cooling, high-bandwidth memory (main high-speed chip memory) & Interconnect Walls. Packing faster chips more tightly needs far more electrical power. It gives off intense heat and needs faster cables between racks. When the building reaches its power or cable limit, extra chips cannot run at full speed. Real progress is now judged by useful word-pieces per watt, not by the raw count of chips. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `jax-ml-scaling-book-concepts-research` | `claims_allowed: false`

- **What this is:** In AI training, a host processor sends work orders to accelerator chips, the chips that do the math. Sending orders ahead without waiting for each to finish is called asynchronous dispatch. This subtopic also covers compiling many small steps into one. It covers placing network transfers so they run during the math.
- **Why It Is a Problem:** Printing one number inside a training loop can stall a thousand chips. The host must stop and wait for that number before it sends the next work order.
- **When This Answer Flips:** Sometimes each compiled step already takes many seconds of heavy math. Then a wait of one millisecond per step hardly matters.
- **What teams change:** Teams used to run separate, unfused steps one at a time, with the host checking in after every step. Now they compile the whole computation with `jax.jit`. JAX is a Python toolkit for AI math. The host sends work ahead without waiting. Also, small steps are fused into one. Network exchanges between chips are placed by hand with `shard_map`.
- **Why the Mechanism Works:** The host puts future compiled steps in the queue ahead of time, so the chip's work stream stays full. Hand-placed `shard_map` exchanges send data over the network while the math runs. Without them, the compiler may quietly insert extra reshuffles of data between chips. Those reshuffles stall the chips.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit. Each time the host waits for a reply from the chips, the work queue drains. Network exchanges that do not overlap with math drain it too. Both waste a large share of the cluster's working time.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The JAX ML Scaling Book measures two effects. Reading a single Python value back from the chip drains the chip's command queue. Compiling the whole graph with XLA, the compiler behind JAX, merges chains of small memory-bound steps. Each chain becomes a single pass through fast memory inside the chip.
  - *Research labs:* Frontier training setups on TPUs and GPUs combine three tools. TPUs and GPUs are the two main kinds of AI chip. Labs use `jax.jit` to send work ahead and `shard_map` to overlap network exchanges with math. They also write kernels, small chip programs, in Python-based languages such as Pallas and CuTe-DSL. The source reports these compile 20-30 times faster than C++ templates (Assumed: the source reports it, not checked here).
  - *Companies:* Teams debugging low MFU on clusters of many machines find the same causes again and again. MFU is the share of the chips' peak math speed that is actually used. Printing the loss every step, logging metrics, or silent GSPMD reshuffle copies stall thousands of chips between steps. GSPMD is the compiler's automatic system for splitting data across chips.
  - *The gap between them:* Engineers often measure the math speed of single kernels. They miss the points where the chips wait for the host. They also miss network exchanges that the compiler inserted. Those leave the accelerators idle between steps.
- **Disproof Test:** how to prove it wrong. Simulate a loop of 100 steps. In one run, use unfused steps and make the host wait after every step. In the other, use compiled steps sent ahead, log every 50 steps. Also, overlap 80% of network exchanges. If stall time does not drop sharply, the delay explanation is wrong.
- **Source file and its SHA-256 fingerprint:** `b44d4e7965ee3928713d1c6d4d353dcc01054d399e829748699bd0ad443bc08a` (`jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json`)

<!-- Speaker Notes: Async Host Dispatch, XLA Fusion & Explicit Shard-Map Collective Overlap. Fast frameworks send work orders ahead of time, so the chips always have a queue of work. Compiling bundles small steps into one pass. Printing a loss number forces the host to stop and wait for it before sending the next order. Moving logging out of the loop keeps the queues full. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: b44d4e7965ee3928 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 6 subtopics in `ai_infrastructure_training_and_serving` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `jax-ml-scaling-book-concepts-research` -> `mml/jax-sharding-jit-and-compiler-overlap.json` (fingerprint starts `b44d4e7965ee3928`)
- **The longer write-up of this topic:** `docs/whitepapers/ai_infrastructure_training_and_serving.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
