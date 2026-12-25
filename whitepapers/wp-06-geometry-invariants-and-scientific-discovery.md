# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building rotation and conservation laws directly into the model and logging failed experiments cuts wasted bench runs.

## Before You Start

- **What an AI program is:** A program storing billions of fixed numbers (weights) that multiply with your input to pick the next word, pixel, or action.
- **Why chips wait:** Pulling billions of stored numbers over wires from memory takes far longer than multiplying them.
- **Exact checks vs. loose scores:** Tasks with a strict pass-fail test (like code tests or math) can be checked directly; loose scores can be gamed.

## 1. Baking Physical Laws Into Models Beats Blindly Scraping More Lab Data
*Standard networks waste data re-learning rotations and conservation laws from scratch and fail outside past samples.*

**The Question:** Why do standard AI models that work well on internet text still propose impossible molecules, unstable materials, or broken weather forecasts when labs try to build them?

A molecule has the exact same energy whether you rotate it left or right, and energy cannot appear out of thin air. A standard neural network does not know these basic rules unless you build them directly into its structure; instead, it wastes scarce lab data re-learning every angle as if it were a brand-new object. Worse, published papers mostly report successes and hide failed experiments, leaving models blind to where reactions actually fail. Building physical laws into the model and logging every failed lab test multiplies what small datasets can discover.

## 2. Unconstrained Predictors Break Conservation Laws on Novel Molecules and Materials
*Why scraping more published successes still leaves models blind to negative experimental boundaries.*

- **Why It Is a Problem:** Drug and materials teams run expensive furnace, synthesis, or wet-lab trials on AI-proposed candidates only to find that most cannot be synthesized or fall apart under real heat and pressure.
- **Why It Is Hard:** Unlike internet text, real physical experiments cost thousands of dollars and weeks of bench time. Models trained without physical constraints wander into impossible regions the moment they step outside past measurements.
- **What Works Today:** Build rotation, shift, and energy-conservation rules directly into the model's structure so impossible answers cannot even be represented, and record every failed lab trial alongside successes so the next search round avoids dead ends.

## 3. Five Whys: From Data-Hungry Science Models Down to Sample-Support Limits
*Tracing why physical invariants and failed-experiment logs unlock real discovery speed.*

1. **Why do AI-designed molecules and materials often fail when scientists try to make them in a real lab?**
   Models trained on generic patterns can predict scores that look good on a computer while violating energy balance, bond stability, or real synthesis conditions.
2. **Why does simply collecting more published scientific papers not fix this?**
   Published journals strongly favor positive results, so scraped literature hides the vast map of failed mixtures, dead-end temperatures, and unstable structures.
3. **Why do standard neural networks need so many more lab examples than physics-guided models?**
   Without built-in symmetry rules, a standard network treats the exact same molecule rotated by thirty degrees as an unfamiliar input it must learn all over again.
4. **Why do built-in physical laws and logged failed runs cut wasted lab trials so sharply?**
   Built-in symmetry narrows the search to physically valid shapes automatically, and failed-run records teach the model exact boundaries not to cross again.
5. **What hard limit sits at the bottom?**
   Real physical measurements are scarce: whenever a model steps outside its observed sample support without built-in physical laws, its guesses lose touch with reality.

## 4. Where Built-In Symmetry Constrains Too Much — and How to Test It Directly
*The exact wet-lab comparison that would disprove symmetry-guided discovery.*

- **What Changed:** Scientific AI teams now build known geometric symmetries and conservation laws directly into model layers and feed every failed lab measurement straight back into training.
- **Direct Cause:** Hard symmetry eliminates millions of redundant rotated or shifted guesses, while negative experimental records carve out real synthesis boundaries.
- **Why That Matters:** It stretches scarce, expensive physical experiments orders of magnitude further than unconstrained data scraping.
- **Physical Reality:** Rotating a crystal lattice in three-dimensional space does not change its binding energy; enforcing that rule inside the network guarantees the prediction stays unchanged at every angle without extra lab runs.
- **Where This Rule Stops:** If a system's true symmetry is broken by an outside field, surface defect, or unknown physical effect, forcing the wrong symmetry can hide the real phenomenon.
- **What Would Prove This Wrong:** If an unconstrained model trained only on published positive results beat a symmetry-guided, failure-logged model on unseen wet-lab synthesis yield at equal lab budget, this rule would be wrong.

## 5. Measured Proof: Logging Failed Trials With Symmetry Rules Doubles Discovery Yield
*Controlled candidate-ranking tests compare success-only models against invariant, failure-aware funnels.*

- **Takeaway:** Logging failed physical synthesis trials alongside symmetry priors lifts realized physical hits per 100 furnace runs by >2x.
- **Measured Results:** `{"pass_fail_active_hits_per_100": 33.4, "physical_hit_lift": 2.2, "stability_only_hits_per_100": 15.2}`

## 6. Where Benchmark Leaderboards Diverge From Wet-Lab Synthesis Reality
*Comparing geometric deep learning theory, bio-AI labs, and actual pharma synthesis rates.*

