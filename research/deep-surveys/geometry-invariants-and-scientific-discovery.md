# Deep Survey: Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

- **Pillar Slug:** `geometry-invariants-and-scientific-discovery`
- **Primary Fundamental Limit:** `sample_support`
- **Covered Themes:** `representation_geometry_and_efficient_models`, `scientific_discovery_and_structure_recovery`, `ai_for_science_bio_and_materials`
- **Provenance:** Synthesized strictly from verified local files under `analysis/trends/`, `analysis/bets/`, and `data/bet-results.json`.

## Why This Problem Exists (First-Principles Opening)

**Why do standard AI predictors fail on new molecules, unseen weather extremes, or real lab benches even after reading millions of past examples?**

- **Why the problem exists:** Standard models memorize raw coordinates and patterns from past wins. Turn a molecule sideways, change a chamber's temperature, or step outside historical records, and the model treats a familiar physical system as an unfamiliar puzzle—even breaking conservation of energy or proposing crystals that cannot be made in a furnace.
- **Why naive fixes fail:** Scraping more public papers or generating millions of virtual candidates without physical constraints does not work, because the space of possible atomic arrangements grows explosively while real lab experiments cost time and money—and public literature hides failed recipes. In our benchmark simulations, ranking crystals by stability alone yielded only 16 real hits per 100 furnace runs, whereas logging failed runs lifted real hits to 35 per 100.
- **What fundamental limit governs it:** **Too few real-world examples** (`sample_support`) paired with **hard physical boundaries** (`boundary_constraint`). Building known symmetries and conservation laws directly into the model lets one measurement cover every rotated or shifted copy—cutting rotated rollout error 4.3× with just 50 trajectories—while logging failed lab runs keeps discovery grounded in reality.

## 1. Covered Frontier Trends (3-Lens Triangulation)

### Theme: Representation, Geometry & Efficient Sequence/Field Models
*How do symmetry, memory-movement limits, and linear lifts keep models from choking on high dimensions?*

#### Long-Context Attention & Hardware Memory-Movement Walls (`analysis/trends/attention-memory-movement-wall.json`)
- **Maturity:** `deploying` | **Limit:** `waiting_or_movement` | **Pinned Source:** `stanford-course-concepts-research/analysis/lectures/cme295-01.md` (`sha256:715a9984f5de`)
- **Academia:** Sequence-modeling foundations show that self-attention removes the vanishing-signal chain of recurrent summaries by letting every word piece compare its query directly against every key in one hop, yet that all-pairs score table grows quadratically with word-piece count.
- **Industrial Lab:** Systems and architecture labs attack the quadratic score table and growing saved-memory table with IO-aware tiled attention chip programs, grouped-query sharing, and hybrid recurrent-attention blocks so accelerators spend cycles computing rather than hauling data from main memory.
- **Industry:** Cloud inference providers deploy paged saved-memory blocks, prefix caching, and low-bit packed context windows to serve long-document coding and agent workloads, where time-to-first-word-piece and per-word-piece decode latency are dominated by memory bandwidth rather than raw arithmetic throughput.
- **Gap Diagnosis:** Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory tiers becomes the primary bottleneck.
- **Disproof Test:** If doubling the context length of a decoder model leaves per-word-piece decode latency flat while arithmetic utilization stays near hardware peak, then memory movement of the stored history is no longer the limiting wall.

#### Rotation- and Shift-Preserving Geometric Priors for Molecules, Graphs & 3D Fields (`analysis/trends/geometric-symmetry-inductive-priors.json`)
- **Maturity:** `inflecting` | **Limit:** `sample_support` | **Pinned Source:** `ammi-geometric-deep-learning-2022/analysis/lectures/session-03.md` (`sha256:805b40547d5a`)
- **Academia:** Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be rotation- and shift-preserving—so transforming input before a layer matches transforming output after it—shrinks the hypothesis space without discarding the true function while preserving relative part pose.
- **Industrial Lab:** Scientific AI labs debate hard-wired rotational and permutation symmetry against scale-heavy data augmentation and canonicalized modern sequence networks, finding that exact geometric priors excel when labeled 3D data is scarce while unconstrained architectures catch up when massive simulation corpora exist.
- **Industry:** Drug-discovery, materials-screening, and molecular-dynamics teams deploy rotation- and shift-preserving graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation by brute-force sampling.
- **Gap Diagnosis:** Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom rotation- and shift-preserving multi-way array operations often run slower on standard matrix-multiply hardware than plain modern sequence networks, creating an ongoing trade-off between data scarcity and hardware throughput.
- **Disproof Test:** If an unconstrained network trained with random pose augmentation matches the out-of-orientation generalization of a rotation- and shift-preserving network using the exact same small labeled dataset, then hard symmetry constraints are not reducing the sample-support bottleneck.

