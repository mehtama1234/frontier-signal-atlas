# Paper Finding: Uncertainty-Gated Horizon-Adaptive MPC & 3D Persistent Point Scaffolds

- **Slug:** `horizon-adaptive-world-model-mpc` | **Year:** `2026` | **Lens:** `academia` | **Venue / Source:** UPenn CIS 6280 World Models & Stanford AA203 Control Literature
- **Fundamental Limit:** `feedback_or_delay` | **North-Star OS:** `world-action-os`
- **Pinned Provenance:** `stanford-aa203-optimal-learning-control-concepts-research/analysis/lectures/11.md` (`sha256:2dfd4cf2bd14`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Shrinking planning lookahead dynamically when world-model uncertainty rises and anchoring 3D point geometry prevents compounding rollout crashes.
2. **Mechanism Delta:** Couples uncertainty-gated short MPC horizons with asynchronous 2 Hz conservation probes and 3D persistent scene scaffolds.
3. **What It Establishes:** Establishes sharp reductions in boundary crashes and 30-second loop-closure drift compared to fixed long-horizon 2D video rollouts.
4. **What It Does Not Establish:** Does not guarantee globally optimal detours in mazes that require long-horizon foresight under high uncertainty.
5. **Product Implication:** Drives World-Action OS safety probes and 3D viewport evaluation in Labs.

## Linked Atlas Nodes
- **Themes:** `physical_ai_control_and_world_models`, `world_model_evaluation_and_economics`, `world_models_industrial_verticals`
- **Trends:** `mpc-learned-dynamics-safety`, `autonomous-driving-neural-world-simulators`, `physics-and-counterfactual-wm-evaluation`
- **Collision Bets:** `horizon-adaptive-world-model-mpc`, `bet-07-counterfactual-physics-eval-vs-latency`, `bet-08-long-tail-driving-sim-vs-3d-permanence`
