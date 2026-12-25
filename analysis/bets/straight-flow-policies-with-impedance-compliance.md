# 4-Step Optimal-Transport Flow Policies Wrapped in 1 kHz Soft Spring-Force + Lyapunov Safety Filters

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `boundary_constraint`

**Hypothesis**: Replacing 50-step curved diffusion action heads with 4-step straight optimal-transport flow chunks wrapped in a 1 kHz soft spring-force/friction-cone safety filter cuts manipulation cycle latency by >4x and cuts contact-jamming failures by >70% on tight-tolerance assembly.

**Why this is white space**: Learned VLA teams optimize vision backbones and diffusion steps in isolation while classical robotics labs hand-craft rigid planners; fusing few-step multimodal flows with low-level spring-damper compliance solves both speed and millimeter contact safety.

**Course mechanisms bounding the bet**:
- `mit-6s184-flow-matching-diffusion-concepts-research` — **Straight OT path Euler discretization bound**: Reducing path curvature slashes required solver forward passes from ~50 to ~4–10 for the same endpoint accuracy.
- `mit-64210-robotic-manipulation-concepts-research` — **Soft Spring-Force force bound & Coulomb friction-cone closure**: Rigid position control amplifies 2 mm camera jitter into destructive jamming forces; compliant stiffness caps contact force linearly with error.

**2-Week Falsifiable Prototype**: Benchmark peg-in-hole and mug-grasping under 2 mm injected pose noise in simulation comparing (A) 50-step diffusion + stiff position tracking vs. (B) 4-step OT flow + compliant soft spring-force controller; measure success rate, peak contact force, and control Hz.

**Kill Criteria (Disproof Test)**: Kill if 4-step OT flow loses >5% multimodal grasp success on branching obstacles compared to 50-step diffusion, or if compliance softens tracking too much for high-speed free-space placement.