#### Operator Lifting & State-Space Linearization of Nonlinear Systems (`analysis/trends/linear-operator-koopman-models.json`)
- **Maturity:** `emerging` | **Limit:** `boundary_constraint` | **Pinned Source:** `eigensteve-concepts-research/analysis/deep/koopman-operator.json` (`sha256:cc62eb7ebcab`)
- **Academia:** Koopman operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned lifting dictionaries so global linear control tools can replace brittle local tangent approximations.
- **Industrial Lab:** Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators advance by fixed linear updates.
- **Industry:** Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when payloads or friction shift.
- **Gap Diagnosis:** The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables. Finding a small finite dictionary that closes accurately across the whole operating region remains the central unsolved boundary.
- **Disproof Test:** If expanding the lifted coordinate dictionary fails to reduce multi-step rollout error or causes fitted linear updates to diverge outside the narrow training trajectory, then the chosen finite subspace does not approximately close under the dynamics.

### Theme: Scientific Discovery & Structure Recovery
*When can data reveal compact, trustworthy physical laws instead of opaque curve fits?*

#### Sparse Symbolic & Equation Discovery from Noisy Measurements (`analysis/trends/sparse-equation-discovery-sindy.json`)
- **Maturity:** `deploying` | **Limit:** `information` | **Pinned Source:** `eigensteve-concepts-research/analysis/deep/sindy.json` (`sha256:ab9814673dc6`)
- **Academia:** Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (sparse equation search), control extensions (`SINDYc`), and weak-form integral formulations to recover compact governing equations from measured trajectories without black-box neural weights.
- **Industrial Lab:** Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise, slow sampling, and unobserved actuation.
- **Industry:** Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection, parameter studies, and trajectory optimization.
- **Gap Diagnosis:** Clean simulated runs such as the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that easily inject false terms into the sparse fit.
- **Disproof Test:** If adding realistic sensor noise or omitting a required nonlinear term from the candidate library causes sparse regression to drop true terms or select fake ones—even when training error stays small—then sparse library recovery fails without cleaner rates or a better library.

#### Coordinate-Free Geometric Invariants in Physics & Scientific ML (`analysis/trends/curvature-invariants-physical-models.json`)
- **Maturity:** `emerging` | **Limit:** `information` | **Pinned Source:** `gravity-light-course-concepts-research/analysis/deep/curvature-geodesic-deviation.json` (`sha256:21034f6b72b0`)
- **Academia:** Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (`D^2 X / dt^2 = -K X`), showing that tidal relative acceleration between neighboring free-fall paths is coordinate-free and observable without leaving the space.
- **Industrial Lab:** Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators so models do not confuse arbitrary coordinate grids with real physical fields.
- **Industry:** Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across separated baselines because a single local point looks flat.
- **Gap Diagnosis:** Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with intrinsic curvature.
- **Disproof Test:** If two neighboring straightest paths on a curved sphere keep a constant separation regardless of latitude—or if a uniform field produces nonzero relative convergence between side-by-side falling objects—then the geodesic-deviation measure of curvature is falsified.

#### Topological Bookkeeping & Formal Invariant Verification (`analysis/trends/automated-conjecture-verification.json`)
- **Maturity:** `inflecting` | **Limit:** `boundary_constraint` | **Pinned Source:** `topology-geometry-course-concepts-research/analysis/deep/poincare-hopf.json` (`sha256:e7cdb820926e`)
- **Academia:** Algebraic and differential topology use integer conservation laws such as the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus), giving exact impossibility proofs invariant under smooth deformation.
- **Industrial Lab:** Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on impossible constructions.
- **Industry:** Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary conditions without inspecting every cell.
- **Gap Diagnosis:** Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field assumptions.
- **Disproof Test:** If a smooth tangent arrow field on a closed sphere has zero stagnation points everywhere—or if the signed winding counts around all isolated zeros sum to any integer other than 2—then the Poincare-Hopf invariant bookkeeping law is refuted.

### Theme: AI for Science, Bio/Drug Discovery & Materials Automation
*When AI proposes millions of molecules and crystals overnight, what separates real lab breakthroughs from virtual illusions?*

#### Biomolecular Structure Prediction & De Novo Protein Design (`analysis/trends/biomolecular-structure-and-de-novo-protein-design.json`)
- **Maturity:** `inflecting` | **Limit:** `sample_support` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and small-molecule ligands together.
- **Industrial Lab:** Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico, while open weights (Boltz-1/2) democratize academic and biotech iteration.
- **Industry:** Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety—keeping physical assays and clinical trials as the true gate.
- **Gap Diagnosis:** Predicting a static 3D crystal-like pose became cheap, yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit transfer.
- **Disproof Test:** If in-silico structure confidence scores predicted real wet-lab binding affinity, expression, and human toxicity with >95% precision without physical assays, wet-lab screening bottlenecks would disappear.

