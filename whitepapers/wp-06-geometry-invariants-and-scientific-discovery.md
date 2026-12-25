# WP-06: Why Baking Physical Laws Into Models Beats Scraping More Data

> **Models trained only on public wins fail in real laboratories; building physical laws into the model and logging failed experiments cuts wasted furnace and bench runs.**
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Binding Limit:** Too few real-world examples

## How Scientific AI Programs Process Molecules and Measurements

**Why do general prediction programs struggle when asked to forecast physical experiments?**

An AI program stores billions of fixed numbers that multiply with your input to predict a number, shape, or outcome. Moving those stored numbers from memory across chip wires takes far longer than multiplying them.

In coding or math, a strict pass-or-fail test can check every answer directly. In chemistry, materials science, and physics, real laboratory tests are slow and expensive, so teams never have enough measurements to cover every angle, temperature, and molecule. When a model has no built-in physical rules, it treats each rotated or shifted version of the same molecule as a brand-new puzzle.

## Why Symmetry Rules and Failure Logs Outperform Bigger Datasets

**Why does building known physical symmetries and failed lab outcomes into a model beat scraping ten times more public data?**

A physical law does not change just because you turn an object sideways or relabel its coordinates. Models that ignore that structure waste huge amounts of data relearning the exact same rule from every angle. Recording failed lab runs alongside built-in symmetries focuses scarce experiments on candidates that actually work in reality.

- **What goes wrong in practice:** Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as an unrelated problem and break basic laws of physics—such as energy conservation—when predicting outside past data.
- **Why data collection alone cannot fix it:** Possible combinations of atoms and operating conditions grow explosively, while real lab benches and furnaces can only test a tiny fraction of them.
- **How built-in physical rules work:** Encoding rotation symmetry and conservation laws directly into the program's math restricts outputs to physically valid answers, while logging every failed synthesis run steers automated planners away from dead ends.

## Five Causal Steps From Sparse Lab Data to Physical Discovery

**Why do unconstrained predictors break down outside their training measurements?**

1. **Why do standard predictors fail on new molecules or unseen physical conditions?**
   They memorize raw coordinate numbers instead of the physical rules that stay true when an object rotates or shifts in space.
2. **Why can teams not simply run enough lab tests to cover every possible case?**
   Possible combinations of atoms and conditions grow explosively while real laboratory experiments take substantial time and money.
3. **Why do unconstrained physics predictors blow up over long simulations?**
   Tiny violations of energy or mass conservation compound at every time step until the simulated numbers diverge from reality.
4. **Why does building symmetry directly into the program save huge amounts of lab data?**
   One real measurement automatically teaches the program every rotated or shifted version of the exact same physical object.
5. **Why does this problem hit a hard limit that brute-force sampling cannot overcome?**
   Real-world laboratory measurements are fundamentally sparse (too few examples), so built-in physical rules and direct pass-or-fail lab tests must guide the search.

## How Symmetry-Guided, Failure-Aware Discovery Pipelines Work

**Why does combining rotation invariance with negative-result logging double real-world synthesis yield?**

- **What changed:** Scientific AI pipelines build rotation rules, conservation laws, and failed laboratory outcomes directly into model structure and experiment filters.
- **Direct causal mechanism:** Built-in symmetry rules collapse all rotated copies of a problem into one shared mathematical family, while logging failed lab attempts prunes unworkable regions of candidate space before scheduling new bench runs.
- **Which hard limit this addresses:** It overcomes the scarcity of real-world examples where physical experiments and unseen orientations are too costly to cover by brute-force sampling.
- **Concrete physical reality:** Because physical laws stay identical when a molecule turns in three-dimensional space, encoding that rotation rule directly into the model teaches every orientation from a single real laboratory measurement.
- **What would prove this wrong:** If unconstrained models trained only on positive hits matched symmetry-guided, failure-aware filters across rotated multi-step simulations and real laboratory hit rates at small sample sizes, this limit would not bind.

## Where Hard Symmetry Constraints Stop Helping

**Why can forcing strict symmetry into a model ever hurt prediction accuracy?**

Hard symmetry rules hurt accuracy if the real physical environment contains hidden symmetry-breaking effects—such as an external magnetic field, a directional heat gradient, or a container wall—that the model was strictly forbidden to represent.

