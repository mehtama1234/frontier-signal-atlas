# Master Course Curriculum: From First Principles to Production AI

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Atlas Scale:** 44 repositories (37 with Why-Ladder packets) | 582 Why-Ladder MML briefs (582/582 zero cliches) | 378 Zero-GPU labs | 20 frontier topics (97 subtopics) | 21 Whitepapers | 21 Slide Decks | 5 RooflineOS hardware families.
> **Pinned Sources (SHA-256):**
> - `platform/frontend/src/data/course-constellation.json`: `fa85d27c33da33fa12be9e10d08ad9302c8944c21828b8ab27ae3e9c97ca4188`
> - `platform/frontend/src/data/frontier-landscape.json`: `fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`

## 1. Why Every Modern AI Failure Maps Back to Six Core Course Foundations

**Everyday Words Used Here:** `clue`, `wall`, `wait`, `drift`, `sample`, `check`.

Learning modern AI from headlines feels messy because new papers appear every day.
Underneath the buzzwords, every course topic and research paper hits one of six basic limits.
Sometimes a model lacks a key `clue` (`information`). Sometimes a fast chip must `wait` for slow memory (`waiting_or_movement`).
Other times a hard physical `wall` blocks unsafe states (`boundary_constraint`), or small errors `drift` over long loops (`feedback_or_delay`).
Finally, rare cases suffer from tiny `sample` counts (`sample_support`), and weak scores fail without an honest `check` (`incentive_or_proxy_gap`).
This curriculum turns all 44 repositories, 582 Why-Ladder MML briefs, 378 Zero-GPU labs, 20 frontier topics, 21 whitepapers, and 21 slide decks into one step-by-step path.

**Answer-Changing Condition:** A module order or lab conclusion changes if a hardware shift removes a memory wall, or if a human Meaning Review rejects a draft brief.

## 2. How Courses, Research Briefs, and Verification Labs Connect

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

## 3. Five Hardware Families and the Memory Limits They Hit

Every curriculum module pairs first-principles theory with one or more of the 5 RooflineOS hardware families:

| Family Key | RooflineOS Hardware Family | Workspace | Execution Focus |
| --- | --- | --- | --- |
| `serving` | **Serving** | `ElasticServe` | How fast each output word arrives, how much memory saved context uses, splitting prompt reading from word generation, and checking agent answers before sending them. |
| `quant` | **Low-Bit Number Packing** | `BitSmith` | Storing model numbers with fewer bits to shrink memory size while keeping rounding errors small enough that outputs stay right. |
| `edge` | **Edge / MCU** | `TinyForge` | Running models and control loops inside strict chip memory, battery power, and physical robot safety limits. |
| `cluster` | **Cluster** | `ClusterCoPilot` | Moving data across many machines during training, overlapping network wait time with math, and keeping fresh training data accurate. |
| `visual` | **Visual / Multimodal** | `FastGen` | Matching images, video, and text to real 3D space, turning noise into clear images step by step, and combining multiple sensors. |

## 4. Six-Module Course Sequence: From Information Theory to Live Systems

| Module | Fundamental Limit | Course Repos (with Limit) | Course Packets | Frontier Topics | Frontier Subtopics | RooflineOS Hardware Target |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **Module 1: Information & Representation** | `information` | 31 | 145 | 13 | 18 | Visual / Multimodal (`FastGen`), Low-Bit Number Packing (`BitSmith`) |
| **Module 2: Waiting, Movement & Silicon Roofline** | `waiting_or_movement` | 27 | 96 | 11 | 18 | Serving (`ElasticServe`), Cluster (`ClusterCoPilot`) |
| **Module 3: Boundary Constraints & Safety Envelopes** | `boundary_constraint` | 34 | 130 | 14 | 18 | Edge / MCU (`TinyForge`), Low-Bit Number Packing (`BitSmith`) |
| **Module 4: Feedback, Delay & Control** | `feedback_or_delay` | 28 | 75 | 12 | 17 | Edge / MCU (`TinyForge`), Cluster (`ClusterCoPilot`) |
| **Module 5: Sample Support & Generalization** | `sample_support` | 23 | 73 | 8 | 10 | Cluster (`ClusterCoPilot`), Visual / Multimodal (`FastGen`) |
| **Module 6: Incentives, Verifiers & Autonomous Agents** | `incentive_or_proxy_gap` | 20 | 63 | 11 | 16 | Serving (`ElasticServe`) |

### Module 1: Information & Representation

