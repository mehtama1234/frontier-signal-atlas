---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Fast Scientific Predictions Still Wait on Physical Wet Labs, Real Furnaces, and Conservation Laws
## Virtual screening shrinks million-option lists in hours while chemistry, living cells, and physics decide outcomes

- How structure models speed up protein and crystal screening before synthesis begins.
- Why real synthesis rules and physical lab work done per second still decide total discovery speed.
- How learned physics shortcut models cut simulation time while requiring conservation checks.
- Where closed-loop robotic labs turn negative experiments into durable private data advantages.

<!-- Speaker Notes: Welcome to this session on AI for science, biology, and materials. Today we look at where scientific models speed up discovery and where physical tests, quantum checks, and conservation laws stay hard limits. -->

---

# Filtering One Million Molecules Takes One Hour Virtually Versus Two Thousand Years by Hand

- Finding a new medicine, battery crystal, or storm forecast requires checking rules of atoms and moving air.
- Classic physics programs solve exact step-by-step equations, which can take hours or weeks on supercomputers.
- Suppose testing 1,000,000 molecules in a real lab at 1 day each takes 2,740 years. An AI filter narrows 1,000,000 options down to 100 top candidates in 1 hour.
- Fast virtual screening shrinks huge lists down to small shortlists quickly.
- Still, a computer guess cannot replace real chemistry, living cells, or conservation of mass and energy.

<!-- Speaker Notes: Let us start from zero background. In physical science, generating a candidate on a screen is now fast and cheap. Proving that a molecule works safely inside a living body or bakes cleanly in a real furnace is still slow and physical. -->

---

# 1. All-Atom Shape Models Shrink Drug Shortlists in Hours, Yet Living-Cell Tests Still Drive Timelines

- **Problem:** Even when AI predicts the 3D shape of protein and drug pairs in minutes, real medicines still take years to test.
- **What Changes:** Models move from rigid single-protein folding to unified all-atom models that predict proteins, DNA, RNA, and drugs together.
- **Concrete Math:** Suppose an AI screens 1,000,000 drug shapes in 2 hours and picks the top 100 binders. If 10 bind in a real dish and 1 passes human safety tests, physical lab work still drives 95% of total years.
- **Why It Works:** Joint all-atom modeling cuts early screening from years down to hours by discarding poor shapes before touching a lab bench.
- **Hard Limit:** `sample_support` — training datasets mostly hold static crystallized shapes rather than moving living cells and human toxicity data.
- **Disproof Test:** If computer shape confidence predicted real lab binding, expression, and human safety above 95% without physical assays, wet labs would vanish.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — All-Atom 3D Complex Generator → Narrow Candidate Shortlist → Mandatory Wet-Lab Assay Bench.*

<!-- Speaker Notes: All-atom shape models cut early molecule screening from years to hours. Still, static crystal data does not cover living cell chemistry, so physical wet-lab testing stays mandatory before any drug reaches patients. -->

---

# 2. Crystal Generators Propose Options in Milliseconds While Quantum Checks Take Hours and Furnaces Take Weeks

- **Problem:** AI models have proposed millions of new battery and chip crystals, yet almost none sit inside phones or factories today.
- **What Changes:** Discovery shifts from manual element swaps to learned crystal generators that propose millions of atomic layouts rapidly.
- **Concrete Math:** Suppose a generator proposes 10,000 crystals in 10 seconds (1 millisecond each). Checking 10,000 with 4-hour quantum energy math takes 40,000 compute-hours. Baking 100 finalists in a furnace at 1 week each takes 100 furnace-weeks.
- **Why It Works:** Fast learned filters prune huge chemical search spaces cheaply before spending slow quantum math hours or physical furnace time.
- **Hard Limit:** `feedback_or_delay` — virtual generation takes milliseconds, quantum stability checks take hours, and proving a real furnace recipe takes weeks.
- **Disproof Test:** If over 80% of AI-proposed crystals formed cleanly on the first furnace try without quantum filtering or recipe tuning, synthesis would not be the limit.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Millisecond Crystal Generator → Hour-Long Quantum Energy Filter → Week-Long Furnace Synthesis Limit.*

<!-- Speaker Notes: Proposing a stable crystal on paper is only step one. Knowing which temperatures, pressures, and precursor powders actually make that crystal in a physical furnace is where the real delay sits. -->

---

# 3. Learned Weather Shortcuts Run One Thousand Times Faster Yet Need Conservation Checks on Extreme Storms

- **Problem:** AI weather models run 1,000 times faster than physics supercomputers, yet still require physics checks during rare extreme storms.
- **What Changes:** Forecasting teams use learned multi-scale shortcut models trained on decades of weather records to step forward in seconds on 1 chip.
- **Concrete Math:** Suppose a physics supercomputer takes 1,000 seconds (16.7 minutes) for 1 global forecast. A learned shortcut runs in 1 second on 1 chip, letting centers run 100 storm paths in 100 seconds instead of 28 hours.
- **Why It Works:** Replacing fine-grid step-by-step equation solving with one forward neural pass cuts compute over 1,000 times and enables large forecast sets.
- **Hard Limit:** `boundary_constraint` — fast shortcut models can drift outside past weather records and break exact mass or energy balance during unprecedented storms.
- **Disproof Test:** If purely data-driven weather models kept exact mass and energy balance on record-breaking unseen storms without physics rules, conservation limits would not bind.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Single-Chip Neural Forecast Step (1000x Speed) → Physical Conservation Boundary Check → Extreme-Storm Guard.*

