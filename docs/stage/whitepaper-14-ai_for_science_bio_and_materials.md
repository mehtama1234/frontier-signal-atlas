# Fast Scientific Predictions Still Wait on Physical Wet Labs, Real Furnaces, and Conservation Laws
## Virtual screening shrinks million-option lists in hours while chemistry, living cells, and physics decide outcomes

---

## 1. Filtering One Million Molecules Takes One Hour Virtually Versus Two Thousand Years by Hand

Scientists search for new medicines, battery crystals, and weather forecasts across enormous sets of options. Testing 1,000,000 candidate molecules by hand at 1 day each would take 2,740 years.

AI models now propose new proteins, rank crystal layouts, and forecast global weather in seconds on 1 chip. Yet new drugs and batteries still take years to reach patients and factories.

The limit is no longer generating ideas on a screen. Three physical realities govern scientific AI:

1. **Missing living-world data:** Training datasets mostly hold clean static lab crystals rather than messy living cells or rare extreme storms.
2. **Slow physical proof:** Generating a virtual candidate takes 1 millisecond, quantum energy checks take hours, and baking real matter in a furnace takes weeks.
3. **Strict conservation laws:** Pure statistical predictors can drift outside past records and break mass or energy conservation.

Every subtopic below connects one scientific limit to its concrete arithmetic and falsification test.

---

## 2. Four Scientific Workflows Show Where Fast Virtual Screening Ends and Physical Proof Begins

### 2.1 All-Atom Shape Models Shrink Drug Shortlists in Hours, Yet Living-Cell Tests Still Drive Timelines

**Why It Is a Problem:** Even when an AI predicts the 3D shape of a protein and drug pair in minutes, real drug discovery still takes years. Suppose an AI screens 1,000,000 compounds in 2 hours and shortlists 100 top binders. If 10 bind in a dish and 1 passes human safety trials, wet-lab and clinical work still dominate the timeline.

**What Physically Changes & Why It Works:** Biology teams moved from rigid single-protein folding to unified all-atom models (`AlphaFold 3`, `Boltz-1/2`) that predict proteins, nucleic acids. Also, drugs together. Joint all-atom modeling cuts early virtual screening from years down to hours by removing poor shapes before lab work begins. Physical wet-lab assays still verify living-cell behavior and human safety.

**Hard Limit:** Sample Support (`sample_support`). Public structural datasets over-represent crystallized static proteins and under-represent moving living biology and human toxicity.

**What Proves It Wrong:** If computer shape confidence predicted real wet-lab binding, expression, and human toxicity above 95% without physical assays, wet-lab limits would disappear.

**Pinned Source:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`, SHA-256 `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`).

### 2.2 Crystal Generators Propose Options in Milliseconds While Quantum Checks Take Hours and Furnaces Take Weeks

**Why It Is a Problem:** AI models have proposed millions of candidate battery and chip crystals, yet almost none sit inside commercial products. Suppose a generator proposes 10,000 crystals in 10 seconds (1 millisecond each). Running 4-hour quantum energy checks on all 10,000 takes 40,000 compute-hours. Baking 100 finalists in a furnace at 1 week each takes 100 furnace-weeks.

**What Physically Changes & Why It Works:** Materials teams use graph networks and crystal generators (`GNoME`, `MatterGen`) to filter huge chemical search spaces cheaply. Only top-ranked layouts advance to slow quantum energy checks and furnace-recipe prediction. Cheap pre-filtering saves expensive quantum compute and physical furnace runs for plausible crystals.

**Hard Limit:** Feedback or Delay (`feedback_or_delay`). Virtual generation takes milliseconds, quantum energy checks take hours, and physical furnace validation takes weeks.

**What Proves It Wrong:** If over 80% of AI-proposed inorganic crystals baked cleanly on the first furnace try without quantum filtering or recipe tuning, synthesis would not be the bottleneck.

**Pinned Source:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`, SHA-256 `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`).

### 2.3 Learned Weather Shortcuts Run One Thousand Times Faster Yet Need Conservation Checks on Extreme Storms

**Why It Is a Problem:** Classic weather supercomputers step through fine fluid equations slowly, limiting how many storm scenarios a center can afford. Suppose 1 physics forecast takes 1,000 seconds (16.7 minutes), so 100 scenarios take 28 hours. Purely data-driven weather models run in 1 second, yet can break mass or energy conservation during unprecedented storms.

**What Physically Changes & Why It Works:** Forecasting teams deploy learned multi-scale weather models (`GraphCast`, `GenCast`, `Aurora`) trained on decades of past weather records and physics runs. One forward pass on 1 chip runs 100 storm scenarios in 100 seconds instead of 28 hours. Teams pair fast neural screening with physics rules or exact equation solvers on extreme tail storms.

