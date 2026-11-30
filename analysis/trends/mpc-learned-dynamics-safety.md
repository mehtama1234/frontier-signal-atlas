# Receding-Horizon Control with Learned World Models

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `feedback_or_delay`

## Provenance

- **Trend ID**: `trend:mpc-learned-dynamics-safety`
- **Theme**: `physical_ai_control_and_world_models`
- **Primary Anchor Source**: `stanford-aa203-optimal-learning-control-concepts-research/analysis/lectures/11.md` (`sha256: 2dfd4cf2bd140695...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Control theory formalizes model predictive control as repeated short-horizon open-loop optimization with terminal costs and control-invariant sets that guarantee persistent feasibility and stability, alongside backward reachable tubes that score the worst safety margin along an entire path rather than only its endpoint.
- **Industrial Lab Signal**: Frontier robotics and autonomous-driving labs replace hand-written physics equations inside the short-horizon planner with learned neural world models and approximate reachability filters, trying to keep real-time replanning fast enough for high-dimensional state spaces where grid solvers fail.
- **Industry Deployment Signal**: Chemical plants, industrial manipulators, drones, and autonomous vehicle stacks deploy receding-horizon controllers because explicit state and actuator bounds can be enforced directly, yet teams still wrap learned predictors inside conservative fallback controllers whenever solver time or model mismatch spikes.
- **Gap Diagnosis**: Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invariance assumptions that guarantee a next feasible plan exists, leaving a gap between fast high-dimensional planning and hard safety certificates.

## 5-Rung Why-Ladder

1. **What changed**: Instead of precomputing a full closed-loop policy over every possible state or committing blindly to one open-loop plan, the controller measures the live state, solves a constrained finite-horizon plan over the next N steps, applies only the first action, discards the rest, and replans from the new measurement.
2. **Why it helps**: Re-anchoring every short plan to the newly measured state injects fresh real-world feedback at every tick without paying the exponential cost of solving for a global policy across the whole state space, while explicit terminal sets keep the horizon from steering into a state with no legal future move.
3. **Why that matters** (`feedback_or_delay`): Physical systems face disturbances, sensor lag, and tight actuator bounds; closing the loop through frequent replanning bounds how far reality can drift between corrections before a safety margin runs out.
4. **Simple picture**: Picture walking through a crowded train station: you look ahead five paces, pick a path around moving people, take only the first step, look up again to see who moved, and immediately plan a fresh five-pace path from where your foot actually landed.
5. **Disproof test**: If a receding-horizon controller with a learned dynamics model keeps hitting infeasible planning steps or crossing safety boundaries even when the replanning rate is doubled and the terminal set is tightened, then model mismatch or unmodeled disturbances—not feedback delay—is the binding failure.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `plan`, `step`, `measure`, `safe`, `drift`, `buffer`

**Question & purpose**: How can a robot react to surprises in real time without pre-solving every possible situation in advance?

**Plain answer**: Look a few steps ahead from where you are right now. Pick a short plan that respects every physical limit. Take only the first step and throw the rest away. Measure where you landed, because wind or slip causes drift. Then build a fresh plan from that real spot. To stay safe over time, every short plan must end inside a buffer zone where another legal step always exists.

**What flips the answer**: This loop breaks if solving one short plan takes longer than the time before the system drifts past its safe buffer, or if the predictor misjudges where the next step lands.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Driving on a foggy highway at night: your headlights only show a short stretch of road ahead, so you continuously adjust steering and speed to stay within a stopping buffer rather than trying to memorize every curve of the whole trip beforehand.

**What the analogy does not preserve**: A human driver relies on informal intuition for what counts as a safe stopping distance, whereas model predictive control solves an explicit constrained optimization at every tick and needs a mathematical terminal set so the solver does not become infeasible one step later.

**Transfer puzzle**: A warehouse forklift uses a short-horizon planner that respects speed and aisle-width limits at every planned step. Today it starts at a legal speed inside the aisle, yet three seconds later the planner reports no valid move exists and triggers an emergency halt. Explain why obeying every limit right now was not enough.

- **Strong**: Explains that satisfying current limits does not guarantee persistent feasibility: the forklift entered a state outside the control-invariant safe set where braking limits make a future wall violation unavoidable, so the short horizon was too greedy without a proper terminal invariant set.
- **Partial**: Notes that the planner did not look far enough ahead or that momentum carried the forklift too fast, but misses the distinction between currently legal states and states from which a legal plan continues to exist.
- **Misconception**: Claims the solver only failed because of a software bug or sensor noise, overlooking that even an exact model can drive into a doomed state if the terminal set is not control invariant.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Model Predictive Control (MPC)` | Repeated short-horizon planning that applies only the first step and re-measures | Turns an open-loop constrained optimization into a closed-loop feedback policy pi(x(t)) by re-solving from the measured state x(t) at every time step. |
| `Control-Invariant Set` | A safe buffer zone you can always stay inside | A set C such that from every state in C, some admissible control keeps the next state in C, providing the structural foundation for persistent feasibility. |
| `Backward Reachable Tube` | The set of starts that never dip into danger at any moment along the path | Scores a trajectory by the minimum signed distance h(x(tau)) over the entire horizon rather than only the final time, rejecting paths that cut through an avoid set and exit later. |

**Course-Repo Anchors**:
- `stanford-aa203-optimal-learning-control-concepts-research` — `analysis/lectures/11.md`: Derives backward reachable tubes for two-aircraft collision avoidance, introduces the online MPC loop, and defines persistent feasibility via control-invariant sets.

**Scope limits**: Anchor lecture 11 covers linear discrete-time MPC formulation, control-invariant set definitions, and low-dimensional grid reachability (up to roughly five or six dimensions), while deferring proofs of terminal-set conditions and learned-model approximations to later lectures.