#### Generative Materials Discovery & Atomic-Scale Energy / Synthesizability Bottlenecks (`analysis/trends/generative-materials-discovery-and-dft-bottlenecks.json`)
- **Maturity:** `bottlenecked` | **Limit:** `feedback_or_delay` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Materials-informatics audits emphasize that thermodynamic stability on a zero-Kelvin energy hull from atomic-scale quantum calculations (density functional theory) is only a necessary filter—not proof that a crystal can actually be synthesized at realistic temperatures and pressures.
- **Industrial Lab:** Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties.
- **Industry:** Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates while expensive atomic-scale energy calculations, synthesis-recipe planning, and physical furnace runs validate only dozens per month.
- **Gap Diagnosis:** Candidate generation scaled 10,000× faster than verification: without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the bottleneck straight into atomic-scale calculation queues and wet-lab furnaces.
- **Disproof Test:** If >80% of AI-proposed inorganic crystals synthesized cleanly on the first furnace attempt without atomic-scale energy filtering or recipe iteration, verification and synthesizability would not be the bottleneck.

#### Neural Weather, Climate & Physical-Flow Equation Surrogates (`analysis/trends/neural-weather-climate-and-pde-surrogates.json`)
- **Maturity:** `deploying` | **Limit:** `boundary_constraint` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical grid-based physical-flow equation solvers, focusing on extreme-event bias, long-rollout drift, and conservation-law violations.
- **Industrial Lab:** DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models.
- **Industry:** Meteorological agencies, energy grid operators, and aerospace fluid-dynamics engineers deploy neural surrogates for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution events and regulatory certification.
- **Gap Diagnosis:** Neural surrogates excel inside historical reanalysis data distributions (such as ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter.
- **Disproof Test:** If purely data-driven neural surrogates preserved exact energy and mass conservation and beat physics solvers on unprecedented out-of-distribution storm intensities without physics constraints, conservation boundaries would not limit them.

#### Self-Driving Wet Labs & Closed-Loop Robotic Synthesis (`analysis/trends/self-driving-wet-labs-closed-loop-synthesis.json`)
- **Maturity:** `emerging` | **Limit:** `feedback_or_delay` | **Pinned Source:** `frontier-signal-atlas/data/frontier-sources-2026.md` (`sha256:f16ae7a8c4d8`)
- **Academia:** Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian and language-model experiment planners with robotic powder-handling, furnaces, and automated X-ray/spectroscopy characterization.
- **Industrial Lab:** Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses.
- **Industry:** Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous X-ray diffraction spectra, and hardware maintenance—making hardware reliability and negative-result logging the true throughput limit.
- **Gap Diagnosis:** Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle.
- **Disproof Test:** If robotic synthesis setups spent more hours clearing jammed hardware and misreading noisy spectra than running valid assays compared with human chemists, closed-loop labs would not accelerate discovery.

## 2. Collision Bet Memos & Measured Laptop Benchmark Verdicts

### Synthesizability-Gated Active-Learning Funnel for Generative Materials & Protein Design (`analysis/bets/closed-loop-dft-wetlab-active-verifiers.json`)
- **Colliding Limits:** `feedback_or_delay` × `sample_support` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Inserting a cheap synthesizability and precursor-cost filter trained on logged negative wet-lab failures between generative crystal/protein proposals and atomic-scale energy checks or bench assays triples realized lab hit rate per furnace-week.
- **Measured Simulation Summary (`data/bet-results.json`):** Logging both pass and fail furnace outcomes lifted realized physical hits per 100 runs from 16 (stability-only ranking) to 35 (2.19× lift).
- **Kill-Criteria Check:** Pass: realized physical hit lift 2.19× (>=1.5× kill threshold).

### Coordinate-Free & Topological-Invariant Filters for Sparse Scientific Model Discovery (`analysis/bets/invariant-guided-equation-discovery.json`)
- **Colliding Limits:** `information` × `boundary_constraint` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Pruning candidate sparse-regression equations that violate coordinate-free invariance or global topological index conservation eliminates physically impossible spurious terms under high measurement noise.
- **Measured Simulation Summary (`data/bet-results.json`):** At 12% measurement noise, post-regression topological-index + frame-invariance filtering raised exact equation support recovery from 54% (weak-form sparse equation search) to 85% (+31 pts).
- **Kill-Criteria Check:** Pass: +31 pt exact-support recovery gain over weak-form sparse equation search at >10% noise.

### Rotation- and Shift-Preserving Koopman Lifting for Sample-Lean Nonlinear Control (`analysis/bets/symmetry-aware-linear-control-lifts.json`)
- **Colliding Limits:** `sample_support` × `boundary_constraint` | **Benchmark Verdict:** `PROCEED`
- **Hypothesis:** Constraining learned Koopman observable dictionaries to respect the physical system's known rotation and translation symmetries shrinks the data needed for accurate linear-operator prediction and keeps rollouts inside invariant surfaces.
- **Measured Simulation Summary (`data/bet-results.json`):** `SE(2)` rotation- and shift-preserving Koopman lifting cut rotated multi-step rollout error from 0.49 to 0.11 (4.3× lower at 50 trajectories) and kept a 1.75× edge past 200 episodes.
- **Kill-Criteria Check:** Pass: 4.3× low-data edge and sustained 1.75× advantage past 200 episodes.