**Hard Limit:** Boundary Constraint (`boundary_constraint`). Pure statistical predictors drift when storms move outside historical weather records or violate physical conservation laws.

**What Proves It Wrong:** If purely data-driven models kept exact mass and energy balance and beat physics solvers on unprecedented storm intensities without physics rules, conservation limits would not bind them.

**Pinned Source:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`, SHA-256 `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`).

### 2.4 Closed-Loop Robotic Labs Log Failed Batches Automatically, Giving Planners Forty Times More Real Feedback

**Why It Is a Problem:** Having an AI print a list of 1,000 experiments for humans to run months later breaks the learning loop. Without prompt physical measurements, the planner keeps chasing virtual scores that disagree with real lab yields.

**What Physically Changes & Why It Works:** Self-driving labs connect AI planners directly to robotic mixers, furnaces. Also, sensors in one closed loop: propose, build, measure. Also, update. Suppose a manual bench runs 10 batches a month and logs only 2 winners. A robotic loop runs 20 batches a week and logs all 80 pass-fail yields per month. Logging every real success and failure gives the planner 40 times more real feedback, though hardware jams and noisy sensors can still mislead it.

**Hard Limit:** Feedback or Delay (`feedback_or_delay`). Without rapid real-world measurements returning to the planner, scientific models stay trapped chasing imperfect virtual scores.

**What Proves It Wrong:** If robotic lab setups spent more hours clearing jammed hardware and misreading noisy spectra than running valid assays versus human chemists, closed-loop labs would not speed discovery.

**Pinned Source:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`, SHA-256 `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`).

---

## 3. Over Three to Five Years, Two-Day Robotic Assay Cycles Replace Screen-Only Candidate Lists

Over the next 3 to 5 years, scientific AI shifts from generating millions of unverified screen candidates to closing the physical feedback loop in wet labs and weather centers.

1. **Concrete Engineering Milestones:** All-atom biomolecular models will expand from static crystal shapes into moving cell-assay records. Robotic synthesis benches will log every failed powder mix and furnace run automatically. Also, weather centers will pair fast learned forecasts with hard mass-and-energy conservation checks.
2. **Limits That Move vs. Limits That Hold:** Virtual search time shrinks to minutes. Meanwhile, physical synthesis delay (`feedback_or_delay`) and sparse human-cell data (`sample_support`) stay binding. Extreme-weather physics conservation (`boundary_constraint`) will remain a strict safety limit.
3. **Measurable Test That Settles the Debate:** Track physical first-try synthesis yield and real lab binding rates rather than virtual screen scores. Suppose a robotic bench cuts one experiment cycle from 14 days to 2 days, raising learning rounds from 3 per year to 26 per year. Progress is real only when real lab hit rates rise across those rounds.
4. **What Stalls:** Purely virtual crystal catalogs lacking physical furnace recipes, and unchecked data-only weather shortcuts that drift outside historical storm records.

---

## 4. Durable Scientific Margins Sit in Private Pass-Fail Lab Datasets and Physics-Checked Storm Feeds

1. **Who Pays:** Pharmaceutical companies, battery and chip material suppliers, electric utilities, crop firms, and property insurers pricing extreme storm risk.
2. **Unit Economics in Plain Numbers:** Suppose 1 failed late-stage drug trial costs $200,000,000. Meanwhile, an automated early cell-and-binding screen costs $2,000,000. Eliminating just 1 doomed candidate before human trials yields a 100-to-1 cost avoidance.
3. **Where Durable Value Sits (Build vs. Buy, Open vs. Proprietary):** Open protein and crystal models make virtual candidate generation widely available. Durable commercial value sits in private pass-fail wet-lab datasets, jam-resistant robotic benches. Also, physics-verified forecast engines. Most R&D groups should buy open or hosted prediction tools and invest internal budgets in clean experimental data capture.
4. **Concrete Product Wedges:**
   - **Closed-Loop Contract Wet Labs:** Pay-per-assay robotic benches that return both raw failed measurements and passing yields directly to client planners.
   - **Furnace Recipe Planners:** Software that pairs crystal stability checks with tested temperature, pressure, and precursor-powder paths.
   - **Physics-Guarded Storm Feeds:** Fast 100-scenario weather ensembles with strict energy-balance checks sold to power grids and insurers.

---

## 5. All Four Scientific AI Briefs Remain Unapproved Drafts Without Executed Wet-Lab or Clinical Trials

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All 4 subtopics remain in `draft_awaiting_meaning_review` status until independent human review completes.
2. **No Clinical or Lab Safety Certification:** Computational shortlists and fast neural weather models do not replace wet-lab assays, clinical trials, or certified engineering solvers.
3. **Anchor Repository:** Primary evidence is pinned to `frontier-signal-atlas`.
