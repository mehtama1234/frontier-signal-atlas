# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building physical laws into the model and logging failed experiments cuts wasted furnace and bench runs.

## Before You Start

- **What an AI program is:** A program storing billions of fixed numbers (weights) that multiply with your input to pick the next word, pixel, or action.
- **Why chips wait:** Pulling billions of stored numbers over wires from memory takes far longer than multiplying them.
- **Exact checks vs. loose scores:** Tasks with a strict pass-fail test (like code tests or math) can be checked directly; loose scores can be gamed.

## 1. Plain-Language Executive Brief (Everyday Words First)

**The Question:** Why does building known physical symmetries and lab failures into a model beat scraping ten times more data?

A physical law does not change just because you turn a camera sideways or relabel coordinates. Models that ignore that shape must waste huge amounts of data relearning the same rule from every angle. Recording failed lab runs alongside symmetries focuses sparse experiments on real physical hits.

## 2. Unconstrained Predictors Break Conservation Laws on Novel Molecules and Materials
*Why scraping more published successes still leaves models blind to negative experimental boundaries.*

- **Why It Is a Problem:** Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as a brand-new puzzle and break basic laws of physics when predicting outside past data. Real lab experiments cost too much to measure millions of cases for every angle and temperature.
- **Why It Is Hard:** Outside the small set of molecules or physical states seen during training, unconstrained programs drift into impossible predictions—creating energy from nothing or changing answers when an object simply rotates.
- **What Works Today:** Building known physical rules—such as rotation symmetry and conservation of energy—directly into the program's structure restricts answers to physically valid ones. Pairing predictions with automated lab checks and logging every failed experiment keeps discovery grounded in reality.

## 3. Five Whys: From Data-Hungry Science Models Down to Sample-Support Limits
*Tracing why physical invariants and failed-experiment logs unlock real discovery speed.*

1. **Why 1: Why do standard predictors fail on new molecules or unseen physical conditions?**
   They memorize raw coordinates instead of the physical rules that stay true when an object rotates or shifts.
2. **Why 2: Why can teams not simply run enough lab tests to cover every possible case?**
   Possible combinations of atoms and conditions grow explosively while real lab tests take time and money.
3. **Why 3: Why do unconstrained physics predictors blow up over long simulations?**
   Tiny violations of energy or mass conservation add up every step until the numbers explode.
4. **Why 4: Why does building symmetry directly into the program save huge amounts of lab data?**
   One real measurement automatically teaches the program every rotated or shifted version of the same object.
5. **Why 5: What hard limit sits at the bottom?**
   Too Few Examples: real-world lab measurements are sparse, so built-in physical rules and direct lab tests must guide the search.

## 4. Where Built-In Symmetry Constrains Too Much — and How to Test It Directly
*The exact wet-lab comparison that would disprove symmetry-guided discovery.*

- **What Changed:** Scientific AI pipelines build rotation rules, shape-conservation rules, and failed lab outcomes directly into model structure and experiment filters.
- **Direct Cause:** Built-in symmetry rules collapse all rotated copies of a problem into one shared family, and logging failed lab attempts prunes dead regions of candidate space.
- **Why That Matters:** It overcomes the sample_support limit where real physical experiments and rare unseen angles are too costly to cover by brute-force sampling.
- **Physical Reality:** Because physical laws stay the same when a molecule rotates, building that rotation rule directly into the program teaches every angle from a single real lab measurement.
- **Where This Rule Stops:** Hard symmetry constraints hurt performance if the real environment contains hidden symmetry-breaking fields that the model was forbidden to represent.
- **What Would Prove This Wrong:** If unconstrained models trained only on positive hits match symmetry-guided, failure-aware filters across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind.

## 5. Measured Proof: Logging Failed Trials With Symmetry Rules Doubles Discovery Yield
*Controlled candidate-ranking tests compare success-only models against invariant, failure-aware funnels.*

- **Takeaway:** Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.
- **Measured Results:** `{"pass_fail_active_hits_per_100": 33.4, "physical_hit_lift": 2.2, "stability_only_hits_per_100": 15.2}`

## 6. Where Benchmark Leaderboards Diverge From Wet-Lab Synthesis Reality
*Comparing geometric deep learning theory, bio-AI labs, and actual pharma synthesis rates.*

