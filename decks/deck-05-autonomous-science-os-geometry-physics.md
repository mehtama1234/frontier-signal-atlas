# DECK-05: Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing

> **Beating Small Lab Datasets with Rotation Rules, Energy Conservation & Failed-Run Logs**
> **Audience:** Science, Bio, Materials & Physics Teams · **Duration:** 25 min (11 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing
*Conference Track Talk · 25 Minutes · DECK-05 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Beating Small Lab Datasets with Rotation Rules, Energy Conservation & Failed-Run Logs**

- Hard Limit: Sample Support
- Covers 3 frontier topics & 10 evidence-pinned trends
- Verified by CPU lab `lab06_equivariant_wetlab_funnel` & 2 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce Autonomous Science OS: Built-In Physical Laws & Direct Lab Testing for Science, Bio, Materials & Physics Teams. State the plain question immediately without assuming background.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:sample_support`*

**Why does building known physical symmetries and lab failures into a model beat scraping ten times more data?**

- Problem: Real lab experiments cost too much to measure millions of cases for every angle and temperature
- Why it is hard: Outside the small set of molecules or physical states seen during training, unconstrained programs drift into impossible predictions
- Everyday words: shape, turn, law, failed, furnace

> **Speaker Notes:** Full context: Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as a brand-new puzzle and break basic laws of physics when predicting outside past data. Real lab experiments cost too much to measure millions of cases for every angle and temperature. Outside the small set of molecules or physical states seen during training, unconstrained programs drift into impossible predictions—creating energy from nothing or changing answers when an object simply rotates.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Hard Limit
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:geometry-invariants-and-scientific-discovery`*

**Five direct cause-and-effect steps with zero vague words.**

- Why 1: They memorize raw coordinates instead of the physical rules that stay true when an object rotates or shifts
- Why 2: Possible combinations of atoms and conditions grow explosively while real lab tests take time and money
- Why 3: Tiny violations of energy or mass conservation add up every step until the numbers explode
- Why 4: One real measurement automatically teaches the program every rotated or shifted version of the same object

> **Speaker Notes:** Full 5-Whys landing on Why 5: Why 5: What hard limit sits at the bottom? Too Few Examples: real-world lab measurements are sparse, so built-in physical rules and direct lab tests must guide the search.

---
## Slide 4: Why the Modern Fix Works (Direct Cause)
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Building known physical rules—such as rotation symmetry and conservation of energy—directly into the program's structure restricts answers to physically valid ones**

- What changed: Scientific AI pipelines build rotation rules, shape-conservation rules, and failed lab outcomes directly into model structure and experiment filters
- Direct cause: Built-in symmetry rules collapse all rotated copies of a problem into one shared family, and logging failed lab attempts prunes dead regions of candidate space
- Physical rule: Because physical laws stay the same when a molecule rotates, building that rotation rule directly into the program teaches every angle from a single real lab measurement

> **Speaker Notes:** Walk left-to-right across the 2.5D plate. Full mechanism: Building known physical rules—such as rotation symmetry and conservation of energy—directly into the program's structure restricts answers to physically valid ones. Pairing predictions with automated lab checks and logging every failed experiment keeps discovery grounded in reality.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*Three-Angle Reality Check · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:geometry-invariants-and-scientific-discovery`*

**Key gaps across 10 pinned trends in this pillar.**

- Long-Context Attention & Hardware Memory-Movement Walls — deploying (waiting or movement)
- Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields — inflecting (sample support)
- Operator Lifting & State-Space Linearization of Nonlinear Systems — emerging (boundary constraint)
- Sparse Symbolic & Equation Discovery from Noisy Measurements — deploying (information)

> **Speaker Notes:** Gap diagnoses (SHA-256 pinned): Long-Context Attention & Hardware Memory-Movement Walls [sha256:715a9984]: Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory tiers becomes the primary bottleneck. | Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields [sha256:805b4054]: Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations often run slower on standard matrix-multiply hardware than plain transformers, creating an ongoing trade-off between data scarcity and hardware throughput.

---
## Slide 6: Measured Verification: lab06_equivariant_wetlab_funnel
*Repeatable CPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.**

- Hits per 100 furnace runs (positive-only filter): 15.2
- Hits per 100 furnace runs (pass + fail filter): 33.4
- Real lab success gain: 2.2x

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: Autonomous Science OS — Symmetry-Guided Discovery & Wet-Lab Funnels
*Platform Architecture Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Embeds rotational equivariance, topological invariants, and negative wet-lab failure logging into active discovery funnels so sparse physical furnace and assay budgets yield >2x realized hits**

- Live workspaces: /labs, /evidence
- Failure avoided: Training discovery models only on published positive hits while discarding failed bench/furnace outcomes
- Next 2-week target: Quantify negative-label active-learning hit lift and invariant-filtered SINDy recovery at 12% noise

> **Speaker Notes:** Full North Star thesis: Embeds rotational equivariance, topological invariants, and negative wet-lab failure logging into active discovery funnels so sparse physical furnace and assay budgets yield >2x realized hits.

---
## Slide 8: Where This Rule Holds — and Where It Stops
*Exact Boundary · No Analogies · ~2.0 min · Layout: `before_after` · Visual: `before_after:geometry-invariants-and-scientific-discovery`*

**Direct cause-and-effect scope without metaphors or shortcuts.**

- Where this rule stops: Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent
- Hard limit that governs this boundary: Sample Support
- Linked Stress Tests: 4 measured benchmarks

> **Speaker Notes:** Full boundary: Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:geometry-invariants-and-scientific-discovery`*

**If unconstrained models trained only on positive hits match symmetry-guided, failure-aware filters across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind**

- Kill gate: Kill negative-label active filtering if realized physical hit lift is <1.5x per 100 furnace runs
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Full disproof test: If unconstrained models trained only on positive hits match symmetry-guided, failure-aware filters across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind.

---
## Slide 10: Where This Field Is Headed — and Who Pays
*Next 3 to 5 Years & Commercial Opportunity · ~2.5 min · Layout: `three_lens` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Symmetry-locked discovery platform that combines positive and negative lab logs to double or triple physical lab hit rates**

- Year 1–3 shift: Physics-locked simulators predict molecular folding, catalysis, and weather extremes 1,000x faster than classical solvers while obeying conservation laws
- Year 5 horizon: Closed-loop automated wet labs design, synthesize, test, and update sparse physical equations continuously with human scientists setting goals
- Who pays: Pharmaceutical R&D teams, battery and semiconductor materials firms, chemical manufacturers, and energy grid operators
- Business model: Annual R&D platform license plus milestone or royalty sharing on verified new materials and drug candidates

> **Speaker Notes:** Year 1: Materials, battery, and drug teams log both failed and successful lab runs so active-learning selectors stop wasting furnace and bench time. Budget pain: Lab teams spend millions synthesizing candidates that look good in unconstrained simulations but fail immediately in physical ovens or assays. Stall risk: Proprietary labs hiding negative failed-run data, or physical synthesis bottlenecks where robots still cannot make newly proposed compounds.

---
## Slide 11: Next Steps & Q&A (WP-06)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:sample_support`*

**Full whitepaper: whitepapers/wp-06-geometry-invariants-and-scientific-discovery.md**

- Read WP-06: Why Baking Physical Laws Into Models Beats Blindly Scraping More Data
- Inspect all 10 trend packets and 2 pinned papers
- Run Zero-GPU lab `lab06_equivariant_wetlab_funnel` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
