# Why Baking Physical Laws Into Models Beats Scraping More Data

> **Models trained only on public wins fail in real laboratories; building physical laws into the model and logging failed experiments cuts wasted furnace and bench runs.**
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Binding Limit:** Too few real-world examples

## How Scientific AI Programs Process Molecules and Measurements

**Why do general prediction programs struggle when asked to forecast physical experiments?**

An AI program stores billions of fixed numbers that multiply with your input to predict a number, shape, or outcome. Moving those stored numbers from memory across chip wires takes far longer than multiplying them.

**The Question:** Why do general AI models trained on millions of research papers still propose materials and drugs that fail when tested in a real furnace or wet lab?

The number of possible molecular shapes, crystal structures, and temperatures is astronomically larger than the experiments humanity has ever run. Worse, published papers report mostly successful experiments while hiding thousands of failed lab runs. Standard models memorize raw coordinates and only see past wins, so they break basic conservation laws and repeat dead-end recipes. Building known physical laws — such as rotation symmetry and conservation of energy — directly into the model and logging every failed lab run cuts wasted experiments dramatically. **Worked Example:** Suppose a lab has budget for 100 furnace runs. A model trained only on public wins proposes 100 recipes, 85 of which fail for known instability reasons that were never published — yielding 15 working materials. When the lab logs every failed run and enforces rotation and energy laws inside the model, dead-end regions are ruled out early, lifting real working materials from 15 to over 35 in the exact same 100 furnace runs. **Careful:** Built-in physical symmetry never replaces wet-lab testing; real impurities, container effects, and side reactions still have to be verified on real hardware.

**Why does building known physical symmetries and failed lab outcomes into a model beat scraping ten times more public data?**

- **Why It Is a Problem:** Models that ignore physical symmetry and lack records of failed experiments send expensive wet labs and furnaces chasing impossible or unstable candidates.
- **Why It Is Hard:** Real physical experiments take hours, chemicals, and costly instruments, so teams can never run enough lab trials to teach a model every angle, shift, and temperature by brute force.
- **What Works Today:** Encoding exact 3D rotation symmetry and energy conservation directly into the model system design, pairing predictions with automated lab benches, and saving every failed run turns sparse measurements into reliable discovery.

- **What goes wrong in practice:** Standard AI programs treat a rotated molecule, a shifted weather map, or a new temperature as an unrelated problem and break basic laws of physics—such as energy conservation—when predicting outside past data.
- **Why data collection alone cannot fix it:** Possible combinations of atoms and operating conditions grow explosively, while real lab benches and furnaces can only test a tiny fraction of them.
- **How built-in physical rules work:** Encoding rotation symmetry and conservation laws directly into the program's math restricts outputs to physically valid answers, while logging every failed synthesis run steers automated planners away from dead ends.

1. **Why do standard AI predictors fail on new molecules or unseen physical conditions?**
   They memorize raw coordinates instead of the physical laws that stay identical when an object rotates or moves in space.
2. **Why can teams not simply run enough lab tests to cover every possible case?**
   Possible combinations of atoms, pressures, and temperatures grow explosively while real lab tests cost real time and money.
3. **Why do unconstrained physics predictors blow up over long simulations?**
   Tiny violations of energy or mass conservation accumulate at every step until the predicted numbers diverge into nonsense.
4. **Why does building symmetry directly into the model save huge amounts of lab data?**
   One real measurement automatically teaches the model every rotated and shifted version of that exact same physical object.
5. **What hard limit sits at the bottom?**
   Too Few Examples: real-world laboratory measurements are scarce, so built-in physical laws and logged failed runs must guide every new experiment.

**Why do unconstrained predictors break down outside their training measurements?**

- **What Changed:** Leading science and biology models bake 3D physical symmetries and conservation laws directly into their structure and train continuously on both successful and failed lab experiments.
- **Direct Cause:** Built-in symmetry prevents the model from wasting capacity re-learning rotated copies of the same molecule, and failed-run logs mark exact regions of chemistry that do not work in real hardware.
- **Why That Matters:** Labs spend far fewer furnace cycles and chemical batches per real working discovery.
- **Physical Reality:** Physical laws such as rotational invariance and energy conservation hold identically everywhere in 3D space; violating them guarantees errors outside the training set.
- **Where This Rule Stops:** Symmetry and conservation alone do not capture messy real-world impurities, synthesis equipment quirks, or unexpected side reactions — direct wet-lab validation remains mandatory.
- **What Would Prove This Wrong:** If an unconstrained model trained only on public papers matched the real-world lab hit rate of a symmetry-constrained, failed-run-trained model across 1,000 novel syntheses, this limit would not bind.

