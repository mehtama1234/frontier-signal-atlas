# 3D Persistent Point-Anchor Hybridization Inside Generative Multi-Sensor Driving Simulators

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `sample_support` × `boundary_constraint`

**Hypothesis**: Anchoring a generative driving world model (Genie/Cosmos-style camera + LiDAR synthesis) to an explicit persistent 3D point/Gaussian scene scaffold will preserve rare long-tail visual diversity while enforcing geometric loop closure and LiDAR-camera occlusion consistency across 30+ second counterfactual maneuvers.

**Why this is white space**: Pure video world models excel at rare semantic events (snow on the Golden Gate Bridge, wrong-way cars) but drift in 3D geometry and LiDAR consistency over long turns, whereas pure 3D/4D geometric reconstructions (3DGS, PointWorld) preserve rigid loop closure but cannot invent unseen weather or novel hazards.

**Course mechanisms bounding the bet**:
- `upenn-cis6280-world-models-concepts-research` — **Persistent 3D/4D Point-World Projection (L15–L16) & Self-Forcing++ Long-Horizon Windows (L14)**: Camera-space 2D rollouts accumulate unanchored reprojection drift whenever objects leave the short KV window, whereas explicit 3D coordinates enforce multi-view geometric consistency.
- `ammi-geometric-deep-learning-2022` — **SE(3) Rigid-Motion Equivariance & Gauge Consistency**: Sensor predictions across synchronized camera and LiDAR frames must transform consistently under ego-vehicle SE(3) pose changes or downstream perception stacks see contradictory obstacles.

**2-Week Falsifiable Prototype**: Build a 360-degree / multi-turn driving intersection testbed comparing pure 2D video-rollout conditioning vs. 3D persistent point-scaffold conditioning under counterfactual lane-change maneuvers; measure LiDAR-to-RGB occlusion agreement, loop-closure reprojection error, and rare-weather prompt adherence.

**Kill Criteria (Disproof Test)**: Kill if adding the 3D point scaffold fails to cut 30-second loop-closure and LiDAR-RGB mismatch by at least 3x, or if enforcing 3D anchors collapses rare-event diversity to static log-replay quality.
