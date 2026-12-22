# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** shape, turn, law, failed, furnace

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why does building known physical symmetries and lab failures into a model beat scraping ten times more data?

A physical law does not change just because you turn a camera sideways or relabel coordinates. Models that ignore that shape must waste huge amounts of data relearning the same rule from every angle. Recording failed lab runs alongside symmetries focuses sparse experiments on real physical hits.

## 5-Rung Why-Ladder (Fundamental Limit: `sample_support`)
1. **What changed:** Scientific AI pipelines build rotation rules, shape-conservation rules, and failed lab outcomes directly into model structure and experiment filters.
2. **Why it helps:** Built-in symmetry rules collapse all rotated copies of a problem into one shared family, and logging failed lab attempts prunes dead regions of candidate space.
3. **Why that matters:** It overcomes the sample_support limit where real physical experiments and rare unseen angles are too costly to cover by brute-force sampling.
4. **Simple picture:** Because physical laws stay the same when a molecule rotates, building that rotation rule directly into the program teaches every angle from a single real lab measurement.
5. **What would disprove it:** If unconstrained models trained only on positive hits match symmetry-guided, failure-aware filters across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** A mapmaker who knows distances stay the same when you rotate a map, so one compass measurement works in every direction.
- **Where the analogy breaks:** Exact symmetries can break in real hardware or biology when gravity, friction, or solvent boundaries pick out a preferred direction.
- **Boundary / counterexample:** Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent.
- **Transfer puzzle:** A chemistry lab trains a predictor only on published successful reactions and ignores all 80% of failed bench trials in its lab notebooks. *Why will the predictor keep recommending dead-end recipes, and what simple data habit fixes it?*
  - *Strong answer:* Explains that omitting failed trials creates severe sample-support bias where the model never sees failure boundaries, and recommends logging pass and fail outcomes in every active batch.
  - *Common misconception:* Assumes training only on clean, successful examples produces a cleaner predictor.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **SE(2)/SE(3) Equivariance** (Guaranteeing outputs rotate cleanly whenever the input turns.), **Weak-Form / Invariant SINDy** (Finding compact governing equations that stay valid under coordinate changes and noise.), **Negative-Label Active Learning** (Learning from failed furnace runs so you stop testing dead-end recipes.)
- **Source:** `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` (SHA-256: `05e1c3685eb2ae60…`)
- **What proof does not establish:** Toy rigid-body and simulated 100-furnace-run funnels do not capture specific chemical kinetic barriers in novel crystal families.