## Evidence From Wet-Lab Funnel Simulation

**Why does filtering candidates with pass-or-fail synthesis logs outperform stability-only screening?**

In a deterministic laptop simulation comparing stability-only candidate screening against a pass-or-fail filter that records failed physical synthesis trials alongside symmetry rules:
- Screening on theoretical stability alone produced 15.2 active physical hits per 100 furnace runs.
- Recording failed physical synthesis trials alongside symmetry rules raised active physical hits to 33.4 per 100 furnace runs—a 2.2x lift in realized physical hits.

## Where Academic Theory, Research Labs, and Industry Disagree on Scientific AI

**Why do millions of virtual crystal or protein predictions still stall at the laboratory door?**

| Area | Hard Limit | Current Stage | University Findings | Research Lab Practice | Company Reality | Where the Gap Sits |
|---|---|---|---|---|---|---|
| **Long-context attention memory traffic** | Waiting on data movement | Deploying | Direct all-to-all attention links let every word compare against every other word in one step, avoiding sequential fading, but the score table grows quadratically with length. | Systems labs tile attention inside fast on-chip memory and share key-value tables across heads so chips spend less time moving saved context. | Serving providers use paged context memory and prefix sharing for long documents, yet time-to-first-token and decode speed still stall on memory wires. | All-to-all links enabled parallel training, but across whole codebases or long logs, moving stored keys and values across memory wires caps serving speed. |
| **Symmetry-preserving geometric models** | Too few examples | Inflecting | Geometric deep learning proves that restricting layers so rotating the input rotates the output identically cuts the number of training examples needed. | Scientific AI labs compare hard-wired symmetry rules against plain transformers trained with rotated copies of the data. | Drug-discovery and materials teams deploy symmetry-preserving networks because lab assays and quantum calculations cost too much to sample every 3D angle. | Enforcing exact symmetry slashes data requirements in 3D chemistry, yet custom symmetry math often runs slower on standard matrix chips than plain transformers. |
| **Linearizing nonlinear physical systems** | Hard boundary | Emerging | Operator theory proves that nonlinear dynamics act linearly on an infinite-dimensional space of measured functions, motivating learned coordinate lifts. | Control and physics labs train neural encoders to map nonlinear fluid flows and soft robots into compact linear coordinates. | Adoption stays in pilot stage because engineers must verify that a finite coordinate list stays stable across operating regimes without blowing up. | The exact linear operator requires infinite functions, while computers must pick a finite list that may fail outside tested regimes. |
| **Discovering compact equations from noisy data** | Missing information | Deploying | Symbolic discovery pairs libraries of candidate math terms with sparse regression and integral forms to recover readable equations from trajectories. | Labs test whether integral weak forms and ensembled thresholds survive real sensor noise better than direct time derivatives. | Fluid, chemical, and vibration engineering teams use compact discovered equations where human-readable physics is required for safety inspection. | Clean simulated systems recover exact equations, whereas real industrial sensors add noise and unmeasured external controls that distort derivative estimates. |
| **Coordinate-free curvature and relative motion** | Missing information | Emerging | Differential geometry measures true curvature directly through how neighboring free-fall paths accelerate apart, independent of arbitrary coordinate grids. | Scientific ML researchers encode coordinate-free invariants and relative-separation observables into simulators so models do not confuse frame tilt with real force. | Precision systems—including gravitational-wave detectors, satellite gradiometers, and navigation—rely on differential measurements across separated sensors. | Physics defines curvature cleanly without coordinate artifacts, while many ML pipelines still train on raw coordinate grids that mix frame motion with physical force. |
| **Topological defect counting and global checks** | Hard boundary | Inflecting | Topology uses integer conservation laws—such as defect indices summing to 2 on a sphere and 0 on a torus—to check whether smooth fields match global surface shape. | Formal verification and math-AI groups pair theorem provers with integer defect checks to prune impossible conjectures early. | Mesh, graphics, fluid, and liquid-crystal pipelines use defect counting as an automated audit to catch broken boundaries. | Global integer laws provide ironclad impossibility checks, yet they cannot locate where a defect sits or handle noisy measurements that break smooth-field assumptions. |
| **All-atom protein structure and design** | Too few examples | Inflecting | Structural-biology models expanded from single chains to full complexes covering proteins, DNA, RNA, and small-molecule binders. | Labs pair structure diffusion generators with sequence designers to propose thousands of candidate binders on computers, aided by open-weight models. | Biotech teams find that high computer structure confidence does not guarantee real cell binding, solubility, or safety, keeping physical assays central. | Predicting a static 3D pose became cheap, yet living cells are dynamic water-filled environments where off-target toxicity and sparse binding data limit translation. |
| **Virtual materials generation vs. synthesis** | Late feedback | Bottlenecked | Materials audits show that zero-temperature thermodynamic stability is only a necessary filter, not proof that a crystal can actually be made in a furnace. | DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned generators design crystals for specific electronic or magnetic traits. | Battery and chip R&D teams drown in millions of virtual crystals while quantum calculations and furnace runs validate only dozens per month. | Candidate generation scaled 10,000x faster than verification; without synthesizability scoring and fast physical testing, virtual crystals pile up at the furnace door. |
| **Neural weather and fluid surrogates** | Hard boundary | Deploying | Research contrasts neural weather operators against classical differential-equation solvers, focusing on long-rollout drift and conservation violations. | DeepMind and Microsoft run 10-to-15-day global weather ensembles far faster and cheaper than supercomputer numerical weather models. | Weather agencies and grid operators use neural surrogates for fast screening while keeping classical physics solvers for extreme unprecedented storms. | Neural surrogates excel inside historical weather archives, yet break down on extreme climate events where exact conservation laws govern behavior. |
| **Self-driving robotic wet laboratories** | Late feedback | Emerging | Autonomous-science groups connect automated experiment planners with robotic powder handlers, furnaces, and X-ray diffraction readers. | Closed-loop labs feed real synthesis failures and yields directly back into planners, uncovering working recipes missed by literature mining. | Robotic labs hit physical friction—clumped powders, contaminated pipettes, ambiguous spectra, and maintenance—making hardware reliability the real speed limit. | Digital proposals scale effortlessly, yet physical discovery only speeds up when robotic assays return clean pass-or-fail measurements every cycle. |

