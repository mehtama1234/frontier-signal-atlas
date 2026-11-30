# Uncertainty-Gated Receding-Horizon Control Over Learned Diffusion World Models

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `feedback_or_delay` × `sample_support`

**Hypothesis**: Dynamically shortening the MPC rollout horizon and falling back to a conservative invariant safe set whenever ensemble disagreement rises prevents learned world models from hallucinating unsafe actions out of distribution.

**Why this is white space**: Most learned-policy benchmarks run fixed planning horizons; fixed long horizons amplify model error off-support, while fixed short horizons lose terminal feasibility.

**Course mechanisms bounding the bet**:
- `stanford-aa203-optimal-learning-control-concepts-research` — **MPC terminal invariant set & DAgger compounding error**: Recursive feasibility requires landing in a control-invariant terminal set; open-loop imitation error grows quadratically with horizon.
- `stanford-course-concepts-research` — **Multimodal diffusion action sampling**: Sampling multiple trajectories captures multimodal paths only if scoring rejects hallucinated transitions.

**2-Week Falsifiable Prototype**: Run a 2D obstacle-avoidance simulator with a deliberately misspecified learned dynamics model and measure collision rate vs. task completion for fixed-horizon MPC vs. disagreement-gated adaptive horizon MPC.

**Kill Criteria (Disproof Test)**: Kill the bet if adaptive horizon gating either triggers overly conservative stops (>40% timeouts) or fails to cut off-distribution collisions by at least half compared to fixed-horizon MPC.
