# Equivariant Koopman Lifting for Sample-Lean Nonlinear Control

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `sample_support` × `boundary_constraint`

**Hypothesis**: Constraining learned Koopman observable dictionaries to respect the physical system's known rotation/translation symmetries shrinks the data needed for accurate linear-operator prediction and keeps rollouts inside invariant state surfaces.

**Why this is white space**: Geometric deep learning focuses on static graphs/molecules while Koopman control focuses on unstructured polynomial/MLP observables; combining symmetry constraints with finite-dimensional linear closures is still rare in practice.

**Course mechanisms bounding the bet**:
- `ammi-geometric-deep-learning-2022` — **Curse of dimensionality & group equivariance**: Unstructured function classes need exponentially many samples in dimension; equivariance shares weights across symmetry orbits.
- `eigensteve-concepts-research` — **Koopman invariant subspace closure**: Finite-dimensional linear prediction stays accurate only if the lifted observables span an approximately invariant subspace.

**2-Week Falsifiable Prototype**: Train standard MLP-Koopman vs. SE(2)-equivariant Koopman models on 50 trajectories of a planar rigid-body / pendulum-cart benchmark and evaluate multi-step prediction error on rotated/shifted initial states.

**Kill Criteria (Disproof Test)**: Kill the bet if equivariant observables show no multi-step rollout advantage over standard data-augmented Koopman models once training trajectories exceed 200 episodes.