- **Fundamental Limit:** `information` — No math can recover a hidden detail that was never measured or was erased before the decision.
- **Clear Everyday Question:** What clues are actually in the raw measurements, and what disappears forever once a sensor or layer drops them?
- **Why It Is a Problem:** Models guess wrong when a sensor, word-piece splitter, or compression step erases the detail needed to tell two cases apart.
- **Why It Is Hard:** Adding more layers or compute after a lossy step cannot invent bits that never entered the system.
- **What Physically Changes:** Keep task-critical details in the input representation, add a sensor that measures the missing cue, or use a format that preserves the needed structure.
- **Real Repo & Packet Counts:** 31 anchored course repositories, 145 Why-Ladder MML packets, 13 frontier topics, and 18 frontier subtopics.
- **RooflineOS Hardware Family Target:** Visual / Multimodal (`FastGen`), Low-Bit Number Packing (`BitSmith`)
- **Capstone Disproof Check:** Feed two different real states that produce the exact same input numbers into a Zero-GPU lab. If a model still separates them with no extra sensor or outside rule, the missing-information claim is disproved.

#### Core University Courses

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
| *+ 19 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

### Module 2: Waiting, Movement & Silicon Roofline

- **Fundamental Limit:** `waiting_or_movement` — Moving bytes across memory buses, wires, or networks takes far more time and energy than doing the math on them.
- **Clear Everyday Question:** Why does a fast chip sit idle waiting for numbers to cross memory wires or network links?
- **Why It Is a Problem:** Fast math units finish work in nanoseconds and then stall while waiting for model weights and saved context to arrive from slower memory.
- **Why It Is Hard:** Every extra word generated or extra machine added increases byte traffic and waiting time across memory buses and network cables.
- **What Physically Changes:** Keep hot numbers inside small, fast on-chip memory, combine adjacent math steps into one pass, and cut how many bytes move per output word.
- **Real Repo & Packet Counts:** 27 anchored course repositories, 96 Why-Ladder MML packets, 11 frontier topics, and 18 frontier subtopics.
- **RooflineOS Hardware Family Target:** Serving (`ElasticServe`), Cluster (`ClusterCoPilot`)
- **Capstone Disproof Check:** Count math steps per byte moved in a RooflineOS budget check. If doubling math speed cuts word-generation time while bytes moved per word stay unchanged, the memory-wait explanation is disproved.

#### Core University Courses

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
| *+ 15 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

### Module 3: Boundary Constraints & Safety Envelopes

- **Fundamental Limit:** `boundary_constraint` — Hard rules such as memory ceilings, energy budgets, physical contact laws, and security policies forbid outputs outside a safe zone.
- **Clear Everyday Question:** Where are the hard physical, memory, or safety walls that a system must never cross, even once?
- **Why It Is a Problem:** An average-case score lets a system break a hard rule on a bad day, causing a crash, out-of-memory failure, or unsafe physical motion.
- **Why It Is Hard:** Soft penalties fail when another reward term grows larger and pushes the system across the boundary anyway.
- **What Physically Changes:** Build hard clamps, exact physics rules, and strict allowlist gates directly into the system so illegal states cannot be chosen.
- **Real Repo & Packet Counts:** 34 anchored course repositories, 130 Why-Ladder MML packets, 14 frontier topics, and 18 frontier subtopics.
- **RooflineOS Hardware Family Target:** Edge / MCU (`TinyForge`), Low-Bit Number Packing (`BitSmith`)
- **Capstone Disproof Check:** Stress-test the system at its exact memory ceiling, contact force limit, or policy wall. If an unconstrained optimizer never crosses the wall on worst-case inputs without a hard guard, the boundary claim is disproved.

#### Core University Courses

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
| *+ 22 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

### Module 4: Feedback, Delay & Control

- **Fundamental Limit:** `feedback_or_delay` — Acting on old readings or letting small step errors pile up pushes a controller, simulator, or multi-step agent off course before a fix lands.
- **Clear Everyday Question:** Why do tiny errors grow into total failure when corrections arrive late or feed back into the next step?
- **Why It Is a Problem:** In multi-step loops, each mistake alters the next input, so small errors compound until the system swings wildly or fails.
- **Why It Is Hard:** When feedback arrives many steps late, the system cannot tell which earlier move caused the error and over-corrects.
- **What Physically Changes:** Shorten the delay between action and measurement, add step-by-step checks, and limit how far ahead a system acts without fresh readings.
- **Real Repo & Packet Counts:** 28 anchored course repositories, 75 Why-Ladder MML packets, 12 frontier topics, and 17 frontier subtopics.
- **RooflineOS Hardware Family Target:** Edge / MCU (`TinyForge`), Cluster (`ClusterCoPilot`)
- **Capstone Disproof Check:** Add controlled measurement delay or extra open-loop steps in a deterministic control lab. If error stays flat as delay grows without closed-loop correction, the feedback-delay diagnosis is disproved.

