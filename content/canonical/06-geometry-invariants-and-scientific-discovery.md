---
code: WP-06
pillar_slug: geometry-invariants-and-scientific-discovery
fundamental_limit: sample_support
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Why Baking Physical Laws Into Models Beats Blindly Scraping More Data

> Models trained only on public wins fail in real labs; building rotation and conservation laws directly into the model and logging failed experiments cuts wasted bench runs.

## Baking Physical Laws Into Models Beats Blindly Scraping More Lab Data
<!-- section:core -->
*Standard networks waste scarce data re-learning rotations and energy balance from scratch and break outside past samples.*

**The Question:** Why do standard AI models that work well on internet text still propose impossible molecules, unstable materials, or broken weather forecasts when labs try to build them?

A molecule has the exact same energy whether you rotate it left or right, and energy cannot appear out of thin air. A standard neural network does not know these basic rules unless you build them directly into its structure; instead, it wastes scarce lab data re-learning every angle as if it were a brand-new object. Worse, published papers mostly report successes and hide failed experiments, leaving models blind to where reactions actually fail. Building physical laws into the model and logging every failed lab test multiplies what small datasets can discover.

## Unconstrained Predictors Break Conservation Laws on Novel Molecules and Materials
<!-- section:diagnosis -->
*Why scraping more published successes still leaves models blind to negative experimental boundaries.*

- **Why It Is a Problem:** Drug and materials teams run expensive furnace, synthesis, or wet-lab trials on AI-proposed candidates only to find that most cannot be synthesized or fall apart under real heat and pressure.
- **Why It Is Hard:** Unlike internet text, real physical experiments cost thousands of dollars and weeks of bench time. Models trained without physical constraints wander into impossible regions the moment they step outside past measurements.
- **What Works Today:** Build rotation, shift, and energy-conservation rules directly into the model's structure so impossible answers cannot even be represented, and record every failed lab trial alongside successes so the next search round avoids dead ends.

## Five Whys: From Data-Hungry Science Models Down to Sample-Support Limits
<!-- section:whys -->
*Tracing why built-in physical laws and failed-experiment logs speed up real discovery.*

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

## Where Built-In Symmetry Constrains Too Much — and How to Test It Directly
<!-- section:boundary -->
*The exact wet-lab comparison that would disprove symmetry-guided discovery.*

- **What Changed:** Scientific AI teams now build known geometric symmetries and conservation laws directly into model layers and feed every failed lab measurement straight back into training.
- **Direct Cause:** Hard symmetry eliminates millions of redundant rotated or shifted guesses, while negative experimental records carve out real synthesis boundaries.
- **Why That Matters:** It stretches scarce, expensive physical experiments orders of magnitude further than unconstrained data scraping.
- **Physical Reality:** Rotating a crystal lattice in three-dimensional space does not change its binding energy; enforcing that rule inside the network guarantees the prediction stays unchanged at every angle without extra lab runs.
- **Where This Rule Stops:** If a system's true symmetry is broken by an outside field, surface defect, or unknown physical effect, forcing the wrong symmetry can hide the real phenomenon.
- **What Would Prove This Wrong:** If an unconstrained model trained only on published positive results beat a symmetry-guided, failure-logged model on unseen wet-lab synthesis yield at equal lab budget, this rule would be wrong.

## 2026–2031: Closed-Loop Wet Labs Pair Physical Predictors With Automated Verification
<!-- section:outlook -->
*Every failed bench test automatically tightens the physical model before the next synthesis batch runs.*

- **What Changes First (2027–2028):** Pharmaceutical, battery, and catalyst teams stop discarding failed assay data and feed structured failure logs directly into symmetry-aware predictors.
- **Next Bottleneck (2028–2030):** Robotic lab throughput, clean assay standardization, and documenting human inventive steps for strong patents become harder than running the predictor software.
- **What Stays Hard Through 2031:** Predicting rare biological side effects and complex multi-step chemical synthesis routes in living organisms still requires slow real-world trials.
- **Everyday 2031 Picture:** Discovery labs run tight weekly loops where physics-guided models propose small candidate batches, automated benches test them, and every failure sharpens the next week's design.

## Who Pays: Pharma, Materials, and Energy Labs Cutting Cost Per Validated Candidate
<!-- section:commercial -->
*R&D budgets pay for fewer dead-end lab runs and documented human-guided patentability.*

- **Who Buys:** Pharmaceutical discovery groups, battery and semiconductor material makers, specialty chemical companies, and industrial weather-forecasting teams.
- **Winning Product Categories:** Physics-constrained candidate rankers, structured failed-experiment data vaults, and closed-loop lab planning software.
- **Lasting Advantage vs. Commodity:** Public protein and crystal databases are free to everyone; private structured records of real failed lab trials tied to automated benches are almost impossible to duplicate.
- **How Buyers Measure Value:** Higher wet-lab synthesis hit rates, months shaved off candidate screening, and lower R&D dollars spent per validated compound.

*Draft under human review.*
