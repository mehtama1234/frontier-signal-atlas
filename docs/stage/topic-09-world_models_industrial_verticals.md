---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World Models in Production: Driving, Scientific & Digital Simulators
## Where Learned Simulators Help and Where Real Physics Pushes Back

- **Topic 09** | **3** source-pinned frontier subtopics
- **Hard Limits Covered:** `sample_support` (1) · `boundary_constraint` (1) · `incentive_or_proxy_gap` (1)
- **Anchor Repositories:** `frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`
- **Review Gate:** `claims_allowed: false` (human verification required before final approval)

<!-- Speaker Notes: Welcome to Topic 9 on production world models across driving, earth science, and digital software agents. Learned simulators are moving out of research demos into real engineering stacks, yet each vertical hits a distinct physical or logical limit. All slides remain at claims_allowed: false until human review. -->

---

# Start From Zero: What a World Model Does

- A world model predicts how an environment changes after an action or over time.
- Instead of testing every move on real roads or waiting hours for a supercomputer, teams run a learned simulator first.
- Different fields need different guarantees: synchronized car sensors, sharp storm forecasts, or exact software state transitions.
- Three core questions separate useful simulators from fragile demos:
  1. How can a self-driving car practice rare hazards never seen in fleet logs?
  2. How can a fast weather model avoid blurring rare extreme storms?
  3. How can a reasoning agent check its plan instead of convincing itself in prose?

<!-- Speaker Notes: Start from zero. A world model is a learned predictor of what happens next. Its real value depends on whether it handles rare events, obeys physical limits, and exposes wrong plans before deployment. -->

---

# 1. Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing

- **Problem:** Fleet road logs rarely capture extreme emergencies, and replaying fixed videos breaks when the car steers onto a new path.
- **What Changes:** Post-train a broad world model to generate synchronized camera and LiDAR scenes driven by steering actions, road layouts, and text prompts.
- **Why It Works:** Broad pretraining supplies priors for rare hazards, while action conditioning updates surrounding traffic when the car changes course.
- **Hard Limit (`sample_support`):** Rare street hazards occur too seldom in physical fleet miles to cover every safety-critical reaction directly.
- **Disproof Test:** If planners tested on synthetic rare hazards fail staged closed-track tests at the same rate as log-replay planners, synthetic coverage fails.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/waymo-world-model-2026.txt` · SHA-256 `5a7a4954b1a595a5dc700f960bcc7b5bc8eb895d04f35833d7e34c87c7f8b8b5`

*Visual Cue: 2.5D Isometric Cutaway — Synchronized Camera + LiDAR Street Grid Updating Under New Steering Action.*

<!-- Speaker Notes: Replaying old driving recordings cannot test what happens when your new planner brakes earlier or swerves left. Action-conditioned multi-sensor simulators let engineers stage rare hazards on demand, though proving exact LiDAR occlusion geometry remains a strict validation boundary. -->

---

# 2. Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators)

- **Problem:** Fine-grid physics solvers take hours on supercomputers, while simple deterministic neural models average away sharp extreme storms.
- **What Changes:** Learn a probabilistic multi-scale transition operator from decades of reanalysis data to sample sharp ensemble forecasts in minutes.
- **Why It Works:** Direct coarse-to-fine transitions skip tiny numerical time-steps, and diffusion sampling keeps distinct storm tracks instead of one blurry average.
- **Hard Limit (`boundary_constraint`):** Chaotic physical systems follow strict energy and mass conservation rules that purely data-driven models can drift past.
- **Disproof Test:** If learned weather or cell models break energy balance over multi-week runs or miss unseen climate regimes, learned transitions alone fail.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/deepmind-gencast-2312.15796.txt` · SHA-256 `3ed64ec9cdd29f83bec182ed9ac207f1ad30d050e761e2dd33447c29e82d9531`

*Visual Cue: 2.5D Isometric Cutaway — Multi-Scale Globe Mesh → Fast Ensemble Branches vs. Blurred Mean Forecast.*

<!-- Speaker Notes: Cutting forecast time from supercomputer hours to minutes lets forecasters run large ensembles for rare cyclones. The catch is structural: because the model learns from historical reanalysis rather than exact conservation equations, unprecedented climate shifts still require physics checks. -->

---

# 3. Digital, Code & Executable World Models for Reasoning Agents

- **Problem:** Language agents that simulate future steps in free-form prose often talk themselves into invalid plans that ignore environment rules.
- **What Changes:** Synthesize explicit runnable code for environment transitions and revise that code whenever real execution returns a counterexample.
- **Why It Works:** Running transition code inside a deterministic interpreter catches state-tracking slips and illegal moves immediately instead of hiding them in fluent text.
- **Hard Limit (`incentive_or_proxy_gap`):** Free-form prose sounds convincing even when the predicted state breaks the true rules of the software or puzzle.
- **Disproof Test:** If an agent using runnable transition code catches no more state bugs than a prose-only planner, executable grounding adds no gain.
- **Source Pin:** `upenn-cis6280-world-models-concepts-research` · `analysis/why-ladder/l19-llms-code-executable-world-models.json` · SHA-256 `81a2757840a207f88993d85d819e0a6c9b33f7a11b7913cbd805291498c4dbc3`

*Visual Cue: 2.5D Isometric Cutaway — Prose Plan Passing Unchecked vs. Runnable Code Checked by Deterministic Interpreter.*

<!-- Speaker Notes: When a language model grades its own prose plan, fluency masks broken logic. Compiling its world beliefs into runnable code turns every mismatch with reality into an exact counterexample, provided the domain rules can be written down cleanly. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three vertical subtopics remain in `draft_awaiting_meaning_review` pending independent human review.
- **No Closed-Track Safety Certification:** Neural driving simulators expand scenario testing but do not replace physical occlusion checks or real-world track validation.
- **No Guaranteed Physical Conservation:** Learned scientific simulators still risk mass or energy drift outside historical training regimes.
- **Pinned Anchor Repositories:**
  - `frontier-signal-atlas` (`data/sources/world-models/waymo-world-model-2026.txt`, `deepmind-gencast-2312.15796.txt`)
  - `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/l19-llms-code-executable-world-models.json`)

<!-- Speaker Notes: Every vertical shows the same pattern: learned simulators speed up exploration dramatically, yet exact safety certification, physical conservation, and formalizable rules remain hard engineering gates. All drafts stay at claims_allowed: false until human sign-off. Thank you. -->
