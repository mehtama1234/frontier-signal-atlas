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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for World Models in Production: Driving, Scientific & Digital Simulators. We cover 3 pinned subtopics anchored to 2 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: World Models in Production: Driving, Scientific & Digital Simulators

In everyday terms, **World Models in Production: Driving, Scientific & Digital Simulators** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Boundary Constraint (`boundary_constraint`); Incentive or Proxy Gap (`incentive_or_proxy_gap`); Sample Support Limit (`sample_support`). For example, **Boundary Constraint**: Hard physical, legal, safety, or logic rules forbid solutions outside a strict safe region.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing | `deploying` | `sample_support` |
| 2 | Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators) | `deploying` | `boundary_constraint` |
| 3 | Digital, Code & Executable World Models for Reasoning Agents | `emerging` | `incentive_or_proxy_gap` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `boundary_constraint` (1), `incentive_or_proxy_gap` (1), `sample_support` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame World Models in Production: Driving, Scientific & Digital Simulators in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing
**Maturity:** `deploying` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a self-driving car practice rare road emergencies that almost never happen during normal fleet driving?
- **Why It Is Hard:** This virtual practice stops protecting real riders if the generated street reacts unrealistically to sudden brakes or fakes depth sensor readings that no real car would see.
- **Why the Mechanism Works:** Broad pretraining supplies visual and physical priors for rare hazards never captured by the fleet, while action and layout conditioning lets the simulator react dynamically when the planner takes a different steering or braking path than the original recording.
- **Fundamental Limit (`sample_support`):** Rare road hazards occur too infrequently in physical fleet logs to test every safety-critical reaction on public streets, creating a severe sample-support gap in the tail of real-world driving.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Autonomous-driving surveys organize neural world models into future physical-world generation (image, BEV, occupancy, point-cloud), behavior planning, and coupled prediction-planning, showing that open-loop log replay fails whenever a new planner deviates from the recorded ego trajectory.
  - *Industrial Lab:* Frontier AV labs now post-train general-purpose video world models into multi-sensor driving simulators: the Waymo World Model (Feb 2026) adapts Google DeepMind's Genie 3 to generate synchronized camera and 3D LiDAR outputs with driving-action, scene-layout, and language control, alongside Wayve GAIA-4, Waabi UniSim, and NVIDIA Cosmos-Drive.
  - *Industry:* Robotaxi and trucking fleets log hundreds of millions of real miles yet still cannot collect enough real-world crashes, wrong-way drivers, or extreme weather events on public roads, making controllable closed-loop counterfactual simulation a core pillar of safety validation before expanding to new cities.
  - *Gap Diagnosis:* Transferring 2D internet video pretraining into 3D multi-sensor driving simulators dramatically widens long-tail scenario coverage, yet certifying that a generated rare event obeys exact sensor physics, occlusion, and multi-agent reaction rules remains an unsolved validation boundary.
- **Disproof Test:** If a planner validated on synthetic rare-event rollouts fails at the same rate on real closed-track staged hazards as a planner tested only on historical log replay—or if generated LiDAR returns contradict physical occlusion geometry—then the neural simulator is not closing the long-tail validation gap.
- **SHA-256 Source Pin:** `5a7a4954b1a595a5dc700f960bcc7b5bc8eb895d04f35833d7e34c87c7f8b8b5` (`frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt`)

<!-- Speaker Notes: Everyday picture for Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing: Picture a flight simulator for pilots: you cannot wait for real engine fires or rare crosswinds to happen on passenger flights, so you build a responsive virtual cockpit that lets pilots rehearse rare emergencies thousands of times safely. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 5a7a4954b1a595a5... (claims_allowed: false). -->

---

# Subtopic 2/3: Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators)
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a learned weather or cell simulator run in minutes without blurring away rare extreme storms?
- **Why It Is Hard:** Speed turns into false confidence if conditions move far outside historical records where learned shortcuts break underlying physical conservation laws.
- **Why the Mechanism Works:** Learning the coarse-to-fine transition directly from decades of reanalysis data bypasses tiny numerical stability time-steps, while diffusion-based ensemble sampling preserves sharp extreme-event tails (such as cyclone tracks) instead of washing them out into a blurry mean.
- **Fundamental Limit (`boundary_constraint`):** Chaotic physical systems obey strict conservation boundaries and amplify small initial uncertainties; if a simulator blurs uncertainty or runs too slowly to sample ensembles, decision makers miss rare extreme tail risks.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Computational physics and scientific ML formalize learned PDE and Earth-system emulators on spherical meshes and multi-scale graphs, proving that deterministic mean-squared-error rollouts blur fine turbulence over long horizons unless probabilistic ensemble sampling or conservation constraints are built into the transition operator.
  - *Industrial Lab:* Google DeepMind's GraphCast and diffusion-based GenCast generate 15-day global ensemble forecasts (0.25-degree resolution, >80 variables) in 8 minutes—beating ECMWF ENS on 97.4% of 1,320 evaluated targets—while GenBio AI's AIDO Cell Simulator extends multi-scale world modeling to cellular perturbation dynamics.
  - *Industry:* National meteorological agencies, renewable-grid operators, insurers, and biotech R&D teams adopt learned scientific world models for orders-of-magnitude faster ensemble risk sweeps, yet keep traditional physics solvers and wet-lab assays as ground-truth anchors whenever regimes drift outside historical reanalysis or assay distributions.
  - *Gap Diagnosis:* Data-driven scientific simulators slash inference time from supercomputer hours to minutes, but because they are trained on historical reanalysis rather than exact governing conservation laws, they can violate mass/energy balance or under-predict unprecedented climate or biological perturbations.