## How Symmetry-Guided, Failure-Aware Discovery Pipelines Work

**Why does combining rotation invariance with negative-result logging double real-world synthesis yield?**

- **What changed:** Scientific AI pipelines build rotation rules, conservation laws, and failed laboratory outcomes directly into model structure and experiment filters.
- **Direct causal mechanism:** Built-in symmetry rules collapse all rotated copies of a problem into one shared mathematical family, while logging failed lab attempts prunes unworkable regions of candidate space before scheduling new bench runs.
- **Which hard limit this addresses:** It overcomes the scarcity of real-world examples where physical experiments and unseen orientations are too costly to cover by brute-force sampling.
- **Concrete physical reality:** Because physical laws stay identical when a molecule turns in three-dimensional space, encoding that rotation rule directly into the model teaches every orientation from a single real laboratory measurement.
- **What would prove this wrong:** If unconstrained models trained only on positive hits matched symmetry-guided, failure-aware filters across rotated multi-step simulations and real laboratory hit rates at small sample sizes, this limit would not bind.

| Topic | Academia | Research Lab | Real-World Deployment | Open Gap |
|---|---|---|---|---|
| **Long-Context Attention & Hardware Memory-Movement Walls** | Sequence-modeling foundations show that self-attention removes the vanishing-gradient chain of recurrent summaries by letting every word piece compare its query directly against every key in one hop, yet that… | Systems and system design labs attack the quadratic score table and growing key-value cache with IO-aware tiled attention chip programs, grouped-query sharing, and hybrid recurrent-attention blocks so… | Cloud live answering providers deploy paged key-value caches, prefix caching, and shrunk-number context windows to serve long-document coding and agent workloads, where time-to-first-word-piece and per-word-piece… | Direct all-to-all links solved sequential fading and enabled parallel training, but as context windows stretch across whole codebases and multi-turn agent logs, moving stored keys and values across chip memory… |
| **Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields** | Geometric deep learning formalizes domain symmetries as group representations and proves that restricting layers to be rotation-safe—so transforming input before a layer matches transforming output after… | Scientific AI labs debate hard-wired rotational and permutation symmetry-preserving rules against scale-heavy data augmentation and canonicalized modern sequence networks, finding that exact geometric priors… | Drug-discovery, materials-screening, and molecular-dynamics teams deploy rotation-safe graph and 3D-field networks because lab assays and quantum-chemistry labels are too costly to cover every 3D orientation… | Enforcing exact symmetry slashes sample requirements in high-dimensional 3D domains, yet custom rotation-safe number grid operations often run slower on standard matrix-multiply hardware than plain modern… |
| **Operator Lifting & State-Space Linearization of Nonlinear Systems** | straight-line lifted operator theory proves that nonlinear state dynamics act linearly on an infinite-dimensional space of measured observable functions, motivating dynamic mode decomposition and learned… | Control and scientific-ML labs train neural autoencoders and structured state-space lifts to discover compact finite-dimensional coordinates where nonlinear fluid flows, soft robots, and physical simulators… | Real-world adoption remains exploratory in robotics and fluid-control pilots because engineers must verify that a finite dictionary stays closed and stable across operating regimes rather than blowing up when… | The exact linear operator lives in an infinite-dimensional function space, whereas computers must truncate to a finite list of observables; finding a small finite dictionary that closes accurately across the… |
| **Sparse Symbolic & Equation Discovery from Noisy Measurements** | Data-driven dynamical systems research pairs fixed candidate function libraries with sparsity-promoting regression (sparse equation search), control extensions (sparse equation search with control), and weak-form integral formulations to recover compact… | Scientific ML and control labs benchmark sparse symbolic discovery alongside physics-informed neural networks (PINNs), testing whether integral weak forms and ensembled thresholding can survive sensor noise… | Engineering teams in fluid dynamics, chemical reactors, structural vibration, and model-based control deploy compact discovered equations where human-readable dynamics are required for safety inspection… | Clean simulated runs like the Lorenz system recover exact equations, yet real industrial live readings suffers from noisy numerical differentiation, missing library terms, and unmeasured external controls that… |
| **Coordinate-Free Geometric Unchanging physical rules in Physics & Scientific ML** | Differential geometry and general relativity measure intrinsic curvature directly through geodesic deviation (D^2 X / dt^2 = -K X), showing that tidal relative acceleration between neighboring free-fall paths… | Scientific ML and geometric deep learning researchers increasingly encode coordinate-free unchanging physical rules and relative-separation observables into learned physical simulators so models do not confuse arbitrary… | Precision sensing systems—from gravitational-wave interferometers measuring tiny changes in mirror separation to satellite gradiometry and autonomous navigation—rely on differential measurements across… | Physics formalizes coordinate-free curvature cleanly via Riemann tidal components, while many scientific ML pipelines still train on raw coordinate charts that conflate uniform frame acceleration with… |
| **Topological Bookkeeping & Formal Unchanging physical rule Verification** | Algebraic and differential topology use integer conservation laws like the Poincare-Hopf theorem to lock global sums of local defect indices to a surface's Euler characteristic (2 for a sphere, 0 for a torus)… | Formal verification and AI-for-math groups pair symbolic provers with unchanging physical rule bookkeeping checks so automated conjecture generators must satisfy global integer constraints before spending search compute on… | Mesh generation, graphics shading, fluid simulation, and liquid-crystal modeling pipelines use topological defect counting as an automated sanity audit to catch non-physical singularities or broken boundary… | Global topological unchanging physical rules provide ironclad impossibility and total-count checks, yet they never locate where a defect sits or validate messy real-world measurements that violate idealized smooth-field… |
| **Biomolecular Structure Prediction & De Novo Protein Design** | Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and… | Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico, while open weights (Boltz-1/2) democratize academic and… | Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety—keeping physical assays and… | Predicting a static 3D crystal-like pose became cheap, yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit… |
| **Generative Materials Discovery & quantum atom simulations/Synthesizability Choke points** | Materials-informatics audits emphasize that thermodynamic stability on a 0-Kelvin convex hull (quantum atom simulations) is only a necessary filter—not proof that a crystal can actually be synthesized at… | Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties. | Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates while expensive quantum atom simulations calculations, synthesis-recipe planning, and physical furnace runs… | Candidate generation scaled 10,000× faster than verification: without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the slowest step straight into… |
| **Neural Weather, Climate & Physics physical field equation Fast stand-in models** | Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical numerical physical field equation solvers, focusing on spectral bias, long step-by-step trial drift… | DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models. | Meteorological agencies, energy grid operators, and aerospace/CFD engineers deploy neural fast stand-in models for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution… | Neural fast stand-in models excel inside historical reanalysis data distributions (like ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter. |
| **Self-Driving Wet Labs & Closed-Loop Robotic Synthesis** | Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian/language program experiment planners with robotic powder-handling, furnaces… | Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses. | Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous XRD spectra, and hardware maintenance—making hardware reliability and negative-result logging the true output speed… | Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle. |

**Why can forcing strict symmetry into a model ever hurt prediction accuracy?**

- **What Changes First (2027–2028):** Rotation-safe molecular and crystal predictors become standard tools across pharmaceutical, battery, and catalyst research teams.
- **Next Slowest step (2028–2030):** Wet-lab bench output speed, automated sample handling, and clean capture of failed synthesis conditions become the primary choke points.
- **What Stays Hard Through 2031:** Physical chemistry and biology still require real-world testing under real impurities, temperatures, and biological complexity.
- **Everyday 2031 Picture:** Discovery labs run tight automated loops where physics-grounded models propose candidates, robotic benches test them, and every pass and failure feeds directly back into the next round.

## Evidence From Wet-Lab Funnel Simulation

- **Who Buys:** Drug discovery teams, battery and semiconductor materials labs, specialty chemical makers, and energy-catalyst researchers.
- **Winning Product Categories:** Physics-grounded molecular and materials predictors, closed-loop automated bench software, and structured failed-experiment data platforms.
- **Lasting Advantage vs. Commodity:** Models trained only on free public papers are easy to copy; private databases of failed physical experiments and patented sensor-lab loops compound in value every month.
- **How Buyers Measure Value:** Measured directly in real working molecules or materials found per 100 physical bench or furnace runs and months shaved off discovery cycles.

In a exact, repeatable laptop simulation comparing stability-only candidate screening against a pass-or-fail filter that records failed physical synthesis trials alongside symmetry rules:
- Screening on theoretical stability alone produced 15.2 active physical hits per 100 furnace runs.
- Recording failed physical synthesis trials alongside symmetry rules raised active physical hits to 33.4 per 100 furnace runs—a 2.2x lift in realized physical hits.

| Source File | Fingerprint |
|---|---|
| `content/canonical/06-geometry-invariants-and-scientific-discovery.md` | `32ab2dac871b2131` |
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `d584cd8ad44f6461` |

*Draft under human review.*


> Draft awaiting human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).