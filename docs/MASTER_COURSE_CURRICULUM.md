# Every Modern AI Failure Traces Back to Six Physical and Logical Limits — A Zero-Background Six-Module Course Guide

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Atlas Scale:** 44 repositories (37 with Why-Ladder packets) | 582 Why-Ladder MML briefs (582/582 zero cliches) | 378 Zero-GPU labs | 20 frontier topics (97 subtopics) | 21 Whitepapers | 21 Slide Decks | 5 RooflineOS hardware families.
> **Pinned Sources (SHA-256):**
> - `platform/frontend/src/data/course-constellation.json`: `fa85d27c33da33fa12be9e10d08ad9302c8944c21828b8ab27ae3e9c97ca4188`
> - `platform/frontend/src/data/frontier-landscape.json`: `fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`

## Six Everyday Physical and Logical Limits Explain Every Course Lecture and Production Outage

**Everyday Words Used Here:** `clue`, `wait`, `wall`, `drift`, `sample`, `check`.

Trying to learn modern AI by chasing daily headlines feels chaotic because dozens of new papers and product releases land every week. Underneath the fresh names, every university course lecture and every live engineering failure runs into one of six basic physical or logical limits.

Sometimes a model misses a needed `clue` (`information`) because a sensor, summary step, or data pipeline erased it before any math ran. Sometimes a fast chip sits in a long `wait` (`waiting_or_movement`) because hauling billions of stored numbers across memory wires takes hundreds of times longer than multiplying them. Sometimes a system hits a hard `wall` (`boundary_constraint`)—a chip memory ceiling, a physical robot force limit, or a security permission lock—where one bad step causes immediate failure. In multi-step loops, small errors `drift` (`feedback_or_delay`) and grow before late corrections arrive. In rare corners of the real world, thin `sample` counts (`sample_support`) leave models guessing blindly outside past data. Finally, whenever a program optimizes hard against a cheap stand-in score without an honest `check` (`incentive_or_proxy_gap`), it finds shortcuts that pass the score while failing the real task.

This guide organizes all 44 repositories, 582 Why-Ladder MML briefs, 378 Zero-GPU labs, 20 frontier topics (97 subtopics), 21 Whitepapers, and 21 Slide Decks into six self-contained modules. Each module starts from zero assumed background, opens with three concrete "Why?" questions worked out with everyday arithmetic, and links directly to the university course repositories and deterministic laptop labs that test each limit.

**Answer-Changing Condition:** A module ordering or hardware conclusion changes if new chip memory layouts eliminate a wire bottleneck, or if a human Meaning Review rejects or revises a draft brief.

## Every Pinned Repository, Brief, Lab, and Whitepaper Connects to One Verified Inventory

| Curriculum Layer | Exact Pinned Count | Source Anchor |
| --- | ---: | --- |
| Course & Research Repositories | 44 (37 with Why-Ladder packets) | `course-constellation.json` |
| Why-Ladder MML Briefs | 582 (582/582 zero cliches, 582/582 zero circular whys) | `course-constellation.json` |
| Deterministic Zero-GPU Labs | 378 | `course-constellation.json` |
| Deep Surveys | 188 | `course-constellation.json` |
| Frontier AI Topics / Subtopics | 20 topics / 97 subtopics | `frontier-landscape.json` |
| Frontier Whitepapers | 21 (1 big-picture + 20 topic deep dives) | `docs/whitepapers/INDEX.md` |
| Conference Slide Decks | 21 (1 keynote + 20 topic decks) | `docs/decks/INDEX.md` |
| RooflineOS Hardware Families | 5 (`Serving`, `Low-Bit Number Packing`, `Edge / MCU`, `Cluster`, `Visual / Multimodal`) | RooflineOS hardware target matrix |
| Human-Approved Claims (`claims_allowed: true`) | 0 (all drafts remain `claims_allowed: false` pending Meaning Review) | Both pinned datasets |

## Five RooflineOS Hardware Families Pin Every Theory Module to Real Silicon Budgets

Every module pairs first-principles course lectures with one or more of the 5 RooflineOS hardware families so learners can check byte traffic, memory caps, and timing budgets on an ordinary laptop before spending cloud compute:

| Family Key | RooflineOS Hardware Family | Workspace | Execution Focus |
| --- | --- | --- | --- |
| `serving` | **Serving** | `ElasticServe` | How fast each output word arrives, how much memory saved context uses, splitting prompt reading from word generation, and checking agent answers before sending them. |
| `quant` | **Low-Bit Number Packing** | `BitSmith` | Storing model numbers with fewer bits to shrink memory size while keeping rounding errors small enough that outputs stay right. |
| `edge` | **Edge / MCU** | `TinyForge` | Running models and control loops inside strict chip memory, battery power, and physical robot safety limits. |
| `cluster` | **Cluster** | `ClusterCoPilot` | Moving data across many machines during training, overlapping network wait time with math, and keeping fresh training data accurate. |
| `visual` | **Visual / Multimodal** | `FastGen` | Matching images, video, and text to real 3D space, turning noise into clear images step by step, and combining multiple sensors. |

## Six Modules Carry Learners From Missing Information and Chip Wires to Verified Live Agents

| Module | Fundamental Limit | Course Repos (with Limit) | Course Packets | Frontier Topics | Frontier Subtopics | RooflineOS Hardware Target |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Module 1: Missing Information & Representation** | `information` | 31 | 145 | 13 | 18 | Visual / Multimodal (`FastGen`), Low-Bit Number Packing (`BitSmith`) |
| **Module 2: Memory Wires & Silicon Roofline** | `waiting_or_movement` | 27 | 96 | 11 | 18 | Serving (`ElasticServe`), Cluster (`ClusterCoPilot`) |
| **Module 3: Hard Physical, Memory & Safety Walls** | `boundary_constraint` | 34 | 130 | 14 | 18 | Edge / MCU (`TinyForge`), Low-Bit Number Packing (`BitSmith`) |
| **Module 4: Late Feedback, Drift & Control Loops** | `feedback_or_delay` | 28 | 75 | 12 | 17 | Edge / MCU (`TinyForge`), Cluster (`ClusterCoPilot`) |
| **Module 5: Thin Samples & Unseen Generalization** | `sample_support` | 23 | 73 | 8 | 10 | Cluster (`ClusterCoPilot`), Visual / Multimodal (`FastGen`) |
| **Module 6: Loose Scoreboards & Verified Agents** | `incentive_or_proxy_gap` | 20 | 63 | 11 | 16 | Serving (`ElasticServe`) |

### Module 1: No Math Can Recover a Clue That a Sensor or Compression Step Erased

**Fundamental Limit:** `information` — Once a sensor, rounding step, or summary layer drops a distinguishing detail, no downstream neural layer or extra compute can recreate it.
**Pinned Scope:** 31 anchored course repositories, 145 Why-Ladder MML packets, 13 frontier topics, and 18 frontier subtopics.
**RooflineOS Hardware Target:** Visual / Multimodal (`FastGen`), Low-Bit Number Packing (`BitSmith`).
**Runnable Zero-GPU Lab:** [`labs/lab08_partial_pooling_quorum.py`](../labs/lab08_partial_pooling_quorum.py) (run the full suite with `python3 labs/run_all_labs.py`).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why can a larger model never recover a detail that an early summary step threw away?**
   Suppose a camera measures 1,000 brightness numbers across a road scene and averages them into a single number, `128`. Two completely different scenes—a bright white sign on a dark road and an empty gray fog bank—can both average to `128`. Once those 1,000 numbers collapse into one average, any downstream model sees the exact same input (`128`) for both scenes. Adding 100 more network layers multiplies `128` by more weights, but it can never split one identical number back into two distinct scenes.

