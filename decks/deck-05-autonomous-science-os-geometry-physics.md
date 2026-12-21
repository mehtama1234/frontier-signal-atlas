# DECK-05: Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing

> **Beating Small Lab Datasets with Rotation Rules, Energy Conservation & Failed-Run Logs**
> **Audience:** Science, Bio, Materials & Physics Teams · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing
*Conference Track Talk · 25 Minutes · DECK-05 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Beating Small Lab Datasets with Rotation Rules, Energy Conservation & Failed-Run Logs**

- Hard Limit: Sample Support
- Covers 3 frontier topics & 10 evidence-pinned trends
- Backed by fast CPU verification lab `lab06_equivariant_wetlab_funnel` & 2 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing for Science, Bio, Materials & Physics Teams. State the plain question immediately without assuming background.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:sample_support`*

**Why does building known physical symmetries and lab failures into a model beat scraping ten times more data?**

- Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as a brand-new puzzle and break basic laws of physics when predicting outside past data. Real lab experiments cost too much to measure millions of cases for every angle and temperature.
- Outside the small set of molecules or physical states seen during training, unconstrained programs drift into impossible predictions—creating energy from nothing or changing answers when an object simply rotates.
- Everyday words: shape, turn, law, failed, furnace

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Hard Limit
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:geometry-invariants-and-scientific-discovery`*

**Five direct cause-and-effect steps with zero vague words.**

- Why 1: Why do standard predictors fail on new molecules or unseen physical conditions? -> They memorize raw coordinates instead of the physical rules that stay true when an object rotates or shifts.
- Why 2: Why can teams not simply run enough lab tests to cover every possible case? -> Possible combinations of atoms and conditions grow explosively while real lab tests take time and money.
- Why 3: Why do unconstrained physics predictors blow up over long simulations? -> Tiny violations of energy or mass conservation add up every step until the numbers explode.
- Why 4: Why does building symmetry directly into the program save huge amounts of lab data? -> One real measurement automatically teaches the program every rotated or shifted version of the same object.

> **Speaker Notes:** Land on Why 5: Too Few Examples: real-world lab measurements are sparse, so built-in physical rules and direct lab tests must guide the search.

---
## Slide 4: Why the Modern Fix Works (Direct Cause)
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Building known physical rules—such as rotation symmetry and conservation of energy—directly into the program's structure restricts answers to physically valid ones. Pairing predictions with automated lab checks and logging every failed experiment keeps discovery grounded in reality.**

- What changed: Scientific AI pipelines build rotation rules, shape-conservation rules, and failed lab outcomes directly into model structure and experiment filters.
- Direct cause: Built-in symmetry rules collapse all rotated copies of a problem into one shared family, and logging failed lab attempts prunes dead regions of candidate space.
- Physical reality: Because physical laws stay the same when a molecule rotates, building that rotation rule directly into the program teaches every angle from a single real lab measurement.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*Three-Angle Reality Check · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:geometry-invariants-and-scientific-discovery`*

**Key signals across 10 pinned trends in this pillar.**

- Long-Context Attention & Hardware Memory-Movement Walls: Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codeba
- Equivariant & Geometric Priors for Molecules, Graphs & 3D Fields: Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations ofte
- Operator Lifting & State-Space Linearization of Nonlinear Systems: The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of obs
- Sparse Symbolic & Equation Discovery from Noisy Measurements: Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical di

> **Speaker Notes:** Contrast what math proves with what labs ship and where real companies currently hit walls.

---
## Slide 6: Measured Verification: lab06_equivariant_wetlab_funnel
*Repeatable CPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.**

- stability only hits per 100: 15.2
- pass fail active hits per 100: 33.4
- physical hit lift: 2.2

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: Autonomous Science OS — Symmetry-Guided Discovery & Wet-Lab Funnels
*Platform Architecture Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Builds rotation rules, energy-conservation checks, and failed lab-run logs directly into discovery programs so limited physical lab budgets find far more working materials.**

- Studio routes: /labs, /evidence
- UI modules: @mehtama1234/signal-desk-ui/boards (Concept, DeckMap, Flagship, Proof, Why), @mehtama1234/signal-desk-ui/charts (Active-learning funnel & hit-lift charts)
- Failure mode avoided: Training discovery models only on published positive hits while discarding failed bench/furnace outcomes.

> **Speaker Notes:** Connect the research findings directly to the live platform architecture.

---
## Slide 8: Where This Rule Holds — and Where It Stops
*Exact Boundary · No Analogies · ~2.0 min · Layout: `before_after` · Visual: `before_after:geometry-invariants-and-scientific-discovery`*

**Direct cause-and-effect scope without metaphors or shortcuts.**

- Where this rule stops: Exact symmetries can break in real hardware or biology when gravity, friction, or solvent boundaries pick out a preferred direction.
- Condition that flips the answer: Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent.
- Linked Stress Tests: 4 measured benchmarks

> **Speaker Notes:** State directly where the rule stops working—no analogies, just exact physical and logical boundaries.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:geometry-invariants-and-scientific-discovery`*

**If unconstrained models trained only on positive hits match symmetry-guided, failure-aware filters across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind.**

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
