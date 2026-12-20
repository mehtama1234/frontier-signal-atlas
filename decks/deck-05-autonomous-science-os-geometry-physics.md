# DECK-05: Autonomous Science OS: Symmetry, Conservation & Disproof-Driven Discovery

> **Beating Sparse Sample Support with Geometric Invariants & Closed-Loop Labs**
> **Audience:** Computational Science, Bio, Materials & Physics Teams · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: Autonomous Science OS: Symmetry, Conservation & Disproof-Driven Discovery
*Conference Track Talk · 25 Minutes · DECK-05 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Beating Sparse Sample Support with Geometric Invariants & Closed-Loop Labs**

- Binding Fundamental Limit: Sample Support
- Covers 3 SOTA themes & 10 evidence-pinned trends
- Backed by Zero-GPU lab `lab06_equivariant_wetlab_funnel` & 2 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce Autonomous Science OS: Symmetry, Conservation & Disproof-Driven Discovery for Computational Science, Bio, Materials & Physics Teams. State the plain question immediately.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:sample_support`*

**Why does building known physical symmetries and lab failures into a model beat scraping ten times more data?**

- Standard neural networks treat rotated molecules, shifted weather grids, or new chemical regimes as brand-new puzzles and violate basic conservation laws when extrapolating. Lab experiments are too expensive to collect millions of examples for every angle and temperature.
- Outside the narrow pocket of molecules or PDE states seen during training, unconstrained networks drift into physically impossible predictions—creating energy out of nowhere or breaking symmetry.
- Everyday words: shape, turn, law, failed, furnace

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Wall
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:geometry-invariants-and-scientific-discovery`*

**Five causal steps with zero circular words.**

- Why 1: Why do black-box predictors fail on new molecules or unseen physical regimes? -> They memorize surface coordinates instead of the underlying physical rules that stay true under rotation or shift.
- Why 2: Why can we not simply collect enough lab data to cover every possible case? -> Physical and biological search spaces grow exponentially while real experiments take time and money.
- Why 3: Why do unconstrained physics surrogates blow up over long rollouts? -> Small violations of energy or mass conservation accumulate every time step until the simulation explodes.
- Why 4: Why does encoding symmetry directly into the model save orders of magnitude in data? -> One real measurement automatically teaches the model every rotated or shifted version of the same object.

> **Speaker Notes:** Land on Why 5: The Sample Support Wall: sparse real-world measurements cannot cover vast scientific spaces unless built-in symmetries and disproof labs constrain the search.

---
## Slide 4: Why the Modern SOTA Mechanism Works
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Building known symmetries, conservation rules, and manifold geometry directly into the model's layers shrinks the search space to physically valid answers. Pairing proposals with automated wet-lab or simulator disproof tests keeps discovery grounded in reality.**

- What changed: Scientific AI pipelines build rotational equivariance, topological invariants, and negative wet-lab outcomes directly into model structure and active-learning filters.
- Causal mechanism: Symmetry constraints collapse all rotated copies of a problem into one shared family, and logging failed synthesis attempts prunes dead regions of candidate space.
- Physical picture: If you know a balanced coin behaves the same upside down, you do not need to flip it in every room orientation to trust its odds.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*3-Lens SOTA Triangulation · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:geometry-invariants-and-scientific-discovery`*

**Key signals across 10 pinned trends in this pillar.**

- Long-Context Attention & Hardware Memory-Movement Walls: Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codeba
- Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields: Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations ofte
- Operator Lifting & State-Space Linearization of Nonlinear Systems: The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of obs
- Sparse Symbolic & Equation Discovery from Noisy Measurements: Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical di

> **Speaker Notes:** Contrast what theorems prove with what labs ship and where production teams currently hit walls.

---
## Slide 6: Measured Verification: lab06_equivariant_wetlab_funnel
*Deterministic Zero-GPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.**

- stability only hits per 100: 15.2
- pass fail active hits per 100: 33.4
- physical hit lift: 2.2

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: Autonomous Science OS — Symmetry-Guided Discovery & Wet-Lab Funnels
*Platform North Star Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Embeds rotational equivariance, topological invariants, and negative wet-lab failure logging into active discovery funnels so sparse physical furnace and assay budgets yield >2x realized hits.**

- Studio routes: /labs, /evidence
- signal-desk-ui modules: @mehtama1234/signal-desk-ui/boards (Concept, DeckMap, Flagship, Proof, Why), @mehtama1234/signal-desk-ui/charts (Active-learning funnel & hit-lift charts)
- Anti-pattern avoided: Training discovery models only on published positive hits while discarding failed bench/furnace outcomes.

> **Speaker Notes:** Connect the research findings directly to the production platform architecture and Signal-Desk UI boards.

---
## Slide 8: Everyday Mental Model — And Where It Stops
*Analogy & Honest Boundary · ~2.0 min · Layout: `before_after` · Visual: `before_after:geometry-invariants-and-scientific-discovery`*

**Every analogy illuminates a mechanism and hides a limit.**

- Familiar situation: A mapmaker who knows distances stay the same when you rotate a map, so one compass measurement works in every direction.
- What the analogy does NOT preserve: Exact symmetries can break in real hardware or biology when gravity, friction, or solvent boundaries pick out a preferred direction.
- Linked Collision Bets: 4 measured bets

> **Speaker Notes:** Explicitly call out what the analogy does not preserve—this prevents audience over-generalization.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:geometry-invariants-and-scientific-discovery`*

**If unconstrained black-box models trained only on positive hits match equivariant, failure-aware filters in rotated rollouts and physical furnace hit rate at small sample sizes, this limit does not bind.**

- Kill gate: K
- Kill gate: i
- Kill gate: l
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** State the exact falsification criterion clearly.

---
## Slide 10: Next Steps & Q&A (WP-06)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:sample_support`*

**Full whitepaper: whitepapers/wp-06-geometry-invariants-and-scientific-discovery.md**

- Read WP-06: Why Baking Physical Laws Into Models Beats Blindly Scraping More Data
- Inspect all 10 trend packets and 2 pinned papers
- Run Zero-GPU lab `lab06_equivariant_wetlab_funnel` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