| Topic | Academia | Research Lab | Real-World Deployment | Open Gap |
|---|---|---|---|---|
| **Long-Context Attention & Hardware Memory-Movement Walls** | Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every token compare its query directly against every key in one hop, yet that… | Systems and architecture labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention kernels, grouped-query sharing, and hybrid recurrent-attention blocks so accelerators… | Cloud inference providers deploy paged key-value caches, prefix caching, and shrunk-number context windows to serve long-document coding and agent workloads, where time-to-first-token and per-token… | Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory… |
| **Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields** | Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be rotation-safe—so transforming input before a layer matches transforming output after… | Scientific AI labs debate hard-wired rotational and permutation symmetry-preserving rules against scale-heavy data augmentation and canonicalized transformers, finding that exact geometric priors shine when… | Drug-discovery, materials-screening, and molecular-dynamics teams deploy rotation-safe graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation… | Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom rotation-safe tensor operations often run slower on standard matrix-multiply hardware than plain transformers… |
| **Operator Lifting & State-Space Linearization of Nonlinear Systems** | straight-line lifted operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned… | Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators… | Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when… | The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the… |
| **Sparse Symbolic & Equation Discovery from Noisy Measurements** | Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (SINDy), control extensions (SINDYc), and weak-form integral formulations to recover compact… | Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise… | Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection… | Clean simulated runs like the Lorenz system recover exact equations, yet real industrial telemetry suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that… |
| **Coordinate-Free Geometric Invariants in Physics & Scientific ML** | Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X), showing that tidal relative acceleration between neighboring free-fall paths… | Scientific ML and geometric deep learning researchers increasingly encode coordinate-free invariants and relative-separation observables into learned physical simulators so models do not confuse arbitrary… | Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across… | Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with… |
| **Topological Bookkeeping & Formal Invariant Verification** | Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus)… | Formal verification and AI-for-math groups pair symbolic provers with invariant bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on… | Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary… | Global topological invariants provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field… |
| **Biomolecular Structure Prediction & De Novo Protein Design** | Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and… | Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico, while open weights (Boltz-1/2) democratize academic and… | Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety—keeping physical assays and… | Predicting a static 3D crystal-like pose became cheap, yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit… |
| **Generative Materials Discovery & quantum atom simulations/Synthesizability Bottlenecks** | Materials-informatics audits emphasize that thermodynamic stability on a 0-Kelvin convex hull (quantum atom simulations) is only a necessary filter—not proof that a crystal can actually be synthesized at… | Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties. | Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates while expensive quantum atom simulations calculations, synthesis-recipe planning, and physical furnace runs… | Candidate generation scaled 10,000× faster than verification: without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the bottleneck straight into… |
| **Neural Weather, Climate & Physics physical field equation Surrogates** | Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical numerical physical field equation solvers, focusing on spectral bias, long step-by-step trial drift… | DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models. | Meteorological agencies, energy grid operators, and aerospace/CFD engineers deploy neural surrogates for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution… | Neural surrogates excel inside historical reanalysis data distributions (like ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter. |
| **Self-Driving Wet Labs & Closed-Loop Robotic Synthesis** | Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian/language program experiment planners with robotic powder-handling, furnaces… | Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses. | Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous XRD spectra, and hardware maintenance—making hardware reliability and negative-result logging the true throughput… | Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle. |

## 7. 2026–2031: Closed-Loop Wet Labs Pair Physical Predictors With Automated Verification
*Every failed assay automatically tightens the model before the next synthesis batch runs.*

- **What Changes First (2027–2028):** Pharmaceutical, battery, and catalyst teams stop discarding failed assay data and feed structured failure logs directly into symmetry-aware predictors.
- **Next Bottleneck (2028–2030):** Robotic lab throughput, clean assay standardization, and documenting human inventive steps for strong patents become harder than running the predictor software.
- **What Stays Hard Through 2031:** Predicting rare biological side effects and complex multi-step chemical synthesis routes in living organisms still requires slow real-world trials.
- **Everyday 2031 Picture:** Discovery labs run tight weekly loops where physics-guided models propose small candidate batches, automated benches test them, and every failure sharpens the next week's design.

## 8. Who Pays: Pharma, Materials, and Energy Labs Cutting Cost Per Validated Candidate
*R&D budgets pay for fewer dead-end lab runs and documented human-guided patentability.*

- **Who Buys:** Pharmaceutical discovery groups, battery and semiconductor material makers, specialty chemical companies, and industrial weather-forecasting teams.
- **Winning Product Categories:** Physics-constrained candidate rankers, structured failed-experiment data vaults, and closed-loop lab planning software.
- **Lasting Advantage vs. Commodity:** Public protein and crystal databases are free to everyone; private structured records of real failed lab trials tied to automated benches are almost impossible to duplicate.
- **How Buyers Measure Value:** Higher wet-lab synthesis hit rates, months shaved off candidate screening, and lower R&D dollars spent per validated compound.

## Sources

| Source File | Fingerprint |
|---|---|
| `content/canonical/06-geometry-invariants-and-scientific-discovery.md` | `b6b71252d4b5c283` |
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `e703afa2afaae010` |

*Draft under human review.*
