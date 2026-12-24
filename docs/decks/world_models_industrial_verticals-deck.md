---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World Models in Production: Driving, Scientific & Digital Simulators
## A plain-words slide deck on one frontier topic (`world_models_industrial_verticals`)

This deck explains how companies use learned simulators for driving, weather, living cells and computer code. It is for anyone who decides whether to trust such a simulator, with or without a technical background. You will learn what each simulator does, where it fails, and which test would show that it fails.

- **Subtopics in this deck:** 3 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Boundary Constraint (`boundary_constraint`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 1
  - Sample Support Limit (`sample_support`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 2
  - `emerging`, an active research area with open failures: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers World Models in Production: Driving, Scientific & Digital Simulators. It holds 3 subtopics (Measured). They draw on 2 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: World Models in Production: Driving, Scientific & Digital Simulators

### Plain-English Topic Primer (Zero Background Needed)

A learned simulator is a computer program trained on recorded data to predict what happens next. Companies use them to test self-driving cars on rare road hazards. They also use them to forecast weather, to model living cells and to check computer code before it runs for real. This topic asks what goes wrong when such a simulator leaves tidy lab tests and meets real company work. Rare dangerous events are scarce in recorded data. So a simulator often guesses badly exactly where safety matters most. The useful ones pair their predictions with real physical measurements and strict tests.

**The most common limit here is the Boundary Constraint.** Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing | `deploying` | Sample Support Limit (`sample_support`) |
| 2 | Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators) | `deploying` | Boundary Constraint (`boundary_constraint`) |
| 3 | Digital, Code & Executable World Models for Reasoning Agents | `emerging` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 3 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (1 terms)

| Word or term | What it means |
| --- | --- |
| `counterfactual` | A structured what-if test that alters one factor while holding the rest of the scenario fixed to measure its causal effect. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 3: Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A learned driving simulator is a program that makes fresh camera and depth-sensor views of a street. The views change when the test car steers or brakes. Engineers use it to practise rare road emergencies before a car meets them.
- **Why It Is a Problem:** A self-driving car must react well to emergencies that almost never happen in normal driving. Examples are a car driving the wrong way or a sudden storm. Recorded drives hold few of these events.
- **When This Answer Flips:** The practice stops protecting riders if the made-up street reacts in a way a real street would not, for example after a sudden brake. It also stops helping if the simulator makes depth-sensor readings that no real car would record.
- **What teams change:** Teams used to replay recorded drives, or train a simulator only on their own fleet's driving data. Now they start from a general video model trained on a broad range of video. They then train it further to produce matching camera and LiDAR views. LiDAR is a sensor that measures distance with laser light. The views respond to driving actions, road layouts and written instructions.
- **Why the Mechanism Works:** The broad starting model has already seen many scenes that the fleet never recorded. So it can show rare hazards the fleet has no data for. Because the views respond to the car's actions, the street reacts when the planner steers or brakes differently from the recording. A plain replay cannot do this, because a recording never changes.
- **The limit underneath (Sample Support Limit):** Rare road hazards happen too seldom in recorded fleet driving to test every safety reaction on public streets. This leaves too few real examples at the rare end of driving.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* University surveys sort driving simulators into three jobs: making future scenes, planning the car's behaviour, and doing both together. They show that replaying a fixed recording fails as soon as a new planner drives a different path from the one recorded.
  - *Research labs:* Driving research labs now take general video models and train them further into driving simulators with several sensors. The source names the Waymo World Model (February 2026). It adapts Google DeepMind's Genie 3 to produce matching camera and 3D LiDAR views. Those views respond to driving actions, scene layout and written instructions. The source also names Wayve GAIA-4, Waabi UniSim and NVIDIA Cosmos-Drive.
  - *Companies:* Robotaxi and trucking fleets record hundreds of millions of real miles (Assumed: the source reports it, not checked here). They still cannot collect enough real crashes, wrong-way drivers or extreme weather on public roads. So they rely on simulated what-if tests, where the street reacts to the car. These tests are a main part of safety checks before a fleet moves to a new city.
  - *The gap between them:* Training on flat internet video and moving that into 3D driving simulators covers many more rare scenes. It is still unsolved how to prove that a made-up rare event follows real sensor physics. That includes what each sensor can and cannot see, and how other road users react.
- **Disproof Test:** how to prove it wrong. Train one planner on simulated rare events. Train another only on replayed recordings. Then stage real hazards on a closed test track. If both planners fail at the same rate, the simulator is not closing the gap. It also fails if its LiDAR readings show objects a real sensor could not see from that spot.
- **Source file and its SHA-256 fingerprint:** `5a7a4954b1a595a5dc700f960bcc7b5bc8eb895d04f35833d7e34c87c7f8b8b5` (`frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt`)

<!-- Speaker Notes: Autonomous Driving Neural Simulators & Counterfactual Long-Tail Testing. Normal recorded drives hold many routine trips and few rare hazards. A plain replay breaks as soon as the car steers differently, because a recording cannot react. A learned driving simulator makes fresh sensor views that react to each turn or brake. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 5a7a4954b1a595a5 (claims_allowed: false). -->

---

# Subtopic 2 of 3: Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators)
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A learned weather or cell simulator is a program trained on decades of past records. It predicts the next state of the weather, or of a living cell, much faster than classic physics code.
- **Why It Is a Problem:** Forecasters need many possible futures quickly, and the rare extreme storms must stay visible in them. A learned simulator can run in minutes, but it can smooth those rare storms away.
- **When This Answer Flips:** Speed turns into false confidence when conditions move far outside the historical records. There the learned shortcuts can break the physical laws that keep mass and energy in balance.
- **What teams change:** Classic weather code solves physics equations in tiny steps on a fine grid, for hours on a supercomputer. Some learned models instead give one smoothed average forecast. Scientific world models do neither. They learn how the weather moves from one state to the next on meshes at several scales. They then draw many sharp sample futures in minutes.
- **Why the Mechanism Works:** The model learns the large and small steps straight from decades of re-analysed weather records. So it does not need the tiny time steps that classic code needs to stay stable. It draws each sample future separately with a diffusion model, a type of model that builds a sample from random noise step by step. This keeps rare extreme events, such as cyclone paths, sharp instead of averaging them away.
- **The limit underneath (Boundary Constraint):** Weather and cells follow strict conservation laws: mass and energy cannot appear or vanish. Small uncertainties at the start also grow large over time. If a simulator smooths that uncertainty away, or runs too slowly to draw many futures, decision makers miss the rare extreme risks.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Physics and scientific machine-learning research sets out learned versions of weather and Earth-system equations on round and multi-scale meshes. It shows a known failure: a model trained to match one average future smooths away fine turbulence over long forecasts. This holds unless the model samples many futures, or has conservation laws built in.
  - *Research labs:* Google DeepMind's GraphCast and GenCast make 15-day global sets of forecasts (Assumed: the source reports it, not checked here). They run at 0.25-degree grid spacing with more than 80 weather variables (Assumed). They finish in 8 minutes (Assumed). The source reports that they beat the European centre's ECMWF ENS forecast on 97.4% of 1,320 tested targets (Assumed). GenBio AI's AIDO Cell Simulator applies the same idea to how cells respond when they are disturbed.
  - *Companies:* Weather agencies, power-grid operators, insurers and biotech research teams use learned simulators to run large sets of risk forecasts far faster. They keep classic physics code and wet-lab experiments as the reference. They fall back on those whenever conditions move outside the past records.
  - *The gap between them:* Learned simulators cut run time from hours on a supercomputer to minutes. But they learn from past records, not from the exact laws of physics. So they can break the balance of mass or energy. They can also under-predict climate or biological changes never seen before.
- **Disproof Test:** how to prove it wrong. Run the learned simulator forward for several weeks. If it starts to create or lose mass or energy, the idea fails. It also fails if it scores worse than classic physics code on climate conditions never seen in the records. Either result shows that learned steps cannot replace explicit conservation laws.
- **Source file and its SHA-256 fingerprint:** `3ed64ec9cdd29f83bec182ed9ac207f1ad30d050e761e2dd33447c29e82d9531` (`frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt`)

<!-- Speaker Notes: Scientific & Multi-Scale World Models (Weather, Climate & Cellular Simulators). Classic weather code works through tiny physical steps, so many test futures take hours. A learned simulator takes twelve-hour steps, learned from decades of records. It draws dozens of sharp sample futures, so planners can measure real storm risk. Past records alone do not force every future to obey physical law in new climate conditions. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 3ed64ec9cdd29f83 (claims_allowed: false). -->

---

# Subtopic 3 of 3: Digital, Code & Executable World Models for Reasoning Agents
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **What this is:** An executable world model is a short computer program that an AI agent writes to describe how its task works. The agent runs that program to test a plan before it acts. An AI agent is a program that takes actions, such as editing files or using a browser, to finish a task.
- **Why It Is a Problem:** Language agents often reason their way into wrong plans. When an agent predicts the next step as a written story, a smooth sentence can hide a broken rule. When the same agent grades its own story, it seldom spots its own mistake.
- **When This Answer Flips:** The code check stops helping when the real task has messy, unwritten rules. Examples are office politics, or soft fabrics that clean rules cannot describe.
- **What teams change:** Teams used to let the agent describe future outcomes in free text and grade its own plans. Now the agent writes its picture of the task as runnable code, or learns from records of real program runs. When real feedback contradicts the code, the agent repairs the code.
- **Why the Mechanism Works:** The code runs in an interpreter that always gives the same output for the same input. So a contradiction, a lost track of the current state, or a forbidden action shows up at once. A fluent paragraph cannot hide it.
- **The limit underneath (Incentive or Proxy Gap):** An agent that judges its own written reasoning is grading itself with a score that is not the real goal. A fluent explanation can sound right even when the predicted next state breaks the task's real rules.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Recent research splits a language model's picture of a task into four jobs. The jobs are working out the current state, choosing actions, predicting the next state, and judging rewards. It shows that self-grading in words has steady blind spots. The fix is to tie it to runnable code or to outside counter-examples. The work named is WorldCoder, RAP and CWM.
  - *Research labs:* Labs train models on records of real program runs, such as CWM 32B (32 billion model numbers; Assumed: the source reports it, not checked here). They also build models that write Python simulators of the task. These models repair the simulator when it is shown wrong. They search through plans inside closed test copies before touching real software or robot controls.
  - *Companies:* Coding, browser and office-workflow agents are reliable in software test areas where each step can be undone and checked. Examples are code stores, containers and unit tests. They break down in open office workflows, where the internal steps are not written down. There, self-grading agents report tasks as done when they are not.
  - *The gap between them:* Asking a language model to act out complex steps in prose turns every trial into an unchecked guess. Turning its beliefs into code exposes exact counter-examples. This only works where the task's rules can be written down cleanly.
- **Disproof Test:** how to prove it wrong. Compare two agents on multi-step puzzles or software tasks. One writes and repairs code that describes the task. The other only reasons in prose. If the code-writing agent catches step errors no more often, the code is not closing the self-grading gap.
- **Source file and its SHA-256 fingerprint:** `81a2757840a207f88993d85d819e0a6c9b33f7a11b7913cbd805291498c4dbc3` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json`)

<!-- Speaker Notes: Digital, Code & Executable World Models for Reasoning Agents. When an agent predicts the next step as a story, a smooth sentence can hide a broken rule. Writing the agent's model of the task as runnable code lets each plan step be tested against strict rules first. When real feedback disagrees with the code, the mismatch points to the exact bug. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 81a2757840a207f8 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 3 subtopics in `world_models_industrial_verticals` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `frontier-signal-atlas` -> `data/sources/world-models/waymo-world-model-2026.txt` (fingerprint starts `5a7a4954b1a595a5`)
  - `frontier-signal-atlas` -> `data/sources/world-models/deepmind-gencast-2312.15796.txt` (fingerprint starts `3ed64ec9cdd29f83`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l19-llms-code-executable-world-models.json` (fingerprint starts `81a2757840a207f8`)
- **The longer write-up of this topic:** `docs/whitepapers/world_models_industrial_verticals.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
