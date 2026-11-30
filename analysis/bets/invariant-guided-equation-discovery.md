# Coordinate-Free & Topological-Invariant Filters for Sparse Scientific Model Discovery

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `information` × `boundary_constraint`

**Hypothesis**: Pruning candidate sparse-regression equations that violate coordinate-free invariance or global topological index conservation eliminates physically impossible spurious terms under high measurement noise.

**Why this is white space**: Sparse regression (SINDy) relies on local L0/L1 penalties that break down when noise corrupts numerical derivatives; global topological and geometric invariants provide a noise-robust discrete filter.

**Course mechanisms bounding the bet**:
- `eigensteve-concepts-research` — **SINDy sparse library recovery**: Derivative estimation amplifies measurement noise, causing thresholded least squares to drop small true terms or include spurious ones.
- `topology-geometry-course-concepts-research` — **Poincaré–Hopf index sum & Brouwer fixed-point obstruction**: Global discrete invariants remain unchanged under smooth perturbations and immediately rule out inconsistent vector-field candidates.

**2-Week Falsifiable Prototype**: Run SINDy on noisy trajectories of a 2D planar oscillator and a spherical flow, adding a post-regression invariant filter (index sum + frame-invariance check) and measuring exact-support recovery across noise levels 0%–20%.

**Kill Criteria (Disproof Test)**: Kill the bet if invariant filtering fails to improve exact equation recovery over weak-form SINDy at 10%+ measurement noise.
