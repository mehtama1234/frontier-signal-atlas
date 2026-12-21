---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World Models in Production: Driving, Scientific & Digital Simulators
## Frontier Topic Conference Deck (`world_models_industrial_verticals`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `boundary_constraint` (1), `incentive_or_proxy_gap` (1), `sample_support` (1)
- **Maturity Distribution:** `deploying` (2), `emerging` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for World Models in Production: Driving, Scientific & Digital Simulators. We cover 3 pinned subtopics anchored to 2 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: World Models in Production: Driving, Scientific & Digital Simulators

### Plain-English Topic Primer (Zero Background Needed)

Companies use learned simulators to test self-driving cars on rare road hazards, forecast weather, model living cells, and check computer code before running it live. This topic studies what breaks when a simulator leaves clean lab benchmarks and faces real industrial workloads. Rare dangerous events are scarce in recorded data, so simulators often guess poorly right where safety matters most. Useful vertical simulators pair learned predictions with real physical measurements and strict test checks.

**Binding Limits Here:** Boundary Constraint (`boundary_constraint`); Incentive or Proxy Gap (`incentive_or_proxy_gap`); Sample Support Limit (`sample_support`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing | `deploying` | `sample_support` |
| 2 | Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators) | `deploying` | `boundary_constraint` |
| 3 | Digital, Code & Executable World Models for Reasoning Agents | `emerging` | `incentive_or_proxy_gap` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 3 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `boundary_constraint` (1), `incentive_or_proxy_gap` (1), `sample_support` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for World Models in Production: Driving, Scientific & Digital Simulators so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (2 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `counterfactual` | A structured what-if test that alters one factor while holding the rest of the scenario fixed to measure its causal effect. |
| `partial differential equations` | Mathematical equations linking how a physical quantity—such as wind, heat, or fluid pressure—changes across both space and time. |

<!-- Speaker Notes: Define only the exact technical words that appear in the World Models in Production: Driving, Scientific & Digital Simulators slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/3: Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a self-driving car practice rare road emergencies that almost never happen during normal fleet driving?
- **When This Answer Flips:** This virtual practice stops protecting real riders if the generated street reacts unrealistically to sudden brakes. Or fakes depth sensor readings that no real car would see.
- **What Actually Changes:** Instead of replaying fixed recorded road logs or training a driving simulator strictly from fleet-only road data. AV teams post-train a broad general-purpose world model to synthesize synchronized multi-sensor (camera and LiDAR) step-by-step trials controlled by driving actions, road layouts, and language prompts.
- **Why the Mechanism Works:** Broad pretraining supplies visual and physical priors for rare hazards never captured by the fleet. At the same time, action and layout conditioning lets the simulator react dynamically. When the planner takes a different steering or braking path than the original recording.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** Rare road hazards occur too infrequently in physical fleet logs to test every safety-critical reaction on public streets. This creates a severe sample-support gap in the tail of real-world driving.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Autonomous-driving surveys organize neural world models into future physical-world generation (image, BEV, occupancy, point-cloud), behavior planning, and coupled prediction-planning. This shows that open-loop log replay fails whenever a new planner deviates from the recorded ego trajectory.
  - *Industrial Lab:* Frontier AV labs now post-train general-purpose video world models into multi-sensor driving simulators. The Waymo World Model (Feb 2026) adapts Google DeepMind's Genie 3 to generate synchronized camera and 3D LiDAR outputs with driving-action, scene-layout. In addition, language control, alongside Wayve GAIA-4, Waabi UniSim, and NVIDIA Cosmos-Drive.
  - *Industry:* Robotaxi and trucking fleets log hundreds of millions of real miles yet still cannot collect enough real-world crashes, wrong-way drivers, or extreme weather events on public roads. This makes controllable closed-loop counterfactual simulation a core pillar of safety validation before expanding to new cities.
  - *Gap Diagnosis:* Transferring 2D internet video pretraining into 3D multi-sensor driving simulators dramatically widens long-tail scenario coverage. Yet certifying that a generated rare event obeys exact sensor physics, occlusion, and multi-agent reaction rules remains an unsolved validation boundary.
- **Disproof Test:** If a planner validated on synthetic rare-event step-by-step trials fails at the same rate on real closed-track staged hazards as a planner tested only on historical log replay. Or if generated LiDAR returns contradict physical occlusion geometry—then the neural simulator is not closing the long-tail validation gap.
- **SHA-256 Source Pin:** `5a7a4954b1a595a5dc700f960bcc7b5bc8eb895d04f35833d7e34c87c7f8b8b5` (`frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt`)

<!-- Speaker Notes: Direct system explanation for Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing: Normal road logs hold millions of routine trips but very few rare hazards like wrong-way cars or sudden storms. Plain replay breaks the moment a car chooses to steer differently, because the recorded street cannot react to the new path. A learned driving simulator fixes this by generating fresh camera and depth sensor views that react live to every turn or brake. Starting from broad video knowledge lets engineers stage rare events for safe practice before the car ever faces them on public roads. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: 5a7a4954b1a595a5... (claims_allowed: false). -->

---

# Subtopic 2/3: Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators)
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a learned weather or cell simulator run in minutes without blurring away rare extreme storms?
- **When This Answer Flips:** Speed turns into false confidence if conditions move far outside historical records where learned shortcuts break underlying physical conservation laws.
- **What Actually Changes:** Instead of stepping stiff partial differential equations forward on a fine grid for hours on a supercomputer—or emitting one blurred deterministic average. Scientific world models learn a probabilistic transition operator on multi-scale meshes that samples sharp, physically coherent ensemble trajectories in minutes.
- **Why the Mechanism Works:** Learning the coarse-to-fine transition directly from decades of reanalysis data bypasses tiny numerical stability time-steps. At the same time, diffusion-based ensemble sampling preserves sharp extreme-event tails (such as cyclone tracks) instead of washing them out into a blurry mean.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Chaotic physical systems obey strict conservation boundaries and amplify small initial uncertainties. If a simulator blurs uncertainty or runs too slowly to sample ensembles, decision makers miss rare extreme tail risks.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Computational physics and scientific ML formalize learned PDE and Earth-system emulators on spherical meshes and multi-scale graphs. This proves that deterministic mean-squared-error step-by-step trials blur fine turbulence over long horizons unless probabilistic ensemble sampling or conservation constraints are built into the transition operator.
  - *Industrial Lab:* Google DeepMind's GraphCast and diffusion-based GenCast generate 15-day global ensemble forecasts (0.25-degree resolution, >80 variables) in 8 minutes. Beating ECMWF ENS on 97.4% of 1,320 evaluated targets—while GenBio AI's AIDO Cell Simulator extends multi-scale world modeling to cellular perturbation dynamics.
  - *Industry:* National meteorological agencies, renewable-grid operators, insurers, and biotech R&D teams adopt learned scientific world models for orders-of-magnitude faster ensemble risk sweeps. Yet keep traditional physics solvers and wet-lab assays as ground-truth anchors whenever regimes drift outside historical reanalysis or assay distributions.
  - *Gap Diagnosis:* Data-driven scientific simulators slash inference time from supercomputer hours to minutes. However, because they are trained on historical reanalysis rather than exact governing conservation laws, they can violate mass/energy balance or under-predict unprecedented climate or biological perturbations.
- **Disproof Test:** If a learned weather or cellular world model drifts into unphysical energy/mass violations over multi-week step-by-step trials. Or scores worse than a numerical physics solver on unprecedented out-of-distribution climate regimes. Then learned data transitions cannot replace explicit conservation constraints alone.
- **SHA-256 Source Pin:** `3ed64ec9cdd29f83bec182ed9ac207f1ad30d050e761e2dd33447c29e82d9531` (`frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt`)

<!-- Speaker Notes: Direct system explanation for Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators): Classical weather code solves tiny physical steps one by one, so running many test futures takes hours. A learned simulator jumps across twelve-hour strides at high speed by learning patterns from decades of past records. If it guesses only one average future, rival storm paths blur together and hide the true danger. Instead, it draws dozens of sharp branch futures so planners can measure real storm risk. The catch is that past records alone do not force every branch to obey every physical law in brand-new climate regimes. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 3ed64ec9cdd29f83... (claims_allowed: false). -->