## How Scientific AI Evolves From 2026 to 2031

**Why will failed bench runs become the highest-value training data in materials and drug discovery?**

- **First shift (2027–2028):** Drug, battery, and materials labs combine symmetry-preserving models with automated logging of failed bench and furnace experiments to double real-world hit rates.
- **Next bottleneck (2028–2030):** Physical laboratory throughput—synthesizing, measuring, and characterizing real compounds—replaces digital candidate generation as the slowest step in discovery.
- **What stays hard through 2031:** Real chemistry and biology contain hidden environmental effects—such as solvents, impurities, and heat gradients—that still require direct physical testing to confirm.
- **Everyday 2031 operation:** Closed-loop discovery labs pair physics-constrained predictors with automated experimental benches that treat every failed synthesis run as high-value training data.

## Commercial Infrastructure for Physics-Constrained Discovery

**Why do proprietary archives of failed physical experiments outlast models trained only on public papers?**

- **Who buys:** Pharmaceutical R&D groups, specialty chemicals and battery-materials companies, climate and weather forecasters, and aerospace and engineering simulation teams.
- **Winning product categories:** Physics-constrained discovery engines, negative-result lab data platforms, fast weather and fluid surrogates, and closed-loop synthesis planners.
- **Durable moat vs. commodity:** Models trained only on public papers are easy to replicate and commoditize; proprietary archives of both successful and failed physical experiments paired with symmetry-safe solvers form a lasting moat.
- **How buyers measure value:** Buyers pay to cut expensive wet-lab and furnace trial cycles by 2x or more while shrinking time from candidate idea to verified material.

## Pinned Scientific Discovery Sources and Draft Review Gate

**Why must every discovery claim point to an exact, unchanged source file before publication?**

Because lab hit rates and simulation results can be misquoted across drafts, pinning SHA-256 fingerprints and keeping `claims_allowed: false` guarantees every number can be traced directly to its inspected source.

| Pinned Source | SHA-256 (prefix) | Inspection Scope |
|---|---|---|
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` | `complete_source_read` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `73be8c075c7b431c` | `complete_source_read` |
