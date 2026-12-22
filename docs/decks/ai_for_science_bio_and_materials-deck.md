---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# AI for Science, Bio/Drug Discovery & Materials Automation
## Frontier Topic Conference Deck (`ai_for_science_bio_and_materials`)

- **Subtopic Count:** 4 pinned frontier subtopics
- **Primary Fundamental Limits:** `boundary_constraint` (1), `feedback_or_delay` (2), `sample_support` (1)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for AI for Science, Bio/Drug Discovery & Materials Automation. We cover 4 pinned subtopics anchored to 1 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: AI for Science, Bio/Drug Discovery & Materials Automation

### Plain-English Topic Primer (Zero Background Needed)

Designing a new medicine, protein, or battery material requires finding a molecule that both works on paper and can actually be built in a physical lab. This topic studies how AI programs narrow millions of candidate structures down to a small set worth testing with real chemicals and robots. Computer predictions can miss subtle physical forces or suggest compounds that are impossible to manufacture. Closing the loop requires logging every failed lab experiment alongside every success so the next search round avoids dead ends.

**Binding Limits Here:** Boundary Constraint (`boundary_constraint`); Feedback or Delay Limit (`feedback_or_delay`); Sample Support Limit (`sample_support`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Biomolecular Structure Prediction & De Novo Protein Design | `inflecting` | `sample_support` |
| 2 | Generative Materials Discovery & DFT/Synthesizability Bottlenecks | `bottlenecked` | `feedback_or_delay` |
| 3 | Neural Weather, Climate & Physics PDE Surrogates | `deploying` | `boundary_constraint` |
| 4 | Self-Driving Wet Labs & Closed-Loop Robotic Synthesis | `emerging` | `feedback_or_delay` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`frontier-signal-atlas`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 4 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `boundary_constraint` (1), `feedback_or_delay` (2), `sample_support` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for AI for Science, Bio/Drug Discovery & Materials Automation so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (2 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `dft` | Density Functional Theory, a quantum-physics calculation that estimates electron energy in atoms and molecules from electron density. |
| `bayesian` | A probability framework that updates beliefs systematically whenever new data arrives and tracks uncertainty instead of a single point guess. |

<!-- Speaker Notes: Define only the exact technical words that appear in the AI for Science, Bio/Drug Discovery & Materials Automation slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/4: Biomolecular Structure Prediction & De Novo Protein Design
**Maturity:** `inflecting` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** If AI can now predict the 3D shape of almost any protein and drug pair, why do new medicines still take years to test in real labs?
- **When This Answer Flips:** For narrow, well-characterized binder targets where lab assays run fast in parallel, AI shortlists already cut early discovery from years to months.
- **What Actually Changes:** Computational biology shifted from rigid physics docking and single-protein folding to unified all-atom diffusion models (AlphaFold 3, Boltz-1/2) that jointly predict protein, nucleic-acid, and small-molecule complexes.
- **Why the Mechanism Works:** Joint all-atom modeling narrows millions of candidate molecules down to a focused shortlist of plausible binders in hours instead of years of blind high-throughput screening.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** It addresses the sample_support limit of exploring vast chemical/sequence space, though physical wet-lab assays remain mandatory. This happens because training data over-represents crystallized static structures rather than messy living biology.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Structural-biology models progressed from single-chain folding (AlphaFold 2) to all-atom biomolecular complexes (AlphaFold 3, RoseTTAFold All-Atom, open-source Boltz-1/2), modeling proteins, DNA/RNA, and small-molecule ligands together.
  - *Industrial Lab:* Labs combine diffusion structure generators (RFdiffusion, AlphaFold 3) with inverse-folding models to propose thousands of de novo binders in silico. At the same time, open weights (Boltz-1/2) democratize academic and biotech iteration.
  - *Industry:* Pharma and biotech pipelines discover that high in-silico structure confidence does not guarantee real wet-lab binding affinity, solubility, immunogenicity, or clinical safety. Keeping physical assays and clinical trials as the true gate.
  - *Gap Diagnosis:* Predicting a static 3D crystal-like pose became cheap. Yet real drug discovery lives in dynamic water-filled cells where off-target toxicity, expression yield, and sparse experimental binding data limit transfer.
- **Disproof Test:** If in-silico structure confidence scores predicted real wet-lab binding affinity, expression, and human toxicity with >95% precision without physical assays, wet-lab screening bottlenecks would disappear.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Biomolecular Structure Prediction & De Novo Protein Design: AI gives scientists a sharp shortlist by predicting how a drug and protein fit together in a still snapshot. Yet living bodies move, fold, and react in ways still snapshots do not capture. Every promising design still must pass real lab tests for safety and true effect. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 2/4: Generative Materials Discovery & DFT/Synthesizability Bottlenecks
**Maturity:** `bottlenecked` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** If AI already proposed millions of new battery and chip materials, why are they not sitting in phones and factories yet?
- **When This Answer Flips:** When generative models are paired directly with synthesis-recipe predictors and automated robotic furnaces, the lab funnel widens significantly.
- **What Actually Changes:** Materials discovery moved from manual element substitution to graph neural networks and crystal diffusion models (GNoME, MatterGen) capable of proposing millions of novel inorganic structures.
- **Why the Mechanism Works:** Generative and graph surrogates filter vast compositional spaces cheaply before spending expensive quantum-mechanical (DFT) compute or lab furnace time.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It exposes a stark feedback_or_delay bottleneck. Virtual generation takes milliseconds, quantum DFT verification takes hours, and proving a real synthesis pathway in a physical furnace takes weeks.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Materials-informatics audits emphasize that thermodynamic stability on a 0-Kelvin convex hull (DFT) is only a necessary filter. Not proof that a crystal can actually be synthesized at realistic temperatures and pressures.
  - *Industrial Lab:* Google DeepMind's GNoME predicted 2.4 million candidate crystal structures, while target-conditioned diffusion models (MatterGen) generate crystals with desired magnetic, electronic, or mechanical properties.
  - *Industry:* Battery, semiconductor, and catalyst R&D teams drown in millions of virtual crystal candidates. At the same time, expensive DFT calculations, synthesis-recipe planning, and physical furnace runs validate only dozens per month.
  - *Gap Diagnosis:* Candidate generation scaled 10,000× faster than verification. Without synthesizability-aware scoring and fast physical validation, generating millions of virtual crystals moves the bottleneck straight into DFT queues and wet-lab furnaces.
- **Disproof Test:** If >80% of AI-proposed inorganic crystals synthesized cleanly on the first furnace attempt without DFT filtering or recipe iteration, verification and synthesizability would not be the bottleneck.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Generative Materials Discovery & DFT/Synthesizability Bottlenecks: AI can generate millions of crystal ideas overnight, yet a computer sketch does not tell a chemist how to actually cook that crystal in a real furnace. Checking physics carefully and testing real samples in a lab is a slow funnel that limits how fast ideas become products. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 3/4: Neural Weather, Climate & Physics PDE Surrogates
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can AI weather models run a thousand times faster than classic physics supercomputers, yet still need physics checks during rare extreme storms?
- **When This Answer Flips:** When physics conservation laws are built directly into the model or. When a fast AI screens scenarios before a strict physics solver verifies the worst cases, drift stays contained.
- **What Actually Changes:** Forecasting and engineering simulation adopted learned neural surrogates (GraphCast, GenCast, Aurora) trained on decades of reanalysis. It also PDE trajectories to step forward in seconds on a single GPU. It avoids hours on a supercomputer.
- **Why the Mechanism Works:** Replacing fine-grid iterative PDE stepping with a learned multi-scale forward pass cuts inference compute by 1,000×+, unlocking large probabilistic ensembles that were previously unaffordable.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** It relieves the waiting_or_movement compute wall of numerical simulation. At the same time, hitting a boundary_constraint whenever the system drifts outside historical training regimes or violates physical conservation.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Scientific-ML work contrasts learned neural operators and graph/diffusion weather models against classical numerical PDE solvers, focusing on spectral bias, long-step-by-step trial drift, and conservation-law violations.
  - *Industrial Lab:* DeepMind (GraphCast, GenCast) and Microsoft (Aurora) run 10–15 day global weather ensembles orders of magnitude faster and cheaper than supercomputer numerical weather prediction (NWP) models.
  - *Industry:* Meteorological agencies, energy grid operators, and aerospace/CFD engineers deploy neural surrogates for rapid ensemble screening while retaining classical physics solvers for extreme out-of-distribution events and regulatory certification.
  - *Gap Diagnosis:* Neural surrogates excel inside historical reanalysis data distributions (like ERA5), yet break down on unprecedented climate extremes or unmodeled boundary conditions where exact conservation laws matter.
- **Disproof Test:** If purely data-driven neural surrogates preserved exact energy/mass conservation and beat physics solvers on unprecedented out-of-distribution storm intensities without physics constraints, conservation boundaries would not limit them.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Neural Weather, Climate & Physics PDE Surrogates: AI models learn patterns from decades of past weather, letting one chip forecast the globe in seconds. Because they learn from past records rather than strict physical laws, rare extreme storms can make long forecasts drift. Pairing fast AI ensembles with physics checks gets both speed and safety. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# Subtopic 4/4: Self-Driving Wet Labs & Closed-Loop Robotic Synthesis
**Maturity:** `emerging` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why does hooking an AI planner directly to lab robots beat having AI print a list of a thousand experiments for humans to run later?
- **When This Answer Flips:** If the lab robots jam often or misread noisy measurements, bad sensor data misleads the planner and slows work below a skilled human chemist.
- **What Actually Changes:** Experimental science connected AI planners directly to robotic synthesis and characterization hardware in a closed physical loop (propose → synthesize → measure → update model).
- **Why the Mechanism Works:** Logging every real physical success and failure automatically turns slow, sporadic human bench work into continuous active learning grounded in actual lab yields.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It directly attacks the feedback_or_delay limit of physical R&D. Without fast physical measurements feeding back into the model, AI planners stay stuck optimizing virtual proxies.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Autonomous-science groups (e.g., Lawrence Berkeley National Lab's autonomous materials labs / Genesis Mission) integrate Bayesian/LLM experiment planners with robotic powder-handling, furnaces, and automated X-ray/spectroscopy characterization.
  - *Industrial Lab:* Closed-loop lab platforms feed real failure and yield outcomes directly back into experiment-selection models, discovering workable synthesis recipes that static literature mining misses.
  - *Industry:* Real robotic wet labs hit physical friction—powder clumping, contaminated pipettes, ambiguous XRD spectra, and hardware maintenance—making hardware reliability and negative-result logging the true throughput limit.
  - *Gap Diagnosis:* Virtual AI proposals scale effortlessly, yet physical discovery only accelerates when robotic assays return clean, structured pass/fail measurements fast enough to update the planner every cycle.
- **Disproof Test:** If robotic synthesis setups spent more hours clearing jammed hardware and misreading noisy spectra than running valid assays compared with human chemists, closed-loop labs would not accelerate discovery.
- **SHA-256 Source Pin:** `f16ae7a8c4d860eec49369705070b4253561046912f3c245ea0d72eb8c74a471` (`frontier-signal-atlas` -> `data/frontier-sources-2026.md`)

<!-- Speaker Notes: Direct system explanation for Self-Driving Wet Labs & Closed-Loop Robotic Synthesis: A giant static list repeats the same dead ends because the planner never sees what happened at the bench. A closed loop feeds every real win and failed recipe right back into the planner so the next test gets smarter and reaches a working result faster. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: f16ae7a8c4d860ee... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `ai_for_science_bio_and_materials` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
  - `frontier-signal-atlas` -> `data/frontier-sources-2026.md` (`f16ae7a8c4d860ee...`)
- **Companion Whitepaper:** `docs/whitepapers/ai_for_science_bio_and_materials.md`

<!-- Speaker Notes: Close the AI for Science, Bio/Drug Discovery & Materials Automation deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