---

# Subtopic 3/3: Digital, Code & Executable World Models for Reasoning Agents
**Maturity:** `emerging` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do language agents often talk themselves into wrong plans, and how does turning their beliefs into runnable code fix it?
- **When This Answer Flips:** This code check stops helping when the real world is messy and unwritten. Like human office politics or soft fabrics that cannot be captured in clean rules.
- **What Actually Changes:** Instead of letting a language agent hallucinate future environment outcomes in free-form text or grade its own plans. Executable world-model systems synthesize explicit code transitions (or train on execution traces) and revise the model whenever real environment feedback produces a counterexample.
- **Why the Mechanism Works:** Running an explicit code transition inside a deterministic interpreter catches logical contradictions, state-tracking slips. In addition, invalid actions immediately rather than letting plausible-sounding prose hide a broken mental model.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Self-evaluation in natural language creates a severe proxy gap. Fluent explanations sound convincing even when the predicted next state violates the true rules of the environment.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Recent LLM-agent research decomposes language models across four world-model roles—state inference, policy, transition prediction, and reward evaluation. Showing that verbal chain-of-thought self-evaluation suffers from systematic blind spots unless grounded in executable code or external counterexample checks (WorldCoder, RAP, CWM).
  - *Industrial Lab:* Labs train execution-trace models (such as CWM 32B) and code-synthesizing world models that write explicit Python transition simulators, revise them on observed counterexamples. In addition, run tree search inside deterministic sandboxes before touching real software or robot APIs.
  - *Industry:* Coding, browser, and enterprise workflow agents achieve high reliability in reversible, test-verifiable software sandboxes (git repos, containers, unit tests). Yet break down in open-ended enterprise workflows where internal state transitions are undocumented and self-judging agents hallucinate task completion.
  - *Gap Diagnosis:* Asking an LLM to simulate complex state transitions purely in prose turns every step-by-step trial into an unchecked proxy guess. In contrast, compiling the agent's beliefs into executable code exposes exact counterexamples. But only in domains whose rules can be cleanly formalized.
