# Constant-Memory Multimodal Ops Agents with Mirrored-Tree Prescriptive Guardrails

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `feedback_or_delay` × `incentive_or_proxy_gap`

**Hypothesis**: Pairing MEM1-style O(1) internal state consolidation with Mirrored Optimal Classification Tree prescriptive rules cuts long-horizon operational cost by >25% while keeping human-operator override rates below 20% in multi-step transit, factory, and clinical workflows.

**Why this is white space**: Agent teams keep appending raw multi-turn logs into opaque black-box planners (triggering context bloat and loops), while operations teams keep using static MSE forecasters that ignore asymmetric shortage/safety costs and human compliance decay.

**Course mechanisms bounding the bet**:
- `mit-mmai-concepts-research` — **MEM1 constant-memory horizon scaling (Lec 10.1), PNN + Mirrored OCT (Lec 12.1), & CTA driver compliance drop (Lec 13.2)**: Unbounded context grows distractor noise linearly with horizon; symmetric MSE forecasting degrades asymmetric decision cost (REBOA -19.69%); aggressive opaque commands cut transit wait gains from 58% to 19%.
- `stanford-aa203-optimal-learning-control-concepts-research` — **Receding-horizon closed-loop feedback under disturbance**: Open-loop plans diverge quadratically under disturbance unless compact state feedback updates decisions at every step.

**2-Week Falsifiable Prototype**: Run a 20-step SimPy fab/transit dispatch simulation comparing (A) full-transcript MSE predict-then-optimize agent vs. (B) fixed-budget consolidated state + asymmetric prescriptive loss distilled into a depth-4 Mirrored OCT with calibrated operator-override thresholds; measure total operational cost, word piece memory, and simulated compliance.

**Kill Criteria (Disproof Test)**: Kill the bet if depth-4 Mirrored OCT loses more than 10% of the PNN cost reduction or if constant-memory pruning drops rare multi-step root-cause clues more than 5% of episodes.