- **Disproof Test:** If a learned weather or cellular world model drifts into unphysical energy/mass violations over multi-week rollouts or scores worse than a numerical physics solver on unprecedented out-of-distribution climate regimes, then learned data transitions cannot replace explicit conservation constraints alone.
- **SHA-256 Source Pin:** `3ed64ec9cdd29f83bec182ed9ac207f1ad30d050e761e2dd33447c29e82d9531` (`frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt`)

<!-- Speaker Notes: Everyday picture for Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators): Picture forecasting where a hurricane will make landfall: averaging five possible storm paths into one blurry line right down the middle predicts calm weather everywhere, whereas drawing fifty sharp sample tracks shows every coastal town its real storm risk. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 3ed64ec9cdd29f83... (claims_allowed: false). -->

---

# Subtopic 3/3: Digital, Code & Executable World Models for Reasoning Agents
**Maturity:** `emerging` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do language agents often talk themselves into wrong plans, and how does turning their beliefs into runnable code fix it?
- **Why It Is Hard:** This code check stops helping when the real world is messy and unwritten, like human office politics or soft fabrics that cannot be captured in clean rules.
- **Why the Mechanism Works:** Running an explicit code transition inside a deterministic interpreter catches logical contradictions, state-tracking slips, and invalid actions immediately rather than letting plausible-sounding prose hide a broken mental model.
- **Fundamental Limit (`incentive_or_proxy_gap`):** Self-evaluation in natural language creates a severe proxy gap: fluent explanations sound convincing even when the predicted next state violates the true rules of the environment.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Recent LLM-agent research decomposes language models across four world-model roles—state inference, policy, transition prediction, and reward evaluation—showing that verbal chain-of-thought self-evaluation suffers from systematic blind spots unless grounded in executable code or external counterexample checks (WorldCoder, RAP, CWM).
  - *Industrial Lab:* Labs train execution-trace models (such as CWM 32B) and code-synthesizing world models that write explicit Python transition simulators, revise them on observed counterexamples, and run tree search inside deterministic sandboxes before touching real software or robot APIs.
  - *Industry:* Coding, browser, and enterprise workflow agents achieve high reliability in reversible, test-verifiable software sandboxes (git repos, containers, unit tests), yet break down in open-ended enterprise workflows where internal state transitions are undocumented and self-judging agents hallucinate task completion.
  - *Gap Diagnosis:* Asking an LLM to simulate complex state transitions purely in prose turns every rollout into an unchecked proxy guess, whereas compiling the agent's beliefs into executable code exposes exact counterexamples—but only in domains whose rules can be cleanly formalized.
- **Disproof Test:** If an agent that compiles and revises executable world-model code fails to catch state-transition bugs more often than a pure prose chain-of-thought planner on multi-step puzzle or software tasks, then executable grounding is not closing the self-evaluation gap.
- **SHA-256 Source Pin:** `81a2757840a207f88993d85d819e0a6c9b33f7a11b7913cbd805291498c4dbc3` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json`)

<!-- Speaker Notes: Everyday picture for Digital, Code & Executable World Models for Reasoning Agents: Picture checking a tax return by writing a small spreadsheet formula instead of eyeballing a paragraph of math: the moment a real receipt disagrees with the formula, you see the exact bug and fix the rule. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 81a2757840a207f8... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `world_models_industrial_verticals` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt` (`5a7a4954b1a595a5...`)
  - `frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt` (`3ed64ec9cdd29f83...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json` (`81a2757840a207f8...`)
- **Companion Whitepaper:** `docs/whitepapers/world_models_industrial_verticals.md`

<!-- Speaker Notes: Close the World Models in Production: Driving, Scientific & Digital Simulators deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