<!-- Speaker Notes: Learned weather models cut forecast runtimes from sixteen minutes on a supercomputer to one second on one chip. The catch is rare extreme weather outside historical records, where exact physical conservation laws still must guard the output. -->

---

# 4. Closed-Loop Robotic Labs Log Failed Batches Automatically, Giving Planners Forty Times More Real Feedback

- **Problem:** Printing a list of 1,000 AI experiments for humans to run later leaves models stuck guessing without fresh physical results.
- **What Changes:** Labs wire AI planners directly to robotic mixers, furnaces, and sensors in a continuous propose, build, measure, and update loop.
- **Concrete Math:** Suppose a manual lab runs 10 batches per month and logs only 2 winners. A robotic loop running 20 batches per week logs 80 real pass-fail results per month, giving the planner 40 times more real feedback.
- **Why It Works:** Logging every real success and failed batch turns slow manual bench work into steady learning grounded in true lab yields.
- **Hard Limit:** `feedback_or_delay` — without rapid real-world measurements returning to the planner, models keep chasing virtual scores instead of physical reality.
- **Disproof Test:** If lab robots spent more hours clearing hardware jams and misreading noisy sensors than running valid assays versus humans, closed loops would not speed discovery.
- **Evidence Pin:** `frontier-signal-atlas` | `emerging` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — AI Planner → Robotic Synthesis & Sensor Array → Logged Success/Failure Feed Back to Planner.*

<!-- Speaker Notes: Recording failed physical batches is just as valuable as recording successes. Closing the loop between planner and lab robot ensures the model updates from real measured yields instead of virtual guesses. -->

---

# Over Three to Five Years, Two-Day Robotic Assay Cycles Replace Screen-Only Candidate Lists

- **Milestones:** All-atom drug models add live cell-response data, while robotic furnaces log failed recipes alongside successes in shared lab loops.
- **Limits That Move Next:** Virtual screening wait time drops near zero, while real cell toxicity (`sample_support`) and furnace synthesis (`feedback_or_delay`) remain primary limits.
- **Concrete Math:** Suppose robotic labs cut test cycle time from 14 days to 2 days. Teams run 26 learning rounds per year instead of 3.
- **What Settles the Debate:** Track first-try physical synthesis yield and real human-safety pass rates rather than screen-only shape scores.
- **What Stalls:** Purely virtual crystal lists without real furnace recipes, and data-only storm models that break mass balance during extreme weather.

*Visual Cue: 2.5D Isometric Cutaway — Fast 2-Day Robotic Assay Loop Feeding Verified Pass-Fail Yields Back Into an All-Atom Planner.*

<!-- Speaker Notes: In the next three to five years, virtual screening speed is no longer the scarce resource. Winning teams will shrink physical test cycles from fourteen days to two days and log every failed batch so planners learn real chemistry. -->

---

# Durable Scientific Margins Sit in Private Pass-Fail Lab Datasets and Physics-Checked Storm Feeds

- **Who Pays:** Drug makers, battery and semiconductor manufacturers, energy grids, insurers, and agricultural firms exposed to extreme weather.
- **Plain Unit Economics:** Suppose 1 failed late-stage drug trial costs $200,000,000. Catching 1 bad candidate early via cell assays saves $200,000,000 against a $2,000,000 screen.
- **Where Durable Value Sits:** Open shape predictors turn into cheap look-alikes virtual screening. Durable value sits in proprietary failed-batch datasets, calibrated robotic wet labs, and certified physics-checked forecasts.
- **Build vs. Buy:** Mid-size labs should buy cloud weather and shape tools, while building private wet-lab assay data tied to their own target molecules.
- **Concrete Product Wedges:** Automated furnace recipe planners, physics-guarded extreme storm risk feeds for insurers, and closed-loop contract wet-lab testing services.

*Visual Cue: 2.5D Isometric Cutaway — Proprietary Pass-Fail Wet-Lab Database Powering Early Drug Toxicity Filtering and Certified Storm Risk Feeds.*

<!-- Speaker Notes: Open shape models make screen-only predictions cheap for everyone. Durable commercial value moves to teams that own physical pass-fail lab records, reliable robotic test benches, and physics-checked forecasts that regulated buyers can trust. -->

---

# All Four Scientific AI Briefs Remain Unapproved Drafts Without Executed Wet-Lab or Clinical Trials

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All sections remain in draft awaiting human review until independent human sign-off.
- **No Clinical, Regulatory, or Wet-Lab Yield Guarantees:** All mechanisms come from pinned research summaries, not executed laboratory trials or clinical approvals.
- **Pinned Anchor Repository:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`).
- **Full Source Record:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded verified source fingerprint.

<!-- Speaker Notes: All four scientific subtopics on these slides are pinned to their exact repository hashes and stay at claims_allowed: false until independent human review. Thank you. -->