| Trend | Limit | Maturity | Academia | Industrial Lab | Industry Reality | Gap Diagnosis |
|---|---|---|---|---|---|---|
| **Long-Context Attention & Hardware Memory-Movement Walls** | `waiting_or_movement` | `deploying` | Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every token compare its query directly against every key in one hop, yet that… | Systems and architecture labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention kernels, grouped-query sharing, and hybrid recurrent-attention blocks so accelerators… | Cloud inference providers deploy paged key-value caches, prefix caching, and quantized context windows to serve long-document coding and agent workloads, where time-to-first-token and per-token decode latency… | Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory… |
| **Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields** | `sample_support` | `inflecting` | Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be equivariant—so transforming input before a layer matches transforming output after… | Scientific AI labs debate hard-wired rotational and permutation symmetry-preserving rules against scale-heavy data augmentation and canonicalized transformers, finding that exact geometric priors shine when… | Drug-discovery, materials-screening, and molecular-dynamics teams deploy equivariant graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation by… | Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom equivariant tensor operations often run slower on standard matrix-multiply hardware than plain transformers… |
| **Operator Lifting & State-Space Linearization of Nonlinear Systems** | `boundary_constraint` | `emerging` | Koopman operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned lifting… | Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators… | Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when… | The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the… |
| **Sparse Symbolic & Equation Discovery from Noisy Measurements** | `information` | `deploying` | Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (SINDy), control extensions (SINDYc), and weak-form integral formulations to recover compact… | Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise… | Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection… | Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that… |
| **Coordinate-Free Geometric Invariants in Physics & Scientific ML** | `information` | `emerging` | Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X), showing that tidal relative acceleration between neighboring free-fall paths… | Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators so models do not confuse arbitrary… | Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across… | Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with… |
| **Topological Bookkeeping & Formal Invariant Verification** | `boundary_constraint` | `inflecting` | Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus)… | Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on… | Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary… | Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field… |
| **Biomolecular Structure Prediction & De Novo Protein Design** | `sample_support` | `inflecting` | Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and… | Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico, while open weights (Boltz-1/2) democratize academic and… | Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety—keeping physical assays and… | Predicting a static 3D crystal-like pose became cheap, yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit… |
| **Generative Materials Discovery & atomic-scale physics solver/Synthesizability Bottlenecks** | `feedback_or_delay` | `bottlenecked` | Materials-informatics audits emphasize that thermodynamic stability on a 0-Kelvin convex hull (atomic-scale physics solver) is only a necessary filter—not proof that a crystal can actually be synthesized at… | Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties. | Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates while expensive atomic-scale physics solver calculations, synthesis-recipe planning, and physical furnace runs… | Candidate generation scaled 10,000× faster than verification: without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the bottleneck straight into… |
| **Neural Weather, Climate & Physics physical-flow equation Surrogates** | `boundary_constraint` | `deploying` | Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical numerical physical-flow equation solvers, focusing on spectral bias, long step-by-step trial drift… | DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models. | Meteorological agencies, energy grid operators, and aerospace/CFD engineers deploy neural surrogates for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution… | Neural surrogates excel inside historical reanalysis data distributions (like ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter. |
| **Self-Driving Wet Labs & Closed-Loop Robotic Synthesis** | `feedback_or_delay` | `emerging` | Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian/large language model experiment planners with robotic powder-handling… | Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses. | Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous XRD spectra, and hardware maintenance—making hardware reliability and negative-result logging the true throughput… | Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle. |

## 7. 2026–2031: Closed-Loop Wet Labs Pair Physical Predictors With Automated Verification
*Every failed assay automatically tightens the model before the next synthesis batch runs.*

- **What Changes First (2027–2028):** Drug, battery, and materials labs combine symmetry-preserving models with automated logging of failed bench and furnace experiments to double real-world hit rates.
- **Next Bottleneck (2028–2030):** Physical lab throughput—synthesizing, measuring, and characterizing real compounds—replaces digital candidate generation as the slowest step in discovery.
- **What Stays Hard Through 2031:** Real chemistry and biology contain hidden environmental effects (solvents, impurities, heat gradients) that still require direct physical testing to confirm.
- **Everyday 2031 Picture:** Closed-loop discovery labs pair physics-constrained predictors with automated experimental benches that treat every failed synthesis run as high-value training data.

## 8. Who Pays: Pharma, Materials, and Energy Labs Cutting Cost Per Validated Candidate
*R&D budgets pay for fewer dead-end lab runs and documented human-guided patentability.*

- **Who Buys:** Pharmaceutical R&D groups, specialty chemicals and battery-materials companies, climate and weather forecasters, and aerospace/engineering simulation teams.
- **Winning Product Categories:** Physics-constrained discovery engines, negative-result lab data platforms, fast weather and fluid surrogates, and closed-loop synthesis planners.
- **Durable Moat vs. Commodity:** Models trained only on public papers make cheap to copy; proprietary archives of both successful and failed physical experiments paired with symmetry-safe solvers form a lasting lasting barrier.
- **How Buyers Measure Value:** Buyers pay to cut expensive wet-lab and furnace trial cycles by 2x or more while shrinking time from candidate idea to verified material.

## Sources

| Pinned Source | SHA-256 (prefix) | Inspection Scope |
|---|---|---|
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` | `complete_source_read` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `be81e7f2f121bb76` | `complete_source_read` |