- **Disproof Test:** If an agent that compiles. It also revises executable world-model code fails to catch state-transition bugs more often than a pure prose chain-of-thought planner on multi-step puzzle or software tasks. Then executable grounding is not closing the self-evaluation gap.
- **SHA-256 Source Pin:** `81a2757840a207f88993d85d819e0a6c9b33f7a11b7913cbd805291498c4dbc3` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json`)

<!-- Speaker Notes: Direct system explanation for Digital, Code & Executable World Models for Reasoning Agents: When a language agent predicts what will happen next as a plain text story, a smooth sentence can hide a broken rule. Worse, if the same agent grades its own story, it rarely spots its own mistake. Writing its mental model down as runnable code changes the game. Every step of a plan can be tested against strict rules before acting in the real world. Whenever real feedback disagrees with the code, the mismatch pinpoints the exact bug so the agent can repair its rule. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 81a2757840a207f8... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `world_models_industrial_verticals` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt` (`5a7a4954b1a595a5...`)
  - `frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt` (`3ed64ec9cdd29f83...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json` (`81a2757840a207f8...`)
- **Companion Whitepaper:** `docs/whitepapers/world_models_industrial_verticals.md`

<!-- Speaker Notes: Close the World Models in Production: Driving, Scientific & Digital Simulators deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
