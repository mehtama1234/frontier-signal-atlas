---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI for Science, Bio/Drug Discovery & Materials Automation
## A Zero-Background, First-Principles Keynote (Topic 14)

- **4** source-pinned frontier subtopics across protein modeling, crystal discovery, physics weather surrogates, and robotic wet labs
- **Anchor Repo:** `frontier-signal-atlas`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome to Topic 14 on AI for science, biology, and materials. Today we look at where scientific models genuinely accelerate discovery and where physical experiments, quantum checks, and conservation laws remain the hard bottleneck. -->

---

# Start From Zero: How AI Assists Physical Science

- Discovering a new medicine, battery crystal, or storm forecast requires testing rules of atoms and fluid motion.
- Classic physics simulations solve exact equations step by step, which can take hours or weeks on supercomputers.
- **Scientific AI models** learn patterns from past lab structures and simulations to propose candidates or forecasts in seconds.
- Fast virtual guesses shrink millions of options down to a small shortlist quickly.
- However, a computer guess still cannot replace physical chemistry, living biology, or conservation of mass and energy.

<!-- Speaker Notes: Let us start from zero background. In physical science, generating a candidate on a screen is now fast and cheap. Proving that a molecule works safely inside a living body or cooks cleanly inside a real furnace is still slow and physical. -->

---

# 1. Biomolecular Structure Prediction & De Novo Protein Design

- **Problem:** Even when AI predicts the 3D shape of protein and drug pairs in minutes, real medicines still take years to test.
- **What Changes:** Models move from rigid single-protein folding to unified all-atom diffusion models that predict proteins, DNA, RNA, and drugs together.
- **Why It Works:** Joint all-atom modeling narrows millions of candidate molecules down to a focused shortlist of plausible binders in hours instead of years.
- **Hard Limit:** `sample_support` — training datasets mostly contain static crystallized structures rather than dynamic living cells and human toxicity responses.
- **Disproof Test:** If computer structure confidence scores predicted real lab binding, expression, and human safety above 95% without physical assays, wet labs would vanish.
- **Evidence Pin:** `frontier-signal-atlas` | `inflecting` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — All-Atom 3D Complex Generator → Narrow Candidate Shortlist → Mandatory Wet-Lab Assay Bench.*

<!-- Speaker Notes: All-atom structure models cut early molecule screening from years to hours. Still, static crystal data does not cover living cell chemistry, so physical wet-lab testing remains mandatory before any drug reaches patients. -->

---

# 2. Generative Materials Discovery & DFT/Synthesizability Bottlenecks

- **Problem:** AI models have proposed millions of new battery and chip crystals, yet almost none sit inside phones or factories today.
- **What Changes:** Discovery shifts from manual element swaps to graph networks and crystal diffusion models that generate millions of candidate structures rapidly.
- **Why It Works:** Fast learned filters prune huge chemical search spaces cheaply before spending slow quantum calculation hours or physical furnace time.
- **Hard Limit:** `feedback_or_delay` — virtual generation takes milliseconds, quantum stability checks take hours, and proving a real furnace recipe takes weeks.
- **Disproof Test:** If over 80% of AI-proposed crystals formed cleanly on the first furnace try without quantum filtering or recipe tuning, synthesis would not be the wall.
- **Evidence Pin:** `frontier-signal-atlas` | `bottlenecked` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Millisecond Crystal Generator → Hour-Long Quantum DFT Filter → Week-Long Furnace Synthesis Wall.*

<!-- Speaker Notes: Proposing a stable crystal on paper is only step one. Knowing which temperatures, pressures, and precursor powders actually make that crystal in a physical furnace is where the real delay sits. -->

---

# 3. Neural Weather, Climate & Physics PDE Surrogates

- **Problem:** AI weather models run a thousand times faster than physics supercomputers, yet still require physics checks during rare extreme storms.
- **What Changes:** Forecasting systems adopt learned multi-scale surrogates trained on decades of weather records to step forward in seconds on one GPU.
- **Why It Works:** Replacing fine-grid step-by-step equation solving with one forward neural pass cuts compute over 1,000 times and enables large forecast ensembles.
- **Hard Limit:** `boundary_constraint` — fast surrogates can drift outside historical regimes and violate exact conservation of energy or mass during unprecedented extremes.
- **Disproof Test:** If purely data-driven weather models kept exact mass and energy balance on record-breaking unseen storms without physics rules, conservation limits would not bind.
- **Evidence Pin:** `frontier-signal-atlas` | `deploying` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — Single-GPU Neural Forecast Step (1000x Speed) → Physical Conservation Boundary Check → Extreme-Storm Guard.*

<!-- Speaker Notes: Learned weather surrogates cut forecast runtimes from hours on a supercomputer to seconds on one chip. The catch is rare extreme weather outside historical records, where exact physical conservation laws still must guard the output. -->

---

# 4. Self-Driving Wet Labs & Closed-Loop Robotic Synthesis

- **Problem:** Printing a list of a thousand AI experiments for humans to run later leaves models stuck guessing without fresh physical results.
- **What Changes:** Labs connect AI planners directly to robotic mixers, furnaces, and sensors in a continuous propose, build, measure, and update loop.
- **Why It Works:** Automatically logging every real physical success and failed batch turns slow manual bench work into steady learning grounded in true lab yields.
- **Hard Limit:** `feedback_or_delay` — without rapid real-world measurements returning to the planner, models keep optimizing virtual proxies instead of physical reality.
- **Disproof Test:** If lab robots spent more hours clearing hardware jams and misreading noisy sensors than running valid assays versus humans, closed loops would not speed discovery.
- **Evidence Pin:** `frontier-signal-atlas` | `emerging` | `sha256:f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471`

*Visual Cue: 2.5D Isometric Cutaway — AI Planner → Robotic Synthesis & Sensor Array → Logged Success/Failure Feed Back to Planner.*

<!-- Speaker Notes: Recording failed physical batches is just as valuable as recording successes. Closing the loop between planner and lab robot ensures the model updates from real measured yields instead of virtual guesses. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 4 subtopics remain in `draft_awaiting_meaning_review` until independent human sign-off.
- **No Clinical, Regulatory, or Wet-Lab Yield Guarantees:** All mechanisms come from pinned research summaries, not executed laboratory trials or clinical approvals.
- **Pinned Anchor Repository:** `frontier-signal-atlas` (`data/frontier-sources-2026.md`).
- **Full Provenance:** Every subtopic maps directly to `platform/frontend/src/data/frontier-landscape.json` and its recorded SHA-256 hash.

<!-- Speaker Notes: All four scientific subtopics on these slides are pinned to their exact repository hashes and stay at claims_allowed: false until independent human review. Thank you. -->
