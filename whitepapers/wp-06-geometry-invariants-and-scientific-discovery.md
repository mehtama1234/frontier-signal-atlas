# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building rotation and conservation laws directly into the model and logging failed experiments cuts wasted bench runs.

## Before You Start

- **What an AI program is:** A program storing billions of fixed numbers (weights) that multiply with your input to pick the next word, pixel, or action.
- **Why chips wait:** Pulling billions of stored numbers over wires from memory takes far longer than multiplying them.
- **Exact checks vs. loose scores:** Tasks with a strict pass-fail test (like code tests or math) can be checked directly; loose scores can be gamed.

## 1. Baking Physical Laws Into Models Beats Blindly Scraping More Lab Data
*Standard networks waste data re-learning rotations and conservation laws from scratch and fail outside past samples.*

**The Question:** Why do computer-designed drugs, battery crystals, and catalysts look so promising on a screen yet fail to form when chemists actually try to make them in a real lab?

Scientific journals almost exclusively publish experiments that worked, leaving thousands of failed mixtures, collapsed crystals, and toxic dead ends sitting unrecorded in lab notebooks. When a generic AI trains only on published winners, it has no map of the failure zones and proposes recipes that cannot be synthesized in real furnaces or glassware. At the same time, real molecules and materials obey exact 3D laws — rotating a molecule in space does not change its energy, and energy is always conserved. Building those physical rules straight into the model and recording every failed lab run alongside every success turns limited physical bench budgets into real discoveries.

## 2. Unconstrained Predictors Break Conservation Laws on Novel Molecules and Materials
*Why scraping more published successes still leaves models blind to negative experimental boundaries.*

- **Why It Is a Problem:** Teams generate millions of candidate crystals or molecules on computers, only to spend months and millions of dollars in wet labs discovering that most candidates cannot actually be made.
- **Why It Is Hard:** Physical experiments are slow and expensive, so training data in real chemistry and materials is tiny compared with internet text. Worse, public data suffers from severe survivor bias because failed recipes are almost never published.
- **What Works Today:** Building 3D rotation and shift symmetry plus energy-conservation checks directly into the model, pre-screening candidates with fast physics stability tests, and coupling models to automated labs that log every failed synthesis run back into training.

## 3. Five Whys: From Data-Hungry Science Models Down to Sample-Support Limits
*Tracing why physical invariants and failed-experiment logs unlock real discovery speed.*

1. **Why do AI-proposed molecules and crystals so often fall apart or fail to form in real labs?**
   Because the models were trained almost entirely on published successes and have never seen which chemical paths collapse, clump, or poison themselves in real lab vessels.
2. **Why does scraping more published scientific papers not fix this blind spot?**
   Published journals filter out negative results, so adding more papers only piles up more survivors while leaving the dangerous failure boundaries completely blank.
3. **Why does a generic neural network need far more lab examples than a physics-aware model?**
   A generic model treats a molecule rotated thirty degrees in space as a brand-new object and has to relearn basic 3D geometry from scratch using scarce lab data.
4. **Why do built-in 3D symmetry rules plus private failure logs lift real lab hit rates so dramatically?**
   Built-in symmetry rules eliminate impossible shapes mathematically before a single chemical is mixed, and logging failed runs maps out the exact dead ends so the lab stops repeating them.
5. **What hard limit sits at the bottom?**
   Sample support: a statistical model cannot reliably predict real-world synthesis boundaries in regions where real positive and negative physical examples were never measured.

## 4. Where Built-In Symmetry Constrains Too Much — and How to Test It Directly
*The exact wet-lab comparison that would disprove symmetry-guided discovery.*

- **What Changed:** Leading scientific discovery teams moved from open-loop generative models trained on public databases to 3D symmetry-preserving models coupled directly to closed-loop robotic labs that record both passes and failures.
- **Direct Cause:** Encoding exact 3D geometry shrinks the search space of invalid structures, while feeding failed lab runs back into the model teaches it real-world synthesis traps that public papers omit.
- **Why That Matters:** Scarce furnace, catalyst, and wet-lab budgets produce far more real, physically verified materials per hundred experiments instead of burning cash on paper illusions.
- **Physical Reality:** Atoms obey strict 3D geometry and energy balance regardless of how polished a computer guess looks, and real lab chemistry contains hidden side reactions that only real experiments reveal.
- **Where This Rule Stops:** When a discovery problem is already governed by a fast, exact, well-known equation — or when millions of cheap, unbiased positive and negative measurements already exist — standard data-driven models work without custom closed-loop failure logging.
- **What Would Prove This Wrong:** If an open-loop model trained strictly on published positive papers with no 3D symmetry rules and no failure logs consistently achieved over 80% first-attempt synthesis on novel materials, this sample-support diagnosis would be proved wrong.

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

## 7. 2026–2031: Closed-Loop Wet Labs Pair Physical Predictors With Automated Verification
*Every failed assay automatically tightens the model before the next synthesis batch runs.*

- **What Changes First (2027–2028):** Pharma, battery, and specialty-material labs standardize on physics pre-screeners and automated failure logging before committing bench time to any generated candidate.
- **Next Bottleneck (2028–2030):** As prediction models get faster and cheaper, physical lab throughput — automated synthesis, purification, and measurement — becomes the main bottleneck on discovery speed.
- **What Stays Hard Through 2031:** Complex biological interactions inside living cells and messy multi-step crystal growth will still surprise every computer simulator and require physical confirmation.
- **Everyday 2031 Picture:** Research teams run tight weekly loops where physics-checked models propose ten high-value tests, robotic benches run all ten, and every pass and failure immediately sharpens next week's batch.

## 8. Who Pays: Pharma, Materials, and Energy Labs Cutting Cost Per Validated Candidate
*R&D budgets pay for fewer dead-end lab runs and documented human-guided patentability.*

- **Who Buys:** Pharmaceutical drug-discovery teams, battery and semiconductor material makers, catalyst and climate-tech companies, and specialty chemical manufacturers.
- **Winning Product Categories:** Closed-loop self-driving synthesis labs, physics-checked screening engines, and private pass-and-fail experimental data platforms tied to real patent filings.
- **Lasting Advantage vs. Commodity:** Pure software molecule generators trained on public data quickly turn into free commodities; lasting advantage belongs to teams owning private failure records and physically verified composition patents.
- **How Buyers Measure Value:** Buyers measure real first-attempt lab synthesis rates, months saved to a verified working material, and defensible patent ownership on real physical compounds.

## Sources

| Source File | Fingerprint |
|---|---|
| `content/canonical/06-geometry-invariants-and-scientific-discovery.md` | `a2312173e082edd2` |
| `mml/geometry-invariants-and-scientific-discovery.json` | `c22b9497f22507dc` |
| `research/deep-surveys/geometry-invariants-and-scientific-discovery.md` | `c2873be1d42712b4` |

*Draft under human review.*


> Draft awaiting human review (`review_status: draft_awaiting_meaning_review` · `claims_allowed: false`).