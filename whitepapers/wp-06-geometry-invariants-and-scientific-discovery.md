# Building Physical Laws Into Predictors Beats Scraping More Lab Data

> Programs trained only on published wins break physical laws on new molecules; building rotation and conservation rules into the math and logging failed tests cuts wasted lab runs.

## 1. Built-In Physical Rules Teach Every Angle From One Real Lab Measurement
*Standard networks waste scarce data relearning basic rotations and conservation laws from scratch and break outside past samples.*

**The Question:** Why does building physical laws and failed lab runs into a predictor beat collecting ten times more public data?

A physical law stays unchanged when you rotate a molecule or shift coordinates in three-dimensional space. Programs that ignore that rule waste huge datasets relearning the same chemistry from every angle. Combining built-in physical laws with complete logs of failed lab tests focuses scarce experiments on viable candidates.

## 2. Unconstrained Predictors Break Energy Conservation and Repeat Dead Lab Tests
*Why scraping more published successes still leaves scientific predictors blind to failed experimental boundaries.*

- **Why It Is a Problem:** Ordinary predictors treat a rotated molecule, a shifted weather grid, or a new temperature as an unfamiliar puzzle and violate physical laws outside past records. Real lab tests cost too much to measure millions of cases for every angle and temperature.
- **Why It Is Hard:** Outside the narrow set of molecules or physical states seen during training, unconstrained predictors drift into impossible outputs—creating energy from nothing or changing predictions when an object simply rotates.
- **What Works Today:** Building known physical laws—such as rotation symmetry and conservation of energy—directly into the calculation restricts outputs to physically valid states. Pairing those predictors with automated bench tests and logging every failed experiment keeps search grounded in measured reality.

## 3. Why Sparse Lab Measurements Force Science Programs to Obey Physical Laws
*Tracing why real experimental costs require built-in symmetry and negative-result logs.*

1. **Why do ordinary predictors fail when given a rotated molecule or an unseen temperature?**
   They memorize raw coordinate numbers instead of physical relationships that stay true when an object rotates or shifts. Turning the exact same molecule by 45 degrees changes every coordinate number and registers as a completely separate input.
2. **Why can research teams not simply run enough lab tests to cover every possible case?**
   Combining even 5 elements across 10 concentrations and 10 temperatures produces tens of thousands of distinct recipes. Each physical bench or furnace test requires hours of equipment time, raw materials, and skilled staff.
3. **Why do unconstrained physics predictors blow up over long step-by-step simulations?**
   Without a hard rule conserving total energy and mass, tiny per-step errors compound across hundreds of steps. A 1% energy gain per step grows across 100 steps into more than 2.7 times the starting energy.
4. **Why does building rotation symmetry into the math save huge amounts of lab data?**
   When calculations depend only on distances and angles between atoms, rotating the entire molecule leaves the predicted property identical. One real measurement automatically teaches the program every three-dimensional orientation of that structure.
5. **Why does logging failed experiments matter as much as recording rare successes?**
   Real lab measurements are scarce because physical synthesis and testing are slow and expensive. Recording every failed recipe eliminates dead regions of the candidate space so future lab budgets test only genuinely new hypotheses.

## 4. Hard Symmetry Rules Fail Only When Hidden Outside Fields Break That Symmetry
*The exact lab comparison that would disprove symmetry-constrained, failure-aware discovery.*

- **What Changed:** Scientific discovery pipelines encode rotation rules, conservation laws, and failed bench outcomes directly into model structure and candidate filters.
- **Direct Cause:** Built-in rotation rules collapse all rotated copies of a molecule into one shared family, while failed-run logs remove dead regions before expensive synthesis begins.
- **Why That Matters:** It addresses the scarce-examples limit where real physical experiments and unseen orientations cost too much to cover by brute-force sampling.
- **Physical Reality:** Because binding energy does not change when a molecule turns in space, computing from atom-to-atom distances teaches every orientation from one measured lab sample.
- **Where This Rule Stops:** Strict symmetry constraints hurt accuracy when the real lab environment includes a hidden directional force—such as gravity, magnetic fields, or uneven heating—that breaks symmetry.
- **What Would Prove This Wrong:** If unconstrained predictors trained only on published successes match symmetry-constrained, failure-aware pipelines across rotated multi-step simulations and real lab hit rates at small sample sizes, this limit does not bind.

## 5. Measured Proof: Logging Failed Trials With Symmetry Rules Doubles Discovery Yield
*Controlled candidate-ranking tests compare success-only models against invariant, failure-aware funnels.*

- **Takeaway:** Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.
- **Measured Results:** `{"pass_fail_active_hits_per_100": 33.4, "physical_hit_lift": 2.2, "stability_only_hits_per_100": 15.2}`

## 6. Where Benchmark Leaderboards Diverge From Wet-Lab Synthesis Reality
*Comparing geometric deep learning theory, bio-AI labs, and actual pharma synthesis rates.*

