# Where Modern AI Works — and Where It Breaks: Topic Slide Decks

This folder holds the opening keynote and domain-specific slide decks synced directly from canonical `docs/stage/*.md` files. Every deck is written for the Marp slide tool with plain-English speaker notes.

> **Review status:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`. No claim here is approved until a person finishes the Meaning Review.
> **Source file (`frontier-landscape.json`) fingerprint:** `fc28aebe61e1019b8262d5c7411a3bad8bd84677d87404e3a625f6736eb3c413`

## Start Here: Keynote

- [00-big-picture-keynote-deck.md](./00-big-picture-keynote-deck.md): opening keynote tracing modern AI systems to six physical and logical walls, synced from `docs/stage/01-big-picture-frontier-ai-keynote.md` (`claims_allowed: false`).

## Topic Slide Decks

| Topic | Fundamental limits | Deck file |
| --- | --- | --- |
| Test-Time Compute, Search & Self-Improvement | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `sample_support` | [test_time_compute_and_self_improvement-deck.md](./test_time_compute_and_self_improvement-deck.md) |
| Strategic Agents, Markets & Incentive Design | `feedback_or_delay`, `incentive_or_proxy_gap`, `information` | [strategic_agents_and_market_mechanisms-deck.md](./strategic_agents_and_market_mechanisms-deck.md) |
| Physical AI, Control & World Models | `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` | [physical_ai_control_and_world_models-deck.md](./physical_ai_control_and_world_models-deck.md) |
| Representation, Geometry & Efficient Sequence/Field Models | `boundary_constraint`, `sample_support`, `waiting_or_movement` | [representation_geometry_and_efficient_models-deck.md](./representation_geometry_and_efficient_models-deck.md) |
| Collective Dynamics, Emergence & Phase Transitions | `boundary_constraint`, `feedback_or_delay` | [collective_dynamics_and_phase_transitions-deck.md](./collective_dynamics_and_phase_transitions-deck.md) |
| Scientific Discovery & Structure Recovery | `boundary_constraint`, `information` | [scientific_discovery_and_structure_recovery-deck.md](./scientific_discovery_and_structure_recovery-deck.md) |
| AI-Native Coding, Specs, Harnesses & Verification | `boundary_constraint`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` | [ai_native_software_engineering-deck.md](./ai_native_software_engineering-deck.md) |
| Efficient AI Systems, Compression & Hardware Co-Design | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` | [efficient_ai_systems_and_hardware_codesign-deck.md](./efficient_ai_systems_and_hardware_codesign-deck.md) |
| World Models in Production: Driving, Scientific & Digital Simulators | `boundary_constraint`, `incentive_or_proxy_gap`, `sample_support` | [world_models_industrial_verticals-deck.md](./world_models_industrial_verticals-deck.md) |
| World-Model Evaluation, Physics Verification & Deployment Economics | `incentive_or_proxy_gap`, `information`, `waiting_or_movement` | [world_model_evaluation_and_economics-deck.md](./world_model_evaluation_and_economics-deck.md) |
| End-to-End AI Agents: RL Systems, Verticals, Safety & Trust | `boundary_constraint`, `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `sample_support`, `waiting_or_movement` | [end_to_end_ai_agents_systems_safety_and_trust-deck.md](./end_to_end_ai_agents_systems_safety_and_trust-deck.md) |
| Autonomous Software Factories, Operations & Economics | `boundary_constraint`, `feedback_or_delay`, `information`, `waiting_or_movement` | [autonomous_software_factories_and_ops-deck.md](./autonomous_software_factories_and_ops-deck.md) |
| AI Infrastructure, Distributed Training & Inference Serving | `boundary_constraint`, `feedback_or_delay`, `waiting_or_movement` | [ai_infrastructure_training_and_serving-deck.md](./ai_infrastructure_training_and_serving-deck.md) |
| AI for Science, Bio/Drug Discovery & Materials Automation | `boundary_constraint`, `feedback_or_delay`, `sample_support` | [ai_for_science_bio_and_materials-deck.md](./ai_for_science_bio_and_materials-deck.md) |
| Data Flywheels, Synthetic Data, Continual Learning & Memory | `feedback_or_delay`, `incentive_or_proxy_gap`, `sample_support` | [data_flywheels_continual_learning_and_memory-deck.md](./data_flywheels_continual_learning_and_memory-deck.md) |
| Preference Aggregation, Interpretability & Technical AI Safety | `boundary_constraint`, `incentive_or_proxy_gap`, `information` | [preference_alignment_interpretability_and_safety-deck.md](./preference_alignment_interpretability_and_safety-deck.md) |
| Flow Matching, SDEs & Contact-Rich Embodied Robotics | `boundary_constraint`, `information`, `waiting_or_movement` | [generative_flows_sdes_and_embodied_manipulation-deck.md](./generative_flows_sdes_and_embodied_manipulation-deck.md) |
| Information Theory, Convex Duality & Causal-Bayesian Rigor | `boundary_constraint`, `information`, `sample_support` | [information_limits_convexity_and_causal_rigor-deck.md](./information_limits_convexity_and_causal_rigor-deck.md) |
| Distributed Consensus, Parallel Silicon & Production AI Assurance | `feedback_or_delay`, `information`, `waiting_or_movement` | [distributed_consensus_parallel_silicon_and_production_ai-deck.md](./distributed_consensus_parallel_silicon_and_production_ai-deck.md) |
| Multimodal Grounding, Fusion & New-Sense Intelligence | `feedback_or_delay`, `incentive_or_proxy_gap`, `information`, `waiting_or_movement` | [multimodal_grounding_fusion_and_new_senses-deck.md](./multimodal_grounding_fusion_and_new_senses-deck.md) |

## Companion Whitepapers

- [The big-picture write-up](../whitepapers/00-big-picture-frontier-ai-whitepaper.md)
- [All topic write-ups](../whitepapers/INDEX.md)

## Verification

```bash
python3 scripts/build_conference_kit.py --decks-only --verify
```

## What This Index Does Not Show

- These decks are drafts synced from canonical `docs/stage/*.md` files with recorded fingerprints (`claims_allowed: false`). They are not claims a person has signed off.
