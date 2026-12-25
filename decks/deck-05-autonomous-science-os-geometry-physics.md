# DECK-05: Autonomous Science OS: Physical Laws Built In, and Direct Lab Tests

> **Getting more from small lab datasets with rotation rules, energy conservation and logs of failed runs.**
>
> This talk explains why AI programs for science break physical laws when lab data is scarce. It is for science, biology, materials and physics teams, with or without a machine-learning background. You will learn how built-in physical rules and records of failed experiments help, where they stop helping, and which test would prove the idea wrong.
>
> **For:** Science, Bio, Materials & Physics Teams · **Length:** about 25 minutes, 11 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: Autonomous Science OS: Physical Laws Built In
*Track talk · DECK-05 · about 2.0 minutes*

**Rotation rules, energy conservation and failed-run logs get more from small lab datasets.**

- Fundamental limit: too few examples. Real lab measurements are few and costly.
- This talk covers 3 topics (Measured) and 10 trends with pinned evidence (Measured).
- A laptop lab, `lab06_equivariant_wetlab_funnel`, tests the main idea. The talk also draws on 2 pinned papers (Measured).
- Every claim here is still a draft awaiting human review: `draft_awaiting_meaning_review`, `claims_allowed = false`.

> **Speaker Notes:** Introduce Autonomous Science OS to science, biology, materials and physics teams. Autonomous Science OS is this project's platform plan for choosing and checking lab experiments. Start with the plain question: how do you learn physics from a small number of real measurements? Pinned evidence means each claim names its source file and a fingerprint code that shows the file has not changed.

---
## Slide 2: Lab Data Is Too Scarce
*The problem · about 2.5 minutes*

**Why can building known physical symmetries and lab failures into a model beat collecting ten times more data?**

- Problem: real lab experiments cost too much to measure millions of cases for every angle and temperature.
- Why it is hard: outside the small set of molecules or states seen in training, unconstrained programs drift into impossible predictions.
- Everyday words in the record: shape, turn, law, failed, furnace.

> **Speaker Notes:** Standard AI programs treat a rotated molecule, a shifted weather map or a new temperature as a brand-new puzzle. They can break basic physical laws when they predict beyond past data. For example, they may create energy from nothing. They may also change their answer when an object only turns. A symmetry is a change, such as turning an object, that leaves the physics the same.

---
## Slide 3: Five Whys: Why Unconstrained Models Fail on New Molecules
*Root cause, step by step · about 3.0 minutes*

**Five cause-and-effect steps, each one leading to the next.**

- First cause: such programs memorize raw positions. They miss the physical rules that stay true when an object turns or shifts.
- Second cause: possible combinations of atoms and conditions grow explosively. Real lab tests take time and money.
- Third cause: tiny breaks of energy or mass conservation add up each step until the numbers blow up.
- Fourth cause: a built-in symmetry rule lets one real measurement teach every turned or shifted copy of the same object.

> **Speaker Notes:** The fifth why names the limit at the bottom: too few examples. Real lab measurements are sparse. So built-in physical rules and direct lab tests must guide the search. Conservation means a quantity, such as energy or mass, cannot appear or vanish.

---
## Slide 4: Physical Laws Cut Data Needs
*How the fix works · about 3.0 minutes*

**Building known physical rules into the program's structure limits its answers to physically valid ones.**

- What changed: science AI pipelines now build rotation rules, shape-conservation rules and failed lab outcomes into the model and into experiment filters.
- Direct cause: symmetry rules group all turned copies of a problem into one family. Logging failed lab attempts removes dead regions from the list of candidates.
- Underlying rule: physical laws stay the same when a molecule turns. So a rotation rule built into the program teaches every angle from one real measurement.

> **Speaker Notes:** Walk across the diagram from left to right. First, build known rules, such as rotation symmetry and energy conservation, into the program's structure. Rotation symmetry means the prediction turns exactly when the molecule turns. Energy conservation means energy cannot appear or vanish. Second, pair predictions with automated lab checks. Third, log every failed experiment along with the successes. This keeps the search tied to what real experiments show.

---
## Slide 5: Science: Theory vs. Live Use
*Three views: universities, research labs, companies · about 3.0 minutes*

**Main gaps across the 10 pinned trends in this area (Measured).**

- Long-Context Attention & Hardware Memory-Movement Walls: models that read long inputs, and the cost of moving their saved notes. Status: in use at companies. Limit: waiting for data to move.
- Symmetry-Preserving & Geometric Priors for Molecules, Graphs & 3D Fields: building shape rules into models. Status: growing fast. Limit: too few examples.
- Operator Lifting & State-Space Linearization of Nonlinear Systems: describing tangled system behaviour with straight-line rules in a larger space. Status: early. Limit: hard boundaries.
- Sparse Symbolic & Equation Discovery from Noisy Measurements: finding short equations in noisy data. Status: in use at companies. Limit: what the data can tell.

> **Speaker Notes:** Gap for long-context attention (`sha256:715a9984`). Direct links between all parts of the input stopped early words from fading and allowed parallel training. Inputs now grow to whole codebases and long agent logs. Moving the model's saved notes between memory levels then becomes the main wait. Gap for symmetry priors (`sha256:805b4054`). Exact symmetry cuts the data needed in 3D problems. But custom symmetry math often runs slower on standard chips than plain transformers, the common AI model design. So teams trade scarce data against chip speed.