| Topic | Academia | Research Lab | Real-World Deployment | Open Gap |
|---|---|---|---|---|
| **Long-Context Attention & Hardware Memory-Movement Walls** | Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every word piece compare its query directly against every key in one hop, yet that… | Systems and architecture labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention chip programs, grouped-query sharing, and hybrid recurrent-attention blocks so… | Cloud inference providers deploy paged key-value caches, prefix caching, and shrunk-number context windows to serve long-document coding and agent workloads, where time-to-first-word and per-word-piece… | Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory… |
| **Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields** | Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be rotation-safe—so transforming input before a layer matches transforming output after… | Scientific AI labs debate hard-wired rotational and permutation symmetry-preserving rules against scale-heavy data augmentation and canonicalized sequence networks, finding that exact geometric priors shine… | Drug-discovery, materials-screening, and molecular-dynamics teams deploy rotation-safe graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation… | Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom rotation-safe number array operations often run slower on standard matrix-multiply hardware than plain sequence… |
| **Operator Lifting & State-Space Linearization of Nonlinear Systems** | straight-line lifted operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned… | Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators… | Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when… | The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the… |
| **Sparse Symbolic & Equation Discovery from Noisy Measurements** | Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (SINDy), control extensions (SINDYc), and weak-form integral formulations to recover compact… | Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise… | Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection… | Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that… |
| **Coordinate-Free Geometric Invariants in Physics & Scientific ML** | Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X), showing that tidal relative acceleration between neighboring free-fall paths… | Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators so models do not confuse arbitrary… | Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across… | Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with… |
| **Topological Bookkeeping & Formal Invariant Verification** | Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus)… | Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on… | Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary… | Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field… |
| **Biomolecular Structure Prediction & De Novo Protein Design** | Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and… | Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico, while open weights (Boltz-1/2) democratize academic and… | Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety—keeping physical assays and… | Predicting a static 3D crystal-like pose became cheap, yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit… |
| **Generative Materials Discovery & quantum atom simulations/Synthesizability Bottlenecks** | Materials-informatics audits emphasize that thermodynamic stability on a 0-Kelvin convex hull (quantum atom simulations) is only a necessary filter—not proof that a crystal can actually be synthesized at… | Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties. | Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates while expensive quantum atom simulations calculations, synthesis-recipe planning, and physical furnace runs… | Candidate generation scaled 10,000× faster than verification: without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the bottleneck straight into… |
| **Neural Weather, Climate & Physics physical field equation Surrogates** | Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical numerical physical field equation solvers, focusing on spectral bias, long step-by-step trial drift… | DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models. | Meteorological agencies, energy grid operators, and aerospace/CFD engineers deploy neural surrogates for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution… | Neural surrogates excel inside historical reanalysis data distributions (like ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter. |
| **Self-Driving Wet Labs & Closed-Loop Robotic Synthesis** | Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian/language program experiment planners with robotic powder-handling, furnaces… | Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses. | Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous XRD spectra, and hardware maintenance—making hardware reliability and negative-result logging the true throughput… | Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle. |

## 7. By 2031, Automated Lab Benches Feed Every Failed Run Back Into Physics-Constrained Predictors
*Every failed synthesis automatically tightens candidate filters before the next physical batch runs.*

- **What Changes First (2027–2028):** Drug, battery, and materials labs pair symmetry-preserving predictors with automated logging of failed bench and furnace runs to raise real-world hit rates sharply.
- **Next Bottleneck (2028–2030):** Physical lab throughput—synthesizing, measuring, and characterizing real compounds—replaces digital candidate generation as the slowest step in discovery.
- **What Stays Hard Through 2031:** Real chemistry and biology include hidden environmental factors—solvents, trace impurities, and heat gradients—that still require direct physical measurement to confirm.
- **Everyday 2031 Picture:** Closed-loop discovery labs pair physics-constrained predictors with automated experimental benches that treat every failed synthesis run as high-value training data.

## 8. Drug, Battery, and Materials Labs Pay to Cut Cost Per Verified Compound
*Research budgets pay for fewer dead-end furnace runs and clear records of human-guided invention.*

- **Who Buys:** Pharmaceutical research groups, specialty chemical and battery-material makers, weather and climate forecasters, and aerospace engineering teams.
- **Winning Product Categories:** Physics-constrained discovery engines, negative-result lab data systems, fast weather and fluid predictors, and closed-loop synthesis planners.
- **Lasting Advantage vs. Commodity:** Predictors trained only on public papers commoditize quickly; private archives of both successful and failed physical runs paired with symmetry-safe solvers create lasting defensible value.
- **How Buyers Measure Value:** Buyers pay to cut costly bench and furnace trial cycles in half while shortening the path from candidate design to verified material.

## Sources

| Source File | Fingerprint |
|---|---|
| `content/canonical/06-geometry-invariants-and-scientific-discovery.md` | `bed4a88656a9ea85` |
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `c2873be1d42712b4` |

*Draft under human review.*


> Draft awaiting human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).