---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI for Science, Bio/Drug Discovery & Materials Automation
## What works today, where it breaks, and the hard limit underneath

This deck explains how AI helps design proteins, medicines, new materials and weather forecasts. Also, where real labs must still check its work. It is for anyone who funds, plans or judges such research, with or without a science background. You will learn what each AI method does, where it fails. Also, which test would show that it fails.

- **Subtopics in this deck:** 4 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Boundary Constraint (`boundary_constraint`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 2
  - Sample Support Limit (`sample_support`): 1
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers AI for Science, Bio/Drug Discovery & Materials Automation. It holds 4 subtopics (Measured). They draw on 1 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# AI for Science, Bio/Drug Discovery & Materials Automation: The Core Problem and What Works Today

### What You Need to Know First

Designing a new medicine, protein or battery material means finding a molecule that works on paper. It must also be possible to build in a real lab. This topic studies how AI programs narrow millions of possible structures down to a small set. That set is worth testing with real chemicals and robots. Computer predictions can miss subtle physical forces. They can also suggest compounds that cannot be manufactured. Closing the loop means logging every failed lab experiment alongside every success. Then the next search round avoids paths that already failed.

**The most common limit here is the Boundary Constraint.** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Biomolecular Structure Prediction & De Novo Protein Design | `inflecting` | Sample Support Limit (`sample_support`) |
| 2 | Generative Materials Discovery & DFT/Synthesizability Bottlenecks | `bottlenecked` | Feedback or Delay Limit (`feedback_or_delay`) |
| 3 | Neural Weather, Climate & Physics PDE Surrogates | `deploying` | Boundary Constraint (`boundary_constraint`) |
| 4 | Self-Driving Wet Labs & Closed-Loop Robotic Synthesis | `emerging` | Feedback or Delay Limit (`feedback_or_delay`) |

### System Architecture Diagram

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`frontier-signal-atlas`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 4 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Key Terms Used Here
## The technical words this deck uses, in plain English (2 terms)

| Word or term | What it means |
| --- | --- |
| `dft` | Density Functional Theory, a quantum-physics calculation that estimates electron energy in atoms and molecules from electron density. |
| `bayesian` | A probability framework that updates beliefs systematically whenever new data arrives and tracks uncertainty instead of a single point guess. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Biomolecular Structure Prediction & De Novo Protein Design
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** Proteins are the molecules that do most of the work in living cells. Their 3D shape decides what they bind to, such as a drug molecule. Structure prediction models guess that shape from the chain of building blocks. De novo protein design means creating new proteins that do not exist in nature.
- **Why It Is a Problem:** AI can now predict the 3D shape of almost any pair of protein and drug. Yet new medicines still take years of testing in real labs. This subtopic explains why.
- **When This Answer Flips:** Some targets are narrow and well studied, and lab tests for them run fast and in parallel. There, AI shortlists already cut early discovery from years to months.
- **What teams change:** Computational biology used to rely on rigid physics docking and on folding one protein at a time. Docking means fitting a drug into a protein by computing physical forces. Now teams use all-atom diffusion models, such as AlphaFold 3 and Boltz-1/2. A diffusion model builds a structure from random noise step by step. These models predict proteins, DNA or RNA. Also, small drug molecules together as one complex.
- **Why the Mechanism Works:** The model places every atom of all the molecules at once. This narrows millions of candidate molecules to a short list of likely binders. A binder is a molecule that sticks to the target. The narrowing takes hours, where blind mass screening in the lab took years.
- **The limit underneath (Sample Support Limit):** This is a sample-support limit. The space of possible chemicals and sequences is vast. Also, AI helps search it. But lab tests stay required. The training data hold mostly frozen crystal structures, not the messy motion of living biology.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Structural-biology models moved from folding single protein chains, as in AlphaFold 2, to whole complexes at the atom level. The source names AlphaFold 3, RoseTTAFold All-Atom and the open-source Boltz-1/2. These model proteins, DNA, RNA and small drug molecules together.
  - *Research labs:* Labs combine diffusion structure generators, such as RFdiffusion and AlphaFold 3, with inverse-folding models. Inverse folding finds a chain of building blocks that will fold into a chosen shape. Together they propose thousands of new binders on the computer. Open model weights, such as Boltz-1/2, let university and biotech teams use and improve these models freely.
  - *Companies:* Drug companies find that high confidence in a computed structure does not guarantee results in the lab. A design may still fail to bind strongly, to dissolve, or to avoid an immune reaction. It may also fail clinical safety tests. So physical lab tests and clinical trials remain the true gate.
  - *The gap between them:* Predicting a still 3D pose, the kind seen in a crystal, became cheap. But real drug discovery happens in moving, water-filled cells. There, harm to the wrong targets, how much protein a cell makes. Also, scarce binding data limit what transfers.
- **Disproof Test:** how to prove it wrong. Suppose computed confidence scores predicted lab binding strength, protein yield and human toxicity with more than 95% precision. Suppose they did this without any lab tests. Then lab screening would no longer hold up drug discovery.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Biomolecular Structure Prediction & De Novo Protein Design. AI gives scientists a sharp shortlist by predicting how a drug and a protein fit together in a still snapshot. Living bodies move, fold and react in ways that still snapshots miss. Every promising design must still pass real lab tests for safety and true effect. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Generative Materials Discovery & DFT/Synthesizability Bottlenecks
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** Generative materials discovery uses AI to propose new crystals for batteries, chips and catalysts. A crystal is a solid whose atoms repeat in a regular pattern. Each idea must then be checked with physics calculations and in real lab furnaces.
- **Why It Is a Problem:** AI has already proposed millions of new battery and chip materials. Yet they are not in phones and factories. This subtopic explains why.
- **When This Answer Flips:** Some teams pair generative models directly with tools that predict a synthesis recipe, plus automated robotic furnaces. A synthesis recipe is the steps for making the material. Then far more ideas get through the lab checks.
- **What teams change:** Materials discovery used to rely on swapping chemical elements by hand. Now graph neural networks and crystal diffusion models propose millions of new inorganic structures. A graph neural network reads a crystal as atoms joined by bonds. The source names GNoME and MatterGen.
- **Why the Mechanism Works:** Generative and graph models screen huge spaces of possible compositions cheaply. Only then do teams spend costly computer time on atom-bonding physics, a quantum physics calculation of a material's energy. Lab furnace time comes after that.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit. Making a virtual crystal takes milliseconds. Checking it with atom-bonding physics takes hours. Proving a real way to make it in a furnace takes weeks.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Materials-informatics reviews stress one point. Stability computed by atom-bonding physics at absolute zero temperature is only a first filter. It does not prove that the crystal can be made at real temperatures and pressures.
  - *Research labs:* Google DeepMind's GNoME predicted 2.4 million candidate crystal structures (Assumed: the source reports it, not checked here). Target-driven diffusion models, such as MatterGen, generate crystals with chosen magnetic, electronic or mechanical properties.
  - *Companies:* Battery, semiconductor and catalyst research teams hold millions of virtual crystal candidates. Costly atom-bonding physics runs, recipe planning and real furnace runs check only dozens of them per month.
  - *The gap between them:* Making candidates became 10,000 times faster than checking them (Assumed: the source reports it, not checked here). Some teams lack scores for whether a crystal can be made. Also, fast lab checks. For them, millions of virtual crystals wait in atom-bonding physics queues and at lab furnaces.
- **Disproof Test:** how to prove it wrong. Suppose more than 80% of AI-proposed crystals formed cleanly on the first furnace attempt. Suppose this held without atom-bonding physics filtering or recipe changes. Then checking. Also, whether a crystal can be made, would not be what holds discovery up.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Generative Materials Discovery & atom-bonding physics/Synthesizability Bottlenecks. AI can generate millions of crystal ideas overnight. But a computer design does not tell a chemist how to make that crystal in a real furnace. Careful physics checks and real lab samples are slow steps. They limit how fast ideas become products. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Neural Weather, Climate & Physics PDE Surrogates
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A neural weather model is an AI program trained on decades of past weather records. It predicts the next state of the global weather in seconds. Learned programs that stand in for slow physics simulations are called surrogates.
- **Why It Is a Problem:** AI weather models can run a thousand times faster than classic physics supercomputers. Yet they still need physics checks during rare extreme storms. This subtopic explains why.
- **When This Answer Flips:** Drift stays contained in two cases. One is when physics conservation laws, which say mass and energy cannot appear or vanish, are built into the model. The other is when the fast AI screens many cases and a strict physics solver checks the worst ones.
- **What teams change:** Forecasting and engineering simulation adopted learned surrogates, such as GraphCast, GenCast and Aurora. They are trained on decades of re-analysed weather records and physics simulation runs. They step forward in seconds on a single GPU, a common AI chip. Classic models took hours on a supercomputer.
- **Why the Mechanism Works:** Classic solvers step through physics equations many times on a fine grid. The learned model replaces this with one pass that works at several scales. This cuts the computing needed by more than 1,000 times (Assumed: the source reports it, not checked here). Large sets of possible forecasts, called ensembles, become affordable.
- **The limit underneath (Boundary Constraint):** Two limits meet here. Speed eases the waiting limit of slow numerical simulation. But a boundary limit returns when the weather moves outside the historical training range. It also returns when the model breaks conservation of mass or energy.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Scientific machine-learning work compares learned neural operators and graph or diffusion weather models with classic physics solvers. It focuses on three faults. Spectral bias means the model misses fine detail. Drift is error that grows over long runs. And the model can break conservation laws.
  - *Research labs:* DeepMind's GraphCast and GenCast and Microsoft's Aurora run global weather ensembles of 10–15 days (Assumed: the source reports it, not checked here). The source reports they run far faster and cheaper than numerical weather prediction on supercomputers.
  - *Companies:* Weather agencies, energy grid operators and aerospace engineers use neural surrogates to screen many cases fast. They keep classic physics solvers for extreme events outside past records. They also keep them for official certification.
  - *The gap between them:* Neural surrogates do well inside the range of historical re-analysis data, such as ERA5. They break down on climate extremes never seen before. They also break down on edge conditions the model never learned, where exact conservation laws matter.
- **Disproof Test:** how to prove it wrong. Suppose purely data-driven surrogates kept exact conservation of energy and mass. Suppose they also beat physics solvers on storm strengths never seen before, with no physics rules built in. Then conservation limits would not hold them back.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Neural Weather, Climate & Physics physical-flow equation Surrogates. AI models learn patterns from decades of past weather, so one chip can forecast the globe in seconds. They learn from past records, not from strict physical laws. So rare extreme storms can make long forecasts drift. Pairing fast AI ensembles with physics checks keeps both speed and safety. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# Self-Driving Wet Labs & Closed-Loop Robotic Synthesis
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A self-driving lab connects an AI planner directly to lab robots. The robots make each sample and measure it. The results go straight back to the planner, which chooses the next experiment.
- **Why It Is a Problem:** One option is to have AI print a list of a thousand experiments for people to run later. The other is to connect the AI planner directly to lab robots. This subtopic explains why the direct loop reaches working results sooner.
- **When This Answer Flips:** The lab robots may jam often or misread noisy measurements. Then bad sensor data misleads the planner. Work slows below the pace of a skilled human chemist.
- **What teams change:** Experimental science connected AI planners directly to robots that make and measure samples. This forms a closed physical loop. The planner proposes, the robots make the sample, the instruments measure it. Also, the model updates.
- **Why the Mechanism Works:** Every real success and failure is logged automatically. Slow, irregular bench work by people becomes continuous learning. The planner chooses each next experiment from actual lab yields.
- **The limit underneath (Feedback or Delay Limit):** This is a feedback-or-delay limit of physical research. Without fast physical measurements returning to the model, AI planners keep tuning for virtual stand-in scores.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Autonomous-science groups join experiment planners with lab robots. The planners are Bayesian, meaning they update probabilities after each result, or based on large language models. The source names Lawrence Berkeley National Lab's autonomous materials labs and the Genesis Mission. The robots handle powders, run furnaces and take automatic X-ray and spectroscopy measurements.
  - *Research labs:* Closed-loop lab platforms feed real failures and yields straight back into the models that pick experiments. They find workable synthesis recipes that static searches of published papers miss.
  - *Companies:* Real robotic labs meet physical problems. Powders clump, pipettes that move small amounts of liquid get contaminated. Also, X-ray readings are unclear. Hardware also needs repairs. So hardware reliability and the logging of failed results set the real pace.
  - *The gap between them:* Virtual AI proposals are easy to make in large numbers. Physical discovery only speeds up when robotic tests return clean pass or fail measurements. Those must arrive fast enough to update the planner every cycle.
- **Disproof Test:** how to prove it wrong. Compare robotic setups with human chemists. Suppose the robots spend more hours clearing jams and misreading noisy readings than running valid tests. Then closed-loop labs would not speed up discovery.
- **Source file and its SHA-256 fingerprint:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Self-Driving Wet Labs & Closed-Loop Robotic Synthesis. A fixed list repeats the same failed paths, because the planner never sees what happened at the bench. A closed loop feeds every real success and failed recipe back into the planner. So each next test uses that result, and the team reaches a working result sooner. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: f16ae7a8c4d860ee (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 4 subtopics in `ai_for_science_bio_and_materials` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (fingerprint starts `f16ae7a8c4d860ee`)
- **The longer write-up of this topic:** `docs/whitepapers/ai_for_science_bio_and_materials.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
