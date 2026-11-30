# Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `sample_support`

## Provenance

- **Trend ID**: `trend:geometric-symmetry-inductive-priors`
- **Theme**: `representation_geometry_and_efficient_models`
- **Primary Anchor Source**: `ammi-geometric-deep-learning-2022/analysis/lectures/session-03.md` (`sha256: 805b40547d5a278c...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be equivariant—so transforming input before a layer matches transforming output after it—shrinks the hypothesis space without discarding the true function while preserving relative part pose.
- **Industrial Lab Signal**: Scientific AI labs debate hard-wired rotational and permutation equivariance against scale-heavy data augmentation and canonicalized transformers, finding that exact geometric priors shine when labeled 3D data is scarce while unconstrained architectures catch up when massive simulation corpora exist.
- **Industry Deployment Signal**: Drug-discovery, materials-screening, and molecular-dynamics teams deploy equivariant graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation by brute-force sampling.
- **Gap Diagnosis**: Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations often run slower on standard matrix-multiply hardware than plain transformers, creating an ongoing trade-off between data scarcity and hardware throughput.

## 5-Rung Why-Ladder

1. **What changed**: Instead of letting a neural network search over arbitrary functions and hope data augmentation teaches every rotation or node reordering, designers restrict every hidden layer to commute with the domain's symmetry group before producing an invariant final answer.
2. **Why it helps**: Removing candidate functions that violate known domain symmetries shrinks the search space so far fewer labeled examples are needed to pin down the right rule, while keeping intermediate layers equivariant preserves how object parts sit relative to one another.
3. **Why that matters** (`sample_support`): In high-dimensional domains like 3D molecules and graphs, the number of samples needed to cover every pose and node ordering grows exponentially; without symmetry sharing, even huge datasets leave most orientations unsupported.
4. **Simple picture**: Picture teaching a child to recognize a wooden chair: if you build the rule so turning the chair simply turns the mental picture of its legs and back together, one view teaches every angle, whereas throwing away part positions early makes a pile of loose chair parts look like a whole chair.
5. **Disproof test**: If an unconstrained network trained with random pose augmentation matches the out-of-orientation generalization of an equivariant network using the exact same small labeled dataset, then hard symmetry constraints are not reducing the sample-support bottleneck.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `turn`, `rule`, `part`, `pose`, `shrink`, `data`

**Question & purpose**: How can a learner recognize a 3D shape or molecule from any angle without seeing thousands of rotated examples of every single one?

**Plain answer**: Build the learner so every inner rule respects a known turn or shift of the world. Turning the input first and then running the rule must give the same answer as running the rule first and then turning the output. That choice shrinks the set of allowed rules without throwing away the true one, so much less data is needed. Keeping each part's pose intact inside the middle layers stops a scrambled pile of parts from looking like the real whole.

**What flips the answer**: If the true task actually depends on orientation—like telling the letter b from the letter q—baking in full turn-blindness throws away the right answer.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Cutting paper snowflakes or checking a map with a compass: rotating the map rotates every road and landmark together while keeping their relative layout intact, so you do not need to re-learn the city from scratch every time you face a new direction.

**What the analogy does not preserve**: A paper map is a single flat 2D rotation, whereas geometric deep learning applies one abstract symmetry group across many hidden channel spaces and curved surfaces where local coordinate frames can twist from point to point.

**Transfer puzzle**: A materials team builds a crystal-property predictor where every hidden layer immediately averages all atom features into a single rotation-blind summary. The model recognizes which elements are present, yet fails to distinguish two isomers with the exact same atoms arranged in different 3D shapes. Explain why and how to fix the middle layers.

- **Strong**: Explains that making intermediate layers fully invariant throws away the relative pose of atomic parts (just like scrambling facial features); recommends keeping hidden layers equivariant so relative geometry is preserved until the final invariant readout.
- **Partial**: Notes that averaging too early loses 3D shape or relative positions, without distinguishing middle-layer equivariance from final-layer invariance.
- **Misconception**: Suggests collecting more rotated copies of both isomers, missing that a rotation-blind middle layer maps both shapes to the same representation regardless of dataset size.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Group Equivariance` | Turning the input before the layer equals turning the output after it | Condition f(rho_0(g) x) = rho_1(g) f(x) ensuring that symmetry transformations pass consistently through intermediate feature representations while preserving relative part pose. |
| `Group Representation` | How one symmetry rule moves the numbers inside each layer | A linear action rho(g) mapping each abstract group element to an invertible matrix on a signal space such that rho(gh) = rho(g)rho(h). |
| `Invariance vs. Equivariance` | Ignoring a turn at the final answer versus tracking it through the middle | Invariance is the special case where rho_1(g) = I; useful for final classification labels, but destructive in intermediate layers where relative pose distinguishes wholes from scrambled parts. |

**Course-Repo Anchors**:
- `ammi-geometric-deep-learning-2022` — `analysis/lectures/session-03.md`: Establishes why symmetry shrinks statistical error without raising approximation error, defines groups, actions, and representations, and proves why middle layers must be equivariant rather than invariant.

**Scope limits**: Anchor AMMI Session 3 defines the symmetry, group representation, and equivariance conditions while deferring concrete equivariant convolution constructions, scale separation, and empirical comparisons against data augmentation to later sessions.