---
## Slide 6: Failed-Run Logs Double Hit Rate
*Lab results (Simulated) · about 2.5 minutes*

**Logging failed lab trials together with symmetry rules more than doubled hits per 100 furnace runs (Simulated).**

- Hits per 100 furnace runs, filter trained only on successes: 15.2 (Simulated).
- Hits per 100 furnace runs, filter trained on successes and failures: 33.4 (Simulated).
- Gain in hits: 2.2x (Simulated).

> **Speaker Notes:** Every number on this slide comes from a small laptop simulation. No real furnace was run. A furnace run is one attempt to make a new material by heating it. A hit is a run that gives the wanted material. The filter picks which candidates go to the furnace. Rerun it with `python3 labs/run_all_labs.py`; it gives the same numbers each time.

---
## Slide 7: Autonomous Science OS: Discovery Guided by Symmetry
*Platform plan · about 2.5 minutes*

**The plan builds rotation rules, shape invariants and failed lab results into how it picks experiments. The target is more than 2x the hits from scarce furnace and assay runs (Planning estimate).**

- Live workspaces: `/labs`, `/evidence`.
- Failure it avoids: training discovery models only on published successes and throwing away failed bench and furnace results.
- Next 2-week target (Planning estimate): measure the hit gain from using failure labels to pick experiments. Also test SINDy equation recovery with symmetry filters at 12% noise (Planning estimate).

> **Speaker Notes:** Autonomous Science OS is this project's platform plan for lab discovery. An assay is a lab test that measures one property of a sample. A shape invariant is a property that stays the same when an object is stretched without tearing. SINDy is a method that finds short equations in measured data. A failure label marks a candidate that a real experiment rejected.

---
## Slide 8: Where This Rule Holds, and Where It Stops
*Exact boundary · about 2.0 minutes*

**The direct cause and its limits, with no shortcuts.**

- Where the rule stops: hard symmetry rules hurt when the real setting has hidden fields that break the symmetry. The model was not allowed to represent those fields.
- Limit behind this boundary: too few examples.
- Linked stress tests: 4 benchmarks recorded in this repo (Measured).

> **Speaker Notes:** A built-in symmetry rule forbids the model from seeing anything that breaks the symmetry. If a hidden field in the real setting does break it, the model cannot learn that. Its predictions then go wrong in a fixed direction.

---
## Slide 9: What Would Prove This Wrong?
*Disproof test and stop rules · about 2.5 minutes*

**Test unconstrained models trained only on successes against symmetry-guided filters that also use failures. If they match on turned multi-step simulations and on real lab hit rates with small samples, this limit does not bind.**

- Stop rule: drop failure-label filtering if the real hit gain is below 1.5x per 100 furnace runs (Planning estimate).
- Review status: `draft_awaiting_meaning_review` (`claims_allowed = false`). No claim here is approved yet.

> **Speaker Notes:** The disproof test uses small samples on purpose, because that is where the claim says built-in rules matter. If plain models trained only on successes do as well there, the claim is wrong. An unconstrained model has no physical rules built in.

---
## Slide 10: Where Scientific AI Is Headed (2026–2031)
*Forecast, 2026–2031 · about 2.5 minutes*

**Forecast: by 2031, discovery labs may run closed loops. Predictors bound by physics would pair with automated lab benches that treat every failed run as useful training data.**

- Forecast for 2027–2028: drug, battery and materials labs may combine symmetry-preserving models with automatic logs of failed experiments. The forecast says this would double real hit rates.
- Forecast for 2028–2030, the next limit: physical lab speed may become the slowest step. That means making, measuring and describing real compounds, not generating candidates on computers.
- Likely buyers: drug research groups, specialty chemical and battery-material companies, climate and weather forecasters, and aerospace and engineering simulation teams.
- Market view: models trained only on public papers may become cheap and common.

> **Speaker Notes:** Say plainly that this slide is a forecast and a market view, not a result. Possible products are discovery engines bound by physics, platforms for negative lab results, fast stand-in models for weather and fluids, and closed-loop synthesis planners. A closed loop means the results of each experiment choose the next experiment.

---
## Slide 11: Practical Checks Before Adopting Scientific Discovery Models
*Next steps · about 2.0 minutes*

**Full whitepaper: `whitepapers/wp-06-geometry-invariants-and-scientific-discovery.md`.**

- Read WP-06: Why Baking Physical Laws Into Models Beats Blindly Scraping More Data.
- Open all 10 trend packets (Measured) and the 2 pinned papers (Measured). A trend packet is the record file for one trend.
- Run the laptop lab `lab06_equivariant_wetlab_funnel` on your own machine. It needs no graphics card.
- Before anyone publishes a claim, complete human Meaning Review in the Workbench.

> **Speaker Notes:** Close with one concrete step. First, run `python3 labs/run_all_labs.py` and check that the lab numbers from this talk come back. Then pick one trend packet and complete its Meaning Review in the Workbench. Meaning Review is a person checking what a claim means before anyone may publish it. Take questions about real lab programs where scarce data or discarded failures slowed discovery.
