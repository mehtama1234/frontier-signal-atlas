# Autonomous Science OS: Physical Laws Built In, and Direct Lab Tests

> Built-in rotation rules, energy conservation, and failed-run logs extract far more discovery from small lab datasets.
>
> This talk explains why standard AI programs break basic laws of physics when real lab measurements are scarce. It is for science, biology, materials, and physics teams, with or without a machine-learning background. You will learn why built-in symmetry rules and failed-experiment logs help, where they stop helping, and which test would prove the idea wrong.
>
> **Review Gate:** `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## 1. Unconstrained Models Break Physics Whenever Lab Data Is Scarce
*Overview · Science, Bio & Materials*

**Rotation rules, energy conservation, and failed-run logs keep discovery grounded in physical reality.**

- Fundamental limit: too few real examples. Lab and furnace measurements cost too much to cover every angle and temperature.
- This talk covers core science domains (Measured) and 10 evidence-pinned trends (Measured).
- A laptop simulation tests failed-run filtering alongside 2 pinned research papers (Measured).
- All claims here remain draft analyses awaiting human review before external citation.

> **Speaker Notes:** Introduce Autonomous Science OS to science, biology, materials, and physics teams. Start with the plain question: how can a model learn valid physics from a tiny number of expensive lab runs? Every claim in this talk is pinned to a verified local file and stays in draft status until human review.

---
## 2. Why Does Turning a Molecule Fool a Standard Model Trained on Raw Coordinates?
*The Core Problem*

**Unconstrained models treat a rotated molecule or a new temperature as a brand-new puzzle.**

- Why it fails: memorizing raw coordinates causes predictions to change when an object simply rotates or shifts in space.
- Why it is hard: possible combinations of atoms and lab conditions grow explosively, while real lab tests take time and money.
- Everyday words for this talk: shape, turn, law, failed, furnace.

> **Speaker Notes:** Standard AI models see a rotated molecule as an unfamiliar set of numbers unless they were shown every angle in training. Outside the small region of measured lab data, they drift into impossible predictions—creating energy from nothing or breaking mass balance. A symmetry is a change, such as turning an object, that leaves the underlying physical law unchanged.

---
## 3. Why Ignoring Energy Conservation and Failed Runs Wastes Real Furnace Budgets
*Deep Root-Cause Chain*

**Five direct cause-and-effect steps trace scientific drift to sparse lab examples.**

- Why 1: Why do standard predictors fail on new molecules? Because they memorize raw positions instead of rules that stay true under rotation.
- Why 2: Why can teams not just run more lab tests? Because atomic combinations grow explosively while each real test costs time and money.
- Why 3: Why do unconstrained simulations blow up over long runs? Because tiny errors in energy or mass add up every step until numbers explode.
- Why 4: Why does building symmetry in save huge lab budgets? Because one real measurement teaches every rotated or shifted copy at once.
- Why 5: Lab measurements are sparse, so built-in physical laws and direct pass-fail bench tests must guide every search.

> **Speaker Notes:** Walk through all five Whys. Notice how each step connects back to the scarcity of real measurements. Conservation means a quantity like total energy or total mass cannot appear out of nowhere or vanish during a simulated step.

---
## 4. Built-In Symmetry and Failed-Run Logs Restrict Search to Valid Candidates
*Direct Mechanism*

**Building physical laws into the model's structure blocks impossible answers before a lab test runs.**

- What changed: science pipelines now encode rotation rules, shape-preserving unchanging physical rules, and failed lab outcomes directly into models and filters.
- Direct cause: symmetry rules group all rotated copies of a molecule into one family, multiplying the reach of each real measurement.
- Logging failed furnace and bench runs removes dead regions from the candidate list instead of repeating the same failure.
- Underlying rule: physical laws do not depend on which way a lab bench faces, so models should not waste data relearning rotations.

> **Speaker Notes:** Walk through the mechanism step by step. First, encode rotation symmetry and energy conservation directly into the model structure. Second, pair predictions with automated lab checks. Third, record every failed experiment alongside every success so the filter learns which regions fail in the real furnace.

---
## 5. Universities, Research Labs, and Companies Trade Scarce Data Against Chip Speed
*Three-Angle Field Reality*

**Across field findings (Measured), custom symmetry math saves lab data but runs slower on standard chips.**

- Long-Context Attention and Memory-Movement Walls: models reading long sequences hit memory-wire waits. Status: in use at companies. Limit: waiting on data movement.
- Symmetry-Preserving and Geometric Priors: building 3D shape rules into models. Status: growing fast. Limit: too few examples.
- Operator Lifting and State-Space Linearization: expressing nonlinear dynamics in a larger linear space. Status: early. Limit: hard boundaries.
- Sparse Equation Discovery from Noisy Measurements: finding short equations in noisy lab data. Status: in use at companies. Limit: missing information.

> **Speaker Notes:** Universities prove that exact 3D symmetry cuts the number of training molecules needed. However, custom symmetry operations run slower on standard graphics chips than plain sequence models. Companies and research labs therefore trade scarce lab data against hardware speed depending on how costly each real experiment is.

---
## 6. Laptop Simulation: Logging Failed Runs More Than Doubles Furnace Hit Rates
*Measured Simulation Check*

**In our repeatable laptop simulation, training candidate filters on both passes and failures raised hits 2.2x (Simulated).**

- Hits per 100 furnace runs, filter trained only on successes: 15.2 hits (Simulated).
- Hits per 100 furnace runs, filter trained on both successes and failures: 33.4 hits (Simulated).
- Physical hit-rate gain from logging failed runs: 2.2x per 100 furnace runs (Simulated).

> **Speaker Notes:** Every number on this slide comes from a exact, repeatable Python simulation on a standard laptop, not a physical furnace. Anyone can rerun it with `python3 labs/run_all_labs.py` and get the exact same numbers. A furnace run is one simulated synthesis attempt; a hit is an attempt that yields the target material.

---
## 7. Autonomous Science OS Unifies Symmetry Filters With Failed-Run Memory
*Platform System design Plan*

**Autonomous Science OS builds rotation rules, shape unchanging physical rules, and failure labels into experiment selection (Planning estimate).**

- Live studio workspaces: `/labs` and `/evidence`.
- Failure avoided: training discovery models only on published successes while discarding failed bench and furnace results.
- Near-term check (Planning estimate): measure hit-rate lift from failure labels and test sparse equation recovery at 12% measurement noise.

> **Speaker Notes:** Autonomous Science OS is this project's plan for closed-loop scientific discovery. An assay is a lab test measuring one property of a sample; a shape unchanging physical rule is a property that stays unchanged under smooth stretching without tearing. Keeping failed runs in the record prevents labs from repeatedly testing dead candidates.

---
## 8. Hard Symmetry Rules Fail When Hidden External Fields Break the Symmetry
*Exact Scope & Boundary*

**Built-in physical rules hurt accuracy whenever a real experiment breaks the assumed symmetry.**

- Where the rule stops: if a real sample sits in an unmodeled magnetic field or directional flow, strict rotation symmetry blocks the model from learning it.
- Binding limit behind this boundary: too few real examples to separate symmetric laws from hidden external fields.
- Linked stress tests: 4 measured benchmarks recorded in this repository (Measured).

> **Speaker Notes:** State the boundary clearly. A symmetry constraint forbids the model from representing any directional bias. When the real lab setup includes a hidden directional force or field that was omitted from the inputs, the constrained model will miss that effect in a systematic way.

---
## 9. Disproof Test: When Unconstrained Success-Only Models Would Prove This Thesis Wrong
*Disproof Test & Stop Rules*

**If unconstrained models trained only on successes match symmetry-guided failure-aware filters at small sample sizes, this limit does not bind (Planning estimate).**

- Stop rule: drop failure-label filtering if real hit gain falls below 1.5x per 100 furnace runs (Planning estimate).
- Review gate: all findings remain draft analyses awaiting human review before external citation.

> **Speaker Notes:** The disproof test intentionally uses small sample sizes, because scarce lab data is where built-in rules should matter most. If plain models trained only on published successes perform just as well on rotated multi-step simulations and real furnace hit rates, then the sample-support thesis is proved wrong.

---
## 10. By 2031, Physical Lab Output speed Outweighs Computer Candidate Speed
*Five-Year Outlook (2026–2031)*

**Once symmetry-guided filters double hit rates, making and measuring real compounds becomes the slowest step (Planning estimate).**

- 2027–2028 shift (Planning estimate): drug, battery, and materials teams pair symmetry-preserving models with automatic failed-run logs.
- 2028–2030 slowest step (Planning estimate): physical bench speed—synthesizing, heating, and characterizing real samples—limits progress more than compute.
- Likely buyers: drug discovery groups, battery and specialty chemical firms, weather forecasters, and engineering simulation teams.
- What becomes cheap: unconstrained models trained only on free public research papers.

> **Speaker Notes:** Be clear that this is a 3-to-5-year planning estimate, not a measured result. Closed-loop discovery means each physical experiment's pass or fail result directly updates which candidate runs next, making private failed-run data a durable advantage.

---
## 11. Inspect the Full Guide and Run the Lab-Funnel Simulation Locally
*Practical Next Steps*

**Verify the failure-logging mechanism on a laptop before redesigning lab pipelines.**

- Read the companion guide on why baking physical laws into models beats blindly scraping more data.
- Inspect all 10 evidence-pinned trend records and 2 pinned research papers in the repository.
- Run the lab-funnel laptop simulation locally with `python3 labs/run_all_labs.py` (no graphics card required).
- Complete human Meaning Review on any trend record before citing its claims externally.

> **Speaker Notes:** Close with concrete steps. First, run the laptop simulation locally to reproduce the 2.2x hit-rate lift. Second, inspect one trend record and complete its human Meaning Review. Open the floor for questions about lab discovery programs slowed down by scarce samples or unlogged failures.

---

*Draft under human review.*