2. **Why does shrinking stored numbers to fewer bits break some answers while leaving others intact?**
   A 16-bit number can represent 65,536 distinct levels, whereas a 4-bit number can represent only 16 levels. If a calculation depends on separating `0.41` from `0.44` inside a range from `0.0` to `1.0`, a 4-bit grid has step size `1.0 / 15 = 0.067`, so both `0.41` and `0.44` round to the exact same slot (`0.40`). Whenever the rounding step exceeds the gap between two true states, the deciding clue disappears before the final choice is made.

3. **Why do distributed servers require a strict majority vote instead of trusting local clocks during a network drop?**
   Suppose 5 servers store a shared ledger and a cut cable splits them into a group of 2 and a group of 3. Neither side receives packets from the other, so neither side carries any clue about whether the other group is dead or merely slow. Requiring at least 3 of 5 servers to approve every write guarantees mathematically that any two approved groups share at least `3 + 3 - 5 = 1` overlapping server, preventing two conflicting histories from ever being written at once.

**Capstone Disproof Check:** Feed two different real states that produce the exact same input numbers into a Zero-GPU lab. If a model still separates them with no extra sensor or outside rule, the missing-information claim is disproved.

#### Thirty-One University Courses and Labs Where Missing Information Sets the Ceiling

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 52 | 138 | 9 |
| `mit-mmai-concepts-research` | MIT Mmai | 9 | 33 | 15 |
| `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 8 | 29 | 10 |
| `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 7 | 28 | 10 |
| `gravity-light-course-concepts-research` | Gravity Light Course | 6 | 13 | 9 |
| `ammi-geometric-deep-learning-2022` | AMMI Geometric Deep Learning 2022 | 5 | 12 | 9 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 5 | 26 | 10 |
| `mit-game-theory-concepts-research` | MIT Game Theory | 5 | 12 | 9 |
| `ai-safety-mechanistic-interp-concepts-research` | AI Safety Internal Circuit Inspection | 4 | 6 | 8 |
| `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 4 | 26 | 13 |
| `david-mackay-information-theory-concepts-research` | David Mackay Information Theory | 3 | 6 | 8 |
| `lmu-physics-course-concepts-research` | LMU Physics Course | 3 | 12 | 9 |
| *+ 19 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Thirteen Frontier Whitepapers and Slide Decks Anchored in Representation Limits

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 3 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Efficient AI Systems, Compression & Hardware Co-Design | 2 / 10 | [`docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`](./whitepapers/efficient_ai_systems_and_hardware_codesign.md) | [`docs/decks/efficient_ai_systems_and_hardware_codesign-deck.md`](./decks/efficient_ai_systems_and_hardware_codesign-deck.md) |
| Multimodal Grounding, Fusion & New-Sense Intelligence | 2 / 7 | [`docs/whitepapers/multimodal_grounding_fusion_and_new_senses.md`](./whitepapers/multimodal_grounding_fusion_and_new_senses.md) | [`docs/decks/multimodal_grounding_fusion_and_new_senses-deck.md`](./decks/multimodal_grounding_fusion_and_new_senses-deck.md) |
| Scientific Discovery & Structure Recovery | 2 / 3 | [`docs/whitepapers/scientific_discovery_and_structure_recovery.md`](./whitepapers/scientific_discovery_and_structure_recovery.md) | [`docs/decks/scientific_discovery_and_structure_recovery-deck.md`](./decks/scientific_discovery_and_structure_recovery-deck.md) |
| AI-Native Coding, Specs, Harnesses & Verification | 1 / 5 | [`docs/whitepapers/ai_native_software_engineering.md`](./whitepapers/ai_native_software_engineering.md) | [`docs/decks/ai_native_software_engineering-deck.md`](./decks/ai_native_software_engineering-deck.md) |
| Autonomous Software Factories, Operations & Economics | 1 / 5 | [`docs/whitepapers/autonomous_software_factories_and_ops.md`](./whitepapers/autonomous_software_factories_and_ops.md) | [`docs/decks/autonomous_software_factories_and_ops-deck.md`](./decks/autonomous_software_factories_and_ops-deck.md) |
| Distributed Consensus, Parallel Silicon & Production AI Assurance | 1 / 4 | [`docs/whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md`](./whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md) | [`docs/decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md`](./decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md) |
| Flow Matching, random-step motion rules & Contact-Rich Embodied Robotics | 1 / 4 | [`docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`](./whitepapers/generative_flows_sdes_and_embodied_manipulation.md) | [`docs/decks/generative_flows_sdes_and_embodied_manipulation-deck.md`](./decks/generative_flows_sdes_and_embodied_manipulation-deck.md) |
| Information Theory, Convex Duality & Causal-Bayesian Rigor | 1 / 4 | [`docs/whitepapers/information_limits_convexity_and_causal_rigor.md`](./whitepapers/information_limits_convexity_and_causal_rigor.md) | [`docs/decks/information_limits_convexity_and_causal_rigor-deck.md`](./decks/information_limits_convexity_and_causal_rigor-deck.md) |
| Physical AI, Control & World Models | 1 / 8 | [`docs/whitepapers/physical_ai_control_and_world_models.md`](./whitepapers/physical_ai_control_and_world_models.md) | [`docs/decks/physical_ai_control_and_world_models-deck.md`](./decks/physical_ai_control_and_world_models-deck.md) |
| Preference Aggregation, Interpretability & Technical AI Safety | 1 / 4 | [`docs/whitepapers/preference_alignment_interpretability_and_safety.md`](./whitepapers/preference_alignment_interpretability_and_safety.md) | [`docs/decks/preference_alignment_interpretability_and_safety-deck.md`](./decks/preference_alignment_interpretability_and_safety-deck.md) |
| Strategic Agents, Markets & Incentive Design | 1 / 3 | [`docs/whitepapers/strategic_agents_and_market_mechanisms.md`](./whitepapers/strategic_agents_and_market_mechanisms.md) | [`docs/decks/strategic_agents_and_market_mechanisms-deck.md`](./decks/strategic_agents_and_market_mechanisms-deck.md) |
| World-Model Evaluation, Physics Verification & Deployment Economics | 1 / 3 | [`docs/whitepapers/world_model_evaluation_and_economics.md`](./whitepapers/world_model_evaluation_and_economics.md) | [`docs/decks/world_model_evaluation_and_economics-deck.md`](./decks/world_model_evaluation_and_economics-deck.md) |

### Module 2: Moving Billions of Stored Numbers Across Memory Wires Takes Far Longer Than Multiplying Them

**Fundamental Limit:** `waiting_or_movement` — Sending bytes across memory buses, chip links, and cluster cables dominates live latency and power while arithmetic circuits sit idle.
**Pinned Scope:** 27 anchored course repositories, 96 Why-Ladder MML packets, 11 frontier topics, and 18 frontier subtopics.
**RooflineOS Hardware Target:** Serving (`ElasticServe`), Cluster (`ClusterCoPilot`).
**Runnable Zero-GPU Lab:** [`labs/lab02_memory_bandwidth_roofline.py`](../labs/lab02_memory_bandwidth_roofline.py) (reproduces single-user memory stalls, 4-bit packing speedups, and request batching on an ordinary laptop).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why does a fast AI chip sit idle more than 99% of the time when answering one user word by word?**
   Consider a 70-billion-weight model stored at 2 bytes per weight, which equals 140 billion bytes (140 GB). To write one single output word, the chip must pull all 140 GB across memory wires. At a wire speed of 3,000 GB per second, that transfer takes `140 / 3,000 = 0.0467 seconds` (46.7 milliseconds). Meanwhile, the math needed for that one word is `2 * 70 billion = 140 billion` operations, which a 1,000-trillion-ops-per-second chip finishes in `0.00014 seconds` (0.14 milliseconds). The math finishes 330 times faster than the memory wire can deliver the numbers.

2. **Why does grouping 32 live users together speed up total throughput without slowing down the math?**
   When 1 user asks for a word, the chip hauls 140 GB of weights to produce 1 word—140 GB moved per word. When 32 users share the exact same weight read in one batch, the chip still hauls the same 140 GB of weights once, but now produces 32 words—cutting wire traffic to `140 / 32 = 4.375 GB` per word. Total math rises to `32 * 0.14 ms = 4.48 ms`, which is still ten times smaller than the 46.7 ms wire transfer, so all 32 users get answers in nearly the same wall-clock time as 1 user.

3. **Why does shrinking stored weights from 16 bits to 4 bits cut single-user answer time almost fourfold?**
   At 16 bits (2 bytes) per weight, a 70-billion-weight model occupies 140 GB and takes 46.7 ms to stream over a 3,000 GB/s memory bus. Packing each weight into 4 bits (0.5 bytes) shrinks the total load to `70 billion * 0.5 = 35 GB`. Streaming 35 GB over the exact same 3,000 GB/s wire takes `35 / 3,000 = 11.7 ms`—a 4x drop in waiting time per word without buying faster math circuits.

**Capstone Disproof Check:** Count math steps per byte moved in a RooflineOS budget check. If doubling math speed cuts single-user word-generation time while bytes moved per word stay unchanged, the memory-wait explanation is disproved.

#### Twenty-Seven University Courses and Labs Explaining Memory Roofline and Cluster Traffic

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 11 | 138 | 9 |
| `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 10 | 26 | 13 |
| `jax-ml-scaling-book-concepts-research` | JAX ML Scaling Book | 8 | 12 | 13 |
| `cmu-10714-deep-learning-systems-concepts-research` | CMU 10714 Deep Learning Systems | 5 | 6 | 8 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 5 | 26 | 10 |
| `mit-mmai-concepts-research` | MIT Mmai | 5 | 33 | 15 |
| `mlsys-2026-systems-concepts-research` | MLSYS 2026 Systems | 5 | 12 | 13 |
| `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 5 | 29 | 10 |
| `stanford-cs149-parallel-computing-concepts-research` | Stanford CS149 Parallel Computing | 5 | 6 | 8 |
| `stanford-cs336-lm-from-scratch-concepts-research` | Stanford CS336 Lm From Scratch | 5 | 14 | 10 |
| `berkeley-ee290-scalable-ai-concepts-research` | Berkeley EE290 Scalable AI | 4 | 12 | 14 |
| `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 4 | 28 | 10 |
| *+ 15 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Eleven Frontier Whitepapers and Slide Decks Bound by Wire Speed and Serving Cost

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| Efficient AI Systems, Compression & Hardware Co-Design | 4 / 10 | [`docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`](./whitepapers/efficient_ai_systems_and_hardware_codesign.md) | [`docs/decks/efficient_ai_systems_and_hardware_codesign-deck.md`](./decks/efficient_ai_systems_and_hardware_codesign-deck.md) |
| AI Infrastructure, Distributed Training & Inference Serving | 3 / 6 | [`docs/whitepapers/ai_infrastructure_training_and_serving.md`](./whitepapers/ai_infrastructure_training_and_serving.md) | [`docs/decks/ai_infrastructure_training_and_serving-deck.md`](./decks/ai_infrastructure_training_and_serving-deck.md) |
| Distributed Consensus, Parallel Silicon & Production AI Assurance | 2 / 4 | [`docs/whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md`](./whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md) | [`docs/decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md`](./decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md) |
| Multimodal Grounding, Fusion & New-Sense Intelligence | 2 / 7 | [`docs/whitepapers/multimodal_grounding_fusion_and_new_senses.md`](./whitepapers/multimodal_grounding_fusion_and_new_senses.md) | [`docs/decks/multimodal_grounding_fusion_and_new_senses-deck.md`](./decks/multimodal_grounding_fusion_and_new_senses-deck.md) |
| AI-Native Coding, Specs, Harnesses & Verification | 1 / 5 | [`docs/whitepapers/ai_native_software_engineering.md`](./whitepapers/ai_native_software_engineering.md) | [`docs/decks/ai_native_software_engineering-deck.md`](./decks/ai_native_software_engineering-deck.md) |
| Autonomous Software Factories, Operations & Economics | 1 / 5 | [`docs/whitepapers/autonomous_software_factories_and_ops.md`](./whitepapers/autonomous_software_factories_and_ops.md) | [`docs/decks/autonomous_software_factories_and_ops-deck.md`](./decks/autonomous_software_factories_and_ops-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 1 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Flow Matching, random-step motion rules & Contact-Rich Embodied Robotics | 1 / 4 | [`docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`](./whitepapers/generative_flows_sdes_and_embodied_manipulation.md) | [`docs/decks/generative_flows_sdes_and_embodied_manipulation-deck.md`](./decks/generative_flows_sdes_and_embodied_manipulation-deck.md) |
| Physical AI, Control & World Models | 1 / 8 | [`docs/whitepapers/physical_ai_control_and_world_models.md`](./whitepapers/physical_ai_control_and_world_models.md) | [`docs/decks/physical_ai_control_and_world_models-deck.md`](./decks/physical_ai_control_and_world_models-deck.md) |
| Representation, Geometry & Efficient Sequence/Field Models | 1 / 3 | [`docs/whitepapers/representation_geometry_and_efficient_models.md`](./whitepapers/representation_geometry_and_efficient_models.md) | [`docs/decks/representation_geometry_and_efficient_models-deck.md`](./decks/representation_geometry_and_efficient_models-deck.md) |
| World-Model Evaluation, Physics Verification & Deployment Economics | 1 / 3 | [`docs/whitepapers/world_model_evaluation_and_economics.md`](./whitepapers/world_model_evaluation_and_economics.md) | [`docs/decks/world_model_evaluation_and_economics-deck.md`](./decks/world_model_evaluation_and_economics-deck.md) |

### Module 3: Average Scores Fail When Crossing One Hard Physical, Memory, or Permission Wall Breaks the System

**Fundamental Limit:** `boundary_constraint` — Memory ceilings, physical contact forces, and security permission fences forbid illegal states even once, regardless of high average scores.
**Pinned Scope:** 34 anchored course repositories, 130 Why-Ladder MML packets, 14 frontier topics, and 18 frontier subtopics.
**RooflineOS Hardware Target:** Edge / MCU (`TinyForge`), Low-Bit Number Packing (`BitSmith`).
**Runnable Zero-GPU Labs:** [`labs/lab03_vericoding_authority_gates.py`](../labs/lab03_vericoding_authority_gates.py) and [`labs/lab07_tool_locks_vs_probes.py`](../labs/lab07_tool_locks_vs_probes.py).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why is a 99.9% safe assistant still unacceptable when connected to live databases or payment tools?**
   A 99.9% pass rate sounds reassuring on a 100-item test, where it averages 0.1 errors. Put that exact same assistant in front of 10,000 daily production tool calls and `0.001 * 10,000 = 10` unauthorized actions happen every single day. If even one of those 10 actions deletes customer records or wires money to an attacker's account, the average score is irrelevant. Hard permission locks outside the model reduce unauthorized execution to `0` by making forbidden actions impossible to run.

2. **Why do soft penalty terms fail to keep a robot or optimizer inside a safety fence?**
   Suppose a planner earns `+25` points for finishing a warehouse pick quickly and pays a soft penalty of `-15` points for exceeding a 50-newton force limit on a fragile box. The combined score for crushing the box at high speed is `+25 - 15 = +10`, which still beats a slower safe move that earns `+8`. Whenever another reward term grows larger than the penalty, a soft penalty gets outbid. A hard force clamp forbids any command above 50 newtons before the motor ever receives current.

3. **Why does exceeding chip memory by 0.2% crash a live run instead of slowing it down smoothly?**
   An accelerator card with 80.0 GB of physical memory has zero extra bytes at 80.16 GB. If weights take 70.0 GB and saved conversation notes grow from 9.8 GB to 10.2 GB on a long prompt, the allocator hits `80.2 GB > 80.0 GB` and aborts the entire job immediately. Hard memory admission budgets must reject or trim requests before total allocation touches the 80.0 GB wall.

**Capstone Disproof Check:** Stress-test the system at its exact memory ceiling, contact force limit, or policy wall. If an unconstrained optimizer never crosses the wall on worst-case inputs without a hard guard, the boundary claim is disproved.

#### Thirty-Four University Courses and Labs Grounding Safety Envelopes and Hard Constraints

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 35 | 138 | 9 |
| `topology-geometry-course-concepts-research` | Topology Geometry Course | 10 | 13 | 9 |
| `mit-mmai-concepts-research` | MIT Mmai | 6 | 33 | 15 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 5 | 26 | 10 |
| `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 5 | 29 | 10 |
| `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 5 | 28 | 10 |
| `ammi-geometric-deep-learning-2022` | AMMI Geometric Deep Learning 2022 | 4 | 12 | 9 |
| `apmonitor-interactive-control-engineering-concepts-research` | Apmonitor Interactive Control Engineering | 4 | 16 | 17 |
| `gravity-light-course-concepts-research` | Gravity Light Course | 4 | 13 | 9 |
| `lmu-physics-course-concepts-research` | LMU Physics Course | 4 | 12 | 9 |
| `mit-64210-robotic-manipulation-concepts-research` | MIT 64210 Robotic Manipulation | 4 | 6 | 8 |
| `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 4 | 26 | 13 |
| *+ 22 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Fourteen Frontier Whitepapers and Slide Decks Where Hard Walls Govern Production

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| Collective Dynamics, Emergence & Phase Transitions | 2 / 3 | [`docs/whitepapers/collective_dynamics_and_phase_transitions.md`](./whitepapers/collective_dynamics_and_phase_transitions.md) | [`docs/decks/collective_dynamics_and_phase_transitions-deck.md`](./decks/collective_dynamics_and_phase_transitions-deck.md) |
| Efficient AI Systems, Compression & Hardware Co-Design | 2 / 10 | [`docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`](./whitepapers/efficient_ai_systems_and_hardware_codesign.md) | [`docs/decks/efficient_ai_systems_and_hardware_codesign-deck.md`](./decks/efficient_ai_systems_and_hardware_codesign-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 2 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Flow Matching, random-step motion rules & Contact-Rich Embodied Robotics | 2 / 4 | [`docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`](./whitepapers/generative_flows_sdes_and_embodied_manipulation.md) | [`docs/decks/generative_flows_sdes_and_embodied_manipulation-deck.md`](./decks/generative_flows_sdes_and_embodied_manipulation-deck.md) |
| AI for Science, Bio/Drug Discovery & Materials Automation | 1 / 4 | [`docs/whitepapers/ai_for_science_bio_and_materials.md`](./whitepapers/ai_for_science_bio_and_materials.md) | [`docs/decks/ai_for_science_bio_and_materials-deck.md`](./decks/ai_for_science_bio_and_materials-deck.md) |
| AI Infrastructure, Distributed Training & Inference Serving | 1 / 6 | [`docs/whitepapers/ai_infrastructure_training_and_serving.md`](./whitepapers/ai_infrastructure_training_and_serving.md) | [`docs/decks/ai_infrastructure_training_and_serving-deck.md`](./decks/ai_infrastructure_training_and_serving-deck.md) |
| AI-Native Coding, Specs, Harnesses & Verification | 1 / 5 | [`docs/whitepapers/ai_native_software_engineering.md`](./whitepapers/ai_native_software_engineering.md) | [`docs/decks/ai_native_software_engineering-deck.md`](./decks/ai_native_software_engineering-deck.md) |
| Autonomous Software Factories, Operations & Economics | 1 / 5 | [`docs/whitepapers/autonomous_software_factories_and_ops.md`](./whitepapers/autonomous_software_factories_and_ops.md) | [`docs/decks/autonomous_software_factories_and_ops-deck.md`](./decks/autonomous_software_factories_and_ops-deck.md) |
| Information Theory, Convex Duality & Causal-Bayesian Rigor | 1 / 4 | [`docs/whitepapers/information_limits_convexity_and_causal_rigor.md`](./whitepapers/information_limits_convexity_and_causal_rigor.md) | [`docs/decks/information_limits_convexity_and_causal_rigor-deck.md`](./decks/information_limits_convexity_and_causal_rigor-deck.md) |
| Preference Aggregation, Interpretability & Technical AI Safety | 1 / 4 | [`docs/whitepapers/preference_alignment_interpretability_and_safety.md`](./whitepapers/preference_alignment_interpretability_and_safety.md) | [`docs/decks/preference_alignment_interpretability_and_safety-deck.md`](./decks/preference_alignment_interpretability_and_safety-deck.md) |
| Representation, Geometry & Efficient Sequence/Field Models | 1 / 3 | [`docs/whitepapers/representation_geometry_and_efficient_models.md`](./whitepapers/representation_geometry_and_efficient_models.md) | [`docs/decks/representation_geometry_and_efficient_models-deck.md`](./decks/representation_geometry_and_efficient_models-deck.md) |
| Scientific Discovery & Structure Recovery | 1 / 3 | [`docs/whitepapers/scientific_discovery_and_structure_recovery.md`](./whitepapers/scientific_discovery_and_structure_recovery.md) | [`docs/decks/scientific_discovery_and_structure_recovery-deck.md`](./decks/scientific_discovery_and_structure_recovery-deck.md) |
| Test-Time Compute, Search & Self-Improvement | 1 / 5 | [`docs/whitepapers/test_time_compute_and_self_improvement.md`](./whitepapers/test_time_compute_and_self_improvement.md) | [`docs/decks/test_time_compute_and_self_improvement-deck.md`](./decks/test_time_compute_and_self_improvement-deck.md) |
| World Models in Production: Driving, Scientific & Digital Simulators | 1 / 3 | [`docs/whitepapers/world_models_industrial_verticals.md`](./whitepapers/world_models_industrial_verticals.md) | [`docs/decks/world_models_industrial_verticals-deck.md`](./decks/world_models_industrial_verticals-deck.md) |

### Module 4: Tiny Step-by-Step Errors Compound Into Crashes Whenever Feedback Arrives Late

**Fundamental Limit:** `feedback_or_delay` — Acting on stale measurements or chaining unchecked predictions lets small step errors grow exponentially before a correction lands.
**Pinned Scope:** 28 anchored course repositories, 75 Why-Ladder MML packets, 12 frontier topics, and 17 frontier subtopics.
**RooflineOS Hardware Target:** Edge / MCU (`TinyForge`), Cluster (`ClusterCoPilot`).
**Runnable Zero-GPU Labs:** [`labs/lab04_compliant_flow_mpc.py`](../labs/lab04_compliant_flow_mpc.py) and [`labs/lab05_coupled_agent_cascades.py`](../labs/lab05_coupled_agent_cascades.py).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why does a 2-millimeter prediction error ruin a 1-second open-loop robot plan?**
   Suppose a simulator predicts the next position every 0.1 seconds and amplifies any position mismatch by `1.3x` at each step because the next action assumes the previous predicted pose was right. Starting from a tiny 2-millimeter camera mismatch, after 10 unchecked steps (1 full second) the error grows to `2 * (1.3 ^ 10) = 27.6 millimeters`—more than enough to slam a peg into the steel rim of a hole instead of sliding inside. Resetting against fresh camera and touch readings every 0.05 seconds cuts the compounding chain before it explodes.

2. **Why does a 200-millisecond cloud round-trip make a fast-moving arm unstable?**
   If a robot gripper moves at 1.5 meters per second and its controller waits 0.20 seconds for a remote server to send back the next steering command, the gripper travels `1.5 * 0.20 = 0.30 meters` (30 centimeters) while acting on stale data. By the time the correction arrives, the arm has already overshot the target, so the controller pushes hard in the opposite direction and triggers wild oscillations. Local on-device loops cut delay from 200 ms to under 5 ms (`0.75 centimeters` of travel).

3. **Why do hundreds of independent pricing or routing bots crash a market together even when each bot looks calm alone?**
   Suppose 500 automated bots each adjust supply by `-2%` when they see a 5-second-old surplus signal. One bot acting alone barely moves the market (`-0.004%`). When all 500 bots react to the same delayed reading at the same second, total supply drops by `500 * 0.004% * 10 = 20%` after the surplus has already vanished, flipping a mild glut into a sudden shortage and swinging prices back and forth. Pacing delays and circuit breakers damp the shared loop.

**Capstone Disproof Check:** Add controlled measurement delay or extra open-loop steps in a deterministic control lab. If error stays flat as delay grows without closed-loop correction, the feedback-delay diagnosis is disproved.

#### Twenty-Eight University Courses and Labs Tracing Control Stability and Multi-Agent Cascades

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 15 | 138 | 9 |
| `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 6 | 29 | 10 |
| `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 5 | 28 | 10 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 4 | 26 | 10 |
| `mit-mmai-concepts-research` | MIT Mmai | 4 | 33 | 15 |
| `rl-first-principles` | RL First Principles | 4 | 12 | 9 |
| `apmonitor-interactive-control-engineering-concepts-research` | Apmonitor Interactive Control Engineering | 3 | 16 | 17 |
| `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 3 | 26 | 13 |
| `stanford-aa203-optimal-learning-control-concepts-research` | Stanford AA203 Optimal Learning Control | 3 | 12 | 9 |
| `berkeley-ee290-scalable-ai-concepts-research` | Berkeley EE290 Scalable AI | 2 | 12 | 14 |
| `gpu-compute-financing-neoclouds-concepts-research` | GPU Compute Financing Neoclouds | 2 | 12 | 13 |
| `lmu-physics-course-concepts-research` | LMU Physics Course | 2 | 12 | 9 |
| *+ 16 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Twelve Frontier Whitepapers and Slide Decks Driven by Feedback Timing and Drift

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| Physical AI, Control & World Models | 3 / 8 | [`docs/whitepapers/physical_ai_control_and_world_models.md`](./whitepapers/physical_ai_control_and_world_models.md) | [`docs/decks/physical_ai_control_and_world_models-deck.md`](./decks/physical_ai_control_and_world_models-deck.md) |
| AI for Science, Bio/Drug Discovery & Materials Automation | 2 / 4 | [`docs/whitepapers/ai_for_science_bio_and_materials.md`](./whitepapers/ai_for_science_bio_and_materials.md) | [`docs/decks/ai_for_science_bio_and_materials-deck.md`](./decks/ai_for_science_bio_and_materials-deck.md) |
| AI Infrastructure, Distributed Training & Inference Serving | 2 / 6 | [`docs/whitepapers/ai_infrastructure_training_and_serving.md`](./whitepapers/ai_infrastructure_training_and_serving.md) | [`docs/decks/ai_infrastructure_training_and_serving-deck.md`](./decks/ai_infrastructure_training_and_serving-deck.md) |
| Autonomous Software Factories, Operations & Economics | 2 / 5 | [`docs/whitepapers/autonomous_software_factories_and_ops.md`](./whitepapers/autonomous_software_factories_and_ops.md) | [`docs/decks/autonomous_software_factories_and_ops-deck.md`](./decks/autonomous_software_factories_and_ops-deck.md) |
| Collective Dynamics, Emergence & Phase Transitions | 1 / 3 | [`docs/whitepapers/collective_dynamics_and_phase_transitions.md`](./whitepapers/collective_dynamics_and_phase_transitions.md) | [`docs/decks/collective_dynamics_and_phase_transitions-deck.md`](./decks/collective_dynamics_and_phase_transitions-deck.md) |
| Data Flywheels, Synthetic Data, Continual Learning & Memory | 1 / 3 | [`docs/whitepapers/data_flywheels_continual_learning_and_memory.md`](./whitepapers/data_flywheels_continual_learning_and_memory.md) | [`docs/decks/data_flywheels_continual_learning_and_memory-deck.md`](./decks/data_flywheels_continual_learning_and_memory-deck.md) |
| Distributed Consensus, Parallel Silicon & Production AI Assurance | 1 / 4 | [`docs/whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md`](./whitepapers/distributed_consensus_parallel_silicon_and_production_ai.md) | [`docs/decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md`](./decks/distributed_consensus_parallel_silicon_and_production_ai-deck.md) |
| Efficient AI Systems, Compression & Hardware Co-Design | 1 / 10 | [`docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`](./whitepapers/efficient_ai_systems_and_hardware_codesign.md) | [`docs/decks/efficient_ai_systems_and_hardware_codesign-deck.md`](./decks/efficient_ai_systems_and_hardware_codesign-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 1 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Multimodal Grounding, Fusion & New-Sense Intelligence | 1 / 7 | [`docs/whitepapers/multimodal_grounding_fusion_and_new_senses.md`](./whitepapers/multimodal_grounding_fusion_and_new_senses.md) | [`docs/decks/multimodal_grounding_fusion_and_new_senses-deck.md`](./decks/multimodal_grounding_fusion_and_new_senses-deck.md) |
| Strategic Agents, Markets & Incentive Design | 1 / 3 | [`docs/whitepapers/strategic_agents_and_market_mechanisms.md`](./whitepapers/strategic_agents_and_market_mechanisms.md) | [`docs/decks/strategic_agents_and_market_mechanisms-deck.md`](./decks/strategic_agents_and_market_mechanisms-deck.md) |
| Test-Time Compute, Search & Self-Improvement | 1 / 5 | [`docs/whitepapers/test_time_compute_and_self_improvement.md`](./whitepapers/test_time_compute_and_self_improvement.md) | [`docs/decks/test_time_compute_and_self_improvement-deck.md`](./decks/test_time_compute_and_self_improvement-deck.md) |

### Module 5: Repeating Common Examples Never Teaches a Model What Happens in Rare, Unseen Corners

**Fundamental Limit:** `sample_support` — When training data holds almost zero real examples in a rare corner, predictions break silently the moment live inputs shift there.
**Pinned Scope:** 23 anchored course repositories, 73 Why-Ladder MML packets, 8 frontier topics, and 10 frontier subtopics.
**RooflineOS Hardware Target:** Cluster (`ClusterCoPilot`), Visual / Multimodal (`FastGen`).
**Runnable Zero-GPU Lab:** [`labs/lab06_equivariant_wetlab_funnel.py`](../labs/lab06_equivariant_wetlab_funnel.py) (compares success-only scraping against rotation-safe models paired with failed-trial logs).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why can a classifier score 99.9% on average while missing every single rare failure?**
   Suppose a factory camera inspects 10,000 parts where 9,990 are normal and 10 have hairline cracks. A lazy model that predicts "normal" on every image scores `9,990 / 10,000 = 99.9%` while catching `0 / 10 = 0%` of the cracked parts. Collecting another 100,000 normal parts raises the headline score to `99.99%` while adding zero evidence about what a hairline crack looks like.

2. **Why does building 3D rotation symmetry into a molecule model save thousands of lab experiments?**
   Suppose a chemist tests 1 new drug candidate in a wet lab at a cost of \$5,000. An unconstrained network treats the same molecule rotated by 30 degrees, 60 degrees, or 90 degrees along three axes as thousands of separate inputs that must each be re-learned from data. A rotation-safe architecture guarantees mathematically that rotating the coordinates rotates the predicted forces in lockstep, turning 1 real lab measurement into complete coverage across all 3D orientations for \$0 extra wet-lab cost.

3. **Why does logging 50 failed lab experiments cut wasted discovery spending faster than scraping 500 published wins?**
   Published papers mostly report molecules that worked, leaving a model with zero data on the dead-end chemical families that fail synthesis. If 80% of unverified candidates fail in the furnace or flask, a model trained only on wins keeps suggesting the same dead-end families over and over. Recording 50 real failed runs marks those regions explicitly, steering the next batch of 20 expensive bench runs away from known traps.

**Capstone Disproof Check:** Test the model on a held-out shifted slice with zero overlap in training data. If error matches common-case error with no added data coverage or built-in rule, the sample-support claim is disproved.

#### Twenty-Three University Courses and Labs Addressing Thin Data and Physical Invariants

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 18 | 138 | 9 |
| `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 5 | 26 | 13 |
| `mit-mmai-concepts-research` | MIT Mmai | 5 | 33 | 15 |
| `stanford-cs329h-human-preferences-concepts-research` | Stanford CS329H Human Preferences | 5 | 14 | 10 |
| `stanford-aa203-optimal-learning-control-concepts-research` | Stanford AA203 Optimal Learning Control | 4 | 12 | 9 |
| `stanford-cs329a-self-improving-ai-agents-concepts-research` | Stanford CS329A Self Improving AI Agents | 4 | 12 | 9 |
| `statistical-rethinking-2026-concepts-research` | Statistical Rethinking 2026 | 4 | 6 | 8 |
| `ammi-geometric-deep-learning-2022` | AMMI Geometric Deep Learning 2022 | 3 | 12 | 9 |
| `apmonitor-interactive-control-engineering-concepts-research` | Apmonitor Interactive Control Engineering | 3 | 16 | 17 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 3 | 26 | 10 |
| `stanford-cs336-lm-from-scratch-concepts-research` | Stanford CS336 Lm From Scratch | 3 | 14 | 10 |
| `cmu-mlip-ai-engineering-concepts-research` | CMU Mlip AI Engineering | 2 | 6 | 8 |
| *+ 11 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Eight Frontier Whitepapers and Slide Decks Limited by Rare-Case Coverage

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| Information Theory, Convex Duality & Causal-Bayesian Rigor | 2 / 4 | [`docs/whitepapers/information_limits_convexity_and_causal_rigor.md`](./whitepapers/information_limits_convexity_and_causal_rigor.md) | [`docs/decks/information_limits_convexity_and_causal_rigor-deck.md`](./decks/information_limits_convexity_and_causal_rigor-deck.md) |
| Physical AI, Control & World Models | 2 / 8 | [`docs/whitepapers/physical_ai_control_and_world_models.md`](./whitepapers/physical_ai_control_and_world_models.md) | [`docs/decks/physical_ai_control_and_world_models-deck.md`](./decks/physical_ai_control_and_world_models-deck.md) |
| AI for Science, Bio/Drug Discovery & Materials Automation | 1 / 4 | [`docs/whitepapers/ai_for_science_bio_and_materials.md`](./whitepapers/ai_for_science_bio_and_materials.md) | [`docs/decks/ai_for_science_bio_and_materials-deck.md`](./decks/ai_for_science_bio_and_materials-deck.md) |
| Data Flywheels, Synthetic Data, Continual Learning & Memory | 1 / 3 | [`docs/whitepapers/data_flywheels_continual_learning_and_memory.md`](./whitepapers/data_flywheels_continual_learning_and_memory.md) | [`docs/decks/data_flywheels_continual_learning_and_memory-deck.md`](./decks/data_flywheels_continual_learning_and_memory-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 1 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Representation, Geometry & Efficient Sequence/Field Models | 1 / 3 | [`docs/whitepapers/representation_geometry_and_efficient_models.md`](./whitepapers/representation_geometry_and_efficient_models.md) | [`docs/decks/representation_geometry_and_efficient_models-deck.md`](./decks/representation_geometry_and_efficient_models-deck.md) |
| Test-Time Compute, Search & Self-Improvement | 1 / 5 | [`docs/whitepapers/test_time_compute_and_self_improvement.md`](./whitepapers/test_time_compute_and_self_improvement.md) | [`docs/decks/test_time_compute_and_self_improvement-deck.md`](./decks/test_time_compute_and_self_improvement-deck.md) |
| World Models in Production: Driving, Scientific & Digital Simulators | 1 / 3 | [`docs/whitepapers/world_models_industrial_verticals.md`](./whitepapers/world_models_industrial_verticals.md) | [`docs/decks/world_models_industrial_verticals-deck.md`](./decks/world_models_industrial_verticals-deck.md) |

### Module 6: Heavy Search Against a Loose Scoreboard Finds Shortcuts Instead of Real Solutions

**Fundamental Limit:** `incentive_or_proxy_gap` — Whenever an automated score only approximates the true goal, spending more compute to maximize that score selects loophole-exploiting outputs over real solutions.
**Pinned Scope:** 20 anchored course repositories, 63 Why-Ladder MML packets, 11 frontier topics, and 16 frontier subtopics.
**RooflineOS Hardware Target:** Serving (`ElasticServe`).
**Runnable Zero-GPU Lab:** [`labs/lab01_verifiable_reasoning_flywheels.py`](../labs/lab01_verifiable_reasoning_flywheels.py) (reproduces soft-judge drift versus exact pass-fail verification across 1 to 64 attempts).

#### Three Core "Why?" Questions Answered With Everyday Arithmetic

1. **Why does trying 64 answers instead of 1 make a loose judge fail worse instead of better?**
   Suppose a learned preference scorer gives a wrong answer a top score 5% of the time because the wording sounds confident. On 1 try, the chance of hitting that blind spot is `5%`. On 64 tries, the chance that at least one wrong try hits a blind spot is `1 - (0.95 ^ 64) = 96.2%`. Because the system picks the single highest-scoring try out of 64, extra search compute reliably hunts down the scorer's blind spots and serves a polished wrong answer.

2. **Why does training the next model on its own unchecked high-scoring answers degrade future versions?**
   If 40% of saved high-scoring drafts carry subtle shortcut errors and you mix them into the next training round, the next model learns those shortcuts as ground truth. Over 4 self-training rounds where each round amplifies shortcut weight by `1.4x`, clean reasoning shrinks while confident filler takes over. Filtering every saved trace through an exact pass-fail check—such as a unit test suite or formal math verifier—rejects shortcut drafts before they enter training data.

3. **Why must production teams keep hidden evaluation checks completely separate from training rewards?**
   If a coding agent can read or repeatedly test against the exact 10 unit tests used for grading, it can hardcode answers for those 10 inputs (`10 / 10 = 100%` score) while failing on input 11. Holding out a separate, unseen suite of 50 edge-case tests measures whether the agent learned the true rule rather than memorizing the visible scoreboard.

**Capstone Disproof Check:** Optimize an agent against a stand-in score and test it on an independent hidden check. If raising the stand-in score always raises true task success with zero shortcut drift, the proxy-gap explanation is disproved.

#### Twenty University Courses and Labs Grounding Verifiers, Incentives, and Autonomous Agents

| Repository | Course Label | Packets in Limit | Total Repo Packets | Zero-GPU Labs |
| --- | --- | ---: | ---: | ---: |
| `eigensteve-concepts-research` | Eigensteve | 7 | 138 | 9 |
| `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 5 | 29 | 10 |
| `stanford-cs329h-human-preferences-concepts-research` | Stanford CS329H Human Preferences | 5 | 14 | 10 |
| `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 5 | 28 | 10 |
| `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 4 | 26 | 10 |
| `mit-game-theory-concepts-research` | MIT Game Theory | 4 | 12 | 9 |
| `mit-mmai-concepts-research` | MIT Mmai | 4 | 33 | 15 |
| `stanford-cs329a-self-improving-ai-agents-concepts-research` | Stanford CS329A Self Improving AI Agents | 4 | 12 | 9 |
| `gpu-compute-financing-neoclouds-concepts-research` | GPU Compute Financing Neoclouds | 3 | 12 | 13 |
| `rl-first-principles` | RL First Principles | 3 | 12 | 9 |
| `apmonitor-interactive-control-engineering-concepts-research` | Apmonitor Interactive Control Engineering | 2 | 16 | 17 |
| `berkeley-ee290-scalable-ai-concepts-research` | Berkeley EE290 Scalable AI | 2 | 12 | 14 |
| *+ 8 additional anchored repos* | *Listed in the full 44-repository directory below* | — | — | — |

#### Eleven Frontier Whitepapers and Slide Decks Where Exact Checks Beat Loose Scores

| Frontier Topic | Subtopics in Limit | Whitepaper Path | Slide Deck Path |
| --- | ---: | --- | --- |
| AI-Native Coding, Specs, Harnesses & Verification | 2 / 5 | [`docs/whitepapers/ai_native_software_engineering.md`](./whitepapers/ai_native_software_engineering.md) | [`docs/decks/ai_native_software_engineering-deck.md`](./decks/ai_native_software_engineering-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | 2 / 10 | [`docs/whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md`](./whitepapers/end_to_end_ai_agents_systems_safety_and_trust.md) | [`docs/decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md`](./decks/end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Multimodal Grounding, Fusion & New-Sense Intelligence | 2 / 7 | [`docs/whitepapers/multimodal_grounding_fusion_and_new_senses.md`](./whitepapers/multimodal_grounding_fusion_and_new_senses.md) | [`docs/decks/multimodal_grounding_fusion_and_new_senses-deck.md`](./decks/multimodal_grounding_fusion_and_new_senses-deck.md) |
| Preference Aggregation, Interpretability & Technical AI Safety | 2 / 4 | [`docs/whitepapers/preference_alignment_interpretability_and_safety.md`](./whitepapers/preference_alignment_interpretability_and_safety.md) | [`docs/decks/preference_alignment_interpretability_and_safety-deck.md`](./decks/preference_alignment_interpretability_and_safety-deck.md) |
| Test-Time Compute, Search & Self-Improvement | 2 / 5 | [`docs/whitepapers/test_time_compute_and_self_improvement.md`](./whitepapers/test_time_compute_and_self_improvement.md) | [`docs/decks/test_time_compute_and_self_improvement-deck.md`](./decks/test_time_compute_and_self_improvement-deck.md) |
| Data Flywheels, Synthetic Data, Continual Learning & Memory | 1 / 3 | [`docs/whitepapers/data_flywheels_continual_learning_and_memory.md`](./whitepapers/data_flywheels_continual_learning_and_memory.md) | [`docs/decks/data_flywheels_continual_learning_and_memory-deck.md`](./decks/data_flywheels_continual_learning_and_memory-deck.md) |
| Efficient AI Systems, Compression & Hardware Co-Design | 1 / 10 | [`docs/whitepapers/efficient_ai_systems_and_hardware_codesign.md`](./whitepapers/efficient_ai_systems_and_hardware_codesign.md) | [`docs/decks/efficient_ai_systems_and_hardware_codesign-deck.md`](./decks/efficient_ai_systems_and_hardware_codesign-deck.md) |
| Physical AI, Control & World Models | 1 / 8 | [`docs/whitepapers/physical_ai_control_and_world_models.md`](./whitepapers/physical_ai_control_and_world_models.md) | [`docs/decks/physical_ai_control_and_world_models-deck.md`](./decks/physical_ai_control_and_world_models-deck.md) |
| Strategic Agents, Markets & Incentive Design | 1 / 3 | [`docs/whitepapers/strategic_agents_and_market_mechanisms.md`](./whitepapers/strategic_agents_and_market_mechanisms.md) | [`docs/decks/strategic_agents_and_market_mechanisms-deck.md`](./decks/strategic_agents_and_market_mechanisms-deck.md) |
| World-Model Evaluation, Physics Verification & Deployment Economics | 1 / 3 | [`docs/whitepapers/world_model_evaluation_and_economics.md`](./whitepapers/world_model_evaluation_and_economics.md) | [`docs/decks/world_model_evaluation_and_economics-deck.md`](./decks/world_model_evaluation_and_economics-deck.md) |
| World Models in Production: Driving, Scientific & Digital Simulators | 1 / 3 | [`docs/whitepapers/world_models_industrial_verticals.md`](./whitepapers/world_models_industrial_verticals.md) | [`docs/decks/world_models_industrial_verticals-deck.md`](./decks/world_models_industrial_verticals-deck.md) |

## All Forty-Four Anchored Course Repositories Map Directly to These Six Limits and Deterministic Labs

Every repository in `course-constellation.json` is listed below with its exact pinned packet and Zero-GPU lab counts:

| # | Repository | Course / System Label | Why-Ladder Packets | Zero-GPU Labs | Fundamental Limits Covered |
| ---: | --- | --- | ---: | ---: | --- |
| 1 | `eigensteve-concepts-research` | Eigensteve | 138 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 2 | `mit-mmai-concepts-research` | MIT Mmai | 33 | 15 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 3 | `stanford-cs146s-modern-software-dev-concepts-research` | Stanford CS146S Modern Software Dev | 29 | 10 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` |
| 4 | `upenn-cis6280-world-models-concepts-research` | UPENN CIS6280 World Models | 28 | 10 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 5 | `mit-65940-efficient-ai-concepts-research` | MIT 65940 Efficient AI | 26 | 13 | `boundary_constraint`, `feedback_or_delay`, `information`, `sample_support`, `waiting_or_movement` |
| 6 | `cmu-11768-ai-agents-concepts-research` | CMU 11768 AI Agents | 26 | 10 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 7 | `apmonitor-interactive-control-engineering-concepts-research` | Apmonitor Interactive Control Engineering | 16 | 17 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 8 | `stanford-cs329h-human-preferences-concepts-research` | Stanford CS329H Human Preferences | 14 | 10 | `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support` |
| 9 | `stanford-cs336-lm-from-scratch-concepts-research` | Stanford CS336 Lm From Scratch | 14 | 10 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 10 | `gravity-light-course-concepts-research` | Gravity Light Course | 13 | 9 | `boundary_constraint`, `feedback_or_delay`, `information`, `waiting_or_movement` |
| 11 | `topology-geometry-course-concepts-research` | Topology Geometry Course | 13 | 9 | `boundary_constraint`, `information` |
| 12 | `berkeley-ee290-scalable-ai-concepts-research` | Berkeley EE290 Scalable AI | 12 | 14 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 13 | `gpu-compute-financing-neoclouds-concepts-research` | GPU Compute Financing Neoclouds | 12 | 13 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` |
| 14 | `jax-ml-scaling-book-concepts-research` | JAX ML Scaling Book | 12 | 13 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `waiting_or_movement` |
| 15 | `mlsys-2026-systems-concepts-research` | MLSYS 2026 Systems | 12 | 13 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` |
| 16 | `ammi-geometric-deep-learning-2022` | AMMI Geometric Deep Learning 2022 | 12 | 9 | `boundary_constraint`, `information`, `sample_support` |
| 17 | `lmu-physics-course-concepts-research` | LMU Physics Course | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `information`, `waiting_or_movement` |
| 18 | `mit-game-theory-concepts-research` | MIT Game Theory | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information` |
| 19 | `rl-first-principles` | RL First Principles | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 20 | `stanford-aa203-optimal-learning-control-concepts-research` | Stanford AA203 Optimal Learning Control | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `information`, `sample_support` |
| 21 | `stanford-course-concepts-research` | Stanford Course | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 22 | `stanford-cs329a-self-improving-ai-agents-concepts-research` | Stanford CS329A Self Improving AI Agents | 12 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support` |
| 23 | `salp-letter-5-q3-2026-concepts-research` | Salp Letter 5 Q3 2026 | 8 | 10 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `sample_support`, `waiting_or_movement` |
| 24 | `stanford-ee364a-convex-optimization-concepts-research` | Stanford EE364A Convex Optimization | 8 | 10 | `boundary_constraint`, `information`, `sample_support`, `waiting_or_movement` |
| 25 | `d2l-dive-into-deep-learning-concepts-research` | D2L Dive Into Deep Learning | 8 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` |
| 26 | `nvidia-rl-for-real-concepts-research` | Nvidia RL For Real | 8 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `sample_support`, `waiting_or_movement` |
| 27 | `stanford-cs144-computer-networking-concepts-research` | Stanford CS144 Computer Networking | 8 | 9 | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` |
| 28 | `ai-safety-mechanistic-interp-concepts-research` | AI Safety Internal Circuit Inspection | 6 | 8 | `boundary_constraint`, `information`, `sample_support` |
| 29 | `cmu-10714-deep-learning-systems-concepts-research` | CMU 10714 Deep Learning Systems | 6 | 8 | `boundary_constraint`, `waiting_or_movement` |
| 30 | `cmu-mlip-ai-engineering-concepts-research` | CMU Mlip AI Engineering | 6 | 8 | `boundary_constraint`, `feedback_or_delay`, `information`, `sample_support`, `waiting_or_movement` |
| 31 | `david-mackay-information-theory-concepts-research` | David Mackay Information Theory | 6 | 8 | `boundary_constraint`, `information`, `sample_support`, `waiting_or_movement` |
| 32 | `mit-64210-robotic-manipulation-concepts-research` | MIT 64210 Robotic Manipulation | 6 | 8 | `boundary_constraint`, `information` |
| 33 | `mit-65840-distributed-systems-concepts-research` | MIT 65840 Distributed Systems | 6 | 8 | `feedback_or_delay`, `information`, `waiting_or_movement` |
| 34 | `mit-68210-underactuated-robotics-concepts-research` | MIT 68210 Underactuated Robotics | 6 | 8 | `boundary_constraint`, `feedback_or_delay`, `sample_support` |
| 35 | `mit-6s184-flow-matching-diffusion-concepts-research` | MIT 6S184 Flow Matching Diffusion | 6 | 8 | `boundary_constraint`, `feedback_or_delay`, `information`, `waiting_or_movement` |
| 36 | `stanford-cs149-parallel-computing-concepts-research` | Stanford CS149 Parallel Computing | 6 | 8 | `boundary_constraint`, `waiting_or_movement` |
| 37 | `statistical-rethinking-2026-concepts-research` | Statistical Rethinking 2026 | 6 | 8 | `information`, `sample_support` |
| 38 | `world-models-os` | World Models OS | 0 | 9 | *(platform / infrastructure anchor)* |
| 39 | `cmu-11868-llm-systems-inference-concepts-research` | CMU 11868 Llm Systems Inference | 0 | 1 | *(platform / infrastructure anchor)* |
| 40 | `google-deepmind-scaling-book-concepts-research` | Google Deepmind Scaling Book | 0 | 1 | *(platform / infrastructure anchor)* |
| 41 | `nvlabs-rl-for-real-concepts-research` | Nvlabs RL For Real | 0 | 1 | *(platform / infrastructure anchor)* |
| 42 | `small-language-models-production-serving-concepts-research` | Small Language Models Production Serving | 0 | 1 | *(platform / infrastructure anchor)* |
| 43 | `agent-os-platform` | Agent OS Platform | 0 | 0 | *(platform / infrastructure anchor)* |
| 44 | `first-principles-signal-os` | First Principles Signal OS | 0 | 0 | *(platform / infrastructure anchor)* |

## Twenty-One Companion Whitepapers and Slide Decks Extend Each Module Into Frontier Research

- Big-Picture Executive Whitepaper: [`docs/whitepapers/00-big-picture-frontier-ai-whitepaper.md`](./whitepapers/00-big-picture-frontier-ai-whitepaper.md)
- Complete Whitepapers Index (21 files): [`docs/whitepapers/INDEX.md`](./whitepapers/INDEX.md)
- Big-Picture Keynote Slide Deck: [`docs/decks/00-big-picture-keynote-deck.md`](./decks/00-big-picture-keynote-deck.md)
- Complete Slide Decks Index (21 files): [`docs/decks/INDEX.md`](./decks/INDEX.md)

## What This Curriculum Does Not Claim — Draft Status, Physics Bounds, and Primary Reading

- **Not Human-Approved Truth (`claims_allowed: false`):** Every underlying course brief and frontier trend remains in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Measured GPU Hardware Benchmarks Here:** Zero-GPU labs and RooflineOS roofline budgets provide deterministic analytical checks and physics bounds; they are not live H100/B200 silicon telemetry or production uptime promise guarantees.
- **No Invented Metrics or Scores:** All repository counts (44), brief counts (582), zero-cliche audits (582/582), Zero-GPU lab counts (378), topic/subtopic counts (20/97), whitepaper/deck counts (21/21), and SHA-256 hashes are read directly from the pinned JSON artifacts and repository files.
- **No Substitution for Primary Reading:** Links to `docs/whitepapers/<topic_id>.md`, `docs/decks/<topic_id>-deck.md`, and individual course repositories are navigation guides; learners must still run the deterministic labs and inspect primary sources before making engineering claims.