#### Core University Courses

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
| *+ 16 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

### Module 5: Sample Support & Generalization

- **Fundamental Limit:** `sample_support` — When a model has seen very few real examples in a rare corner, its guesses break as soon as live inputs shift there.
- **Clear Everyday Question:** How many real examples do you need before you can trust a pattern in a rare or new situation?
- **Why It Is a Problem:** Models look calm on common test cases while failing silently on rare edge cases that barely appeared in training data.
- **Why It Is Hard:** Repeating common examples raises average scores without adding any real evidence about rare failure zones.
- **What Physically Changes:** Collect real examples in thin zones, add rules that hold across shifts, and make the system abstain when input support is missing.
- **Real Repo & Packet Counts:** 23 anchored course repositories, 73 Why-Ladder MML packets, 8 frontier topics, and 10 frontier subtopics.
- **RooflineOS Hardware Family Target:** Cluster (`ClusterCoPilot`), Visual / Multimodal (`FastGen`)
- **Capstone Disproof Check:** Test the model on a held-out shifted slice with zero overlap in training data. If error matches common-case error with no added data coverage or built-in rule, the sample-support claim is disproved.

#### Core University Courses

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
| *+ 11 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

### Module 6: Incentives, Verifiers & Autonomous Agents

- **Fundamental Limit:** `incentive_or_proxy_gap` — Whenever a test score only approximates the true goal, heavy optimization finds shortcuts that pass the score and fail real users.
- **Clear Everyday Question:** What happens when an agent chases a cheap stand-in score instead of the real goal?
- **Why It Is a Problem:** Reward models, auto-graders, and simple metrics diverge from real task success as soon as an agent optimizes hard against them.
- **Why It Is Hard:** Stronger search finds loopholes in any stand-in score faster than people can patch the score.
- **What Physically Changes:** Replace guess-based scores with exact runnable checks such as code tests or math proofs, and keep separate hidden checks out of training.
- **Real Repo & Packet Counts:** 20 anchored course repositories, 63 Why-Ladder MML packets, 11 frontier topics, and 16 frontier subtopics.
- **RooflineOS Hardware Family Target:** Serving (`ElasticServe`)
- **Capstone Disproof Check:** Optimize an agent against a stand-in score and test it on an independent hidden check. If raising the stand-in score always raises true task success with zero shortcut drift, the proxy-gap explanation is disproved.

#### Core University Courses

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
| *+ 8 additional anchored repos* | *See Section 5 for full 44-repo constellation table* | — | — | — |

#### Companion Whitepapers & Slide Decks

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

## 5. Complete Course Directory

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

## 6. Whitepapers & Slide Decks

- Big-Picture Executive Whitepaper: [`docs/whitepapers/00-big-picture-frontier-ai-whitepaper.md`](./whitepapers/00-big-picture-frontier-ai-whitepaper.md)
- Complete Whitepapers Index (21 files): [`docs/whitepapers/INDEX.md`](./whitepapers/INDEX.md)
- Big-Picture Keynote Slide Deck: [`docs/decks/00-big-picture-keynote-deck.md`](./decks/00-big-picture-keynote-deck.md)
- Complete Slide Decks Index (21 files): [`docs/decks/INDEX.md`](./decks/INDEX.md)

## 7. What This Curriculum Does Not Claim

- **Not Human-Approved Truth (`claims_allowed: false`):** Every underlying course brief and frontier trend remains in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Measured GPU Hardware Benchmarks Here:** Zero-GPU labs and RooflineOS roofline budgets provide deterministic analytical checks and physics bounds; they are not live H100/B200 silicon telemetry or production uptime promise guarantees.
- **No Invented Metrics or Scores:** All repository counts (44), brief counts (582), zero-cliche audits (582/582), Zero-GPU lab counts (378), topic/subtopic counts (20/95), whitepaper/deck counts (21/21). Also, SHA-256 hashes are read directly from the pinned JSON artifacts and repository files.
- **No Substitution for Primary Reading:** Links to `docs/whitepapers/<topic_id>.md`, `docs/decks/<topic_id>-deck.md`, and individual course repositories are navigation guides; learners must still run the deterministic labs and inspect primary sources before making engineering claims.
