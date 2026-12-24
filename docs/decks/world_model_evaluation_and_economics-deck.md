---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World-Model Evaluation, Physics Verification & Deployment Economics
## A plain-words slide deck on one frontier topic (`world_model_evaluation_and_economics`)

This deck explains how to test learned video simulators and what they cost to build and run. It is for anyone who decides whether to trust or pay for such a simulator, with or without a technical background. You will learn which tests catch broken physics, why exact likelihood scores matter for planning, and where shared base models stop helping.

- **Subtopics in this deck:** 3 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 1
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `emerging`, an active research area with open failures: 1
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `22bdcbe6939f3132`.

<!-- Speaker Notes: This deck covers World-Model Evaluation, Physics Verification & Deployment Economics. It holds 3 subtopics (Measured). They draw on 2 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: World-Model Evaluation, Physics Verification & Deployment Economics

### Plain-English Topic Primer (Zero Background Needed)

A video simulator is a program that makes the next video frames of a scene. It can look sharp to the eye and still break basic laws of motion, contact, or cause and effect. This topic asks how to test whether a learned simulator obeys physics, not only whether its frames look good. It also tracks the real computing cost of collecting video, filtering out bad clips and running long simulations. Without hard physics checks and clear cost limits, teams can spend large budgets on simulators. Those simulators then fail the first time a controller relies on them.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Physics Adherence, Control-Systems Probing & Counterfactual Evaluation | `bottlenecked` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 2 | Exact-Likelihood Normalizing Flows as Probabilistic World Models | `emerging` | Information Limit (`information`) |
| 3 | World Foundation Model Data Flywheels, Video Curation & Compute Walls | `inflecting` | Waiting or Movement Limit (`waiting_or_movement`) |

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

# Subtopic 1 of 3: Physics Adherence, Control-Systems Probing & Counterfactual Evaluation
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A world-model test checks whether a learned video simulator obeys physical rules. A learned video simulator is a program that makes the next video frames after it gets a command. The test looks at more than how sharp or smooth the clip looks.
- **Why It Is a Problem:** Most video tests grade how sharp and smooth a clip looks. They do not check whether objects obey physical rules. So a simulator can earn a top score while a rolling ball shrinks, or a hidden chair vanishes when the camera turns back.
- **When This Answer Flips:** Even strict physics tests stop telling the full story if models are tuned on the fixed public test clips. The tests then need fresh physical setups that no model has seen.
- **What teams change:** Teams used to rank simulators by how sharp the pictures look, or by one error score for a single predicted path. Now WorldMark gives every model the same set of commands. Other test sets check whether objects keep their mass and size. They also time how fast the scene reacts to each command, and check whether the model remembers a room. They compare the results against controlled real recordings. The source names Physics-IQ Verified, WorldModelBench and WorldScore.
- **Why the Mechanism Works:** The tests score several things apart from picture quality. First, does the scene react to a command, and how fast? Second, do objects stay put when they are out of view? Third, do objects keep their mass and size? Scoring these apart shows exact failures. Examples are a shrinking object, a slow reaction to a new command, or a forgotten room. A single picture-quality score hides these failures.
- **The limit underneath (Incentive or Proxy Gap):** Training a model to win on picture-quality scores rewards a stand-in for the real goal. The model can look real to human eyes and still break the physical laws that planning and control need.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Test sets from 2025 and 2026 show a clear split between looking real and obeying physics. WorldModelBench holds 67K human labels across 14 models (Assumed: the source reports it, not checked here). It catches broken mass conservation that video-quality scores miss. WorldScore holds 3,000 test cases (Assumed) covering 3D, 4D and video control. Physics-IQ Verified corrects 57.6% of its samples (Assumed). This changes the model ranking. The source gives Kendall's tau, a score of how closely two rankings agree, as 0.46 (Assumed). WorldMark holds 500 standard cases across 10 models (Assumed). It measures reaction delay, whether a command moves the scene only in the asked direction, and memory of the scene.
  - *Research labs:* Labs still advertise video simulators mainly with hand-picked demo clips and picture-quality leaderboards. Their internal safety and robot teams choose a base model in a different way. They test whether a robot finishes real tasks with the simulator in the loop. They also use their own recordings of controlled physical experiments.
  - *Companies:* A closed-loop test is one where the car or robot acts and the simulator responds to each action. Self-driving and robot teams cannot use a simulator for safety approval because its pictures look good. One object that jumps to a new spot breaks a closed-loop test. So does a slow reaction when a command changes.
  - *The gap between them:* Picture-quality scores are a weak stand-in for real simulator skill. Models can learn to score well on them without obeying physics. Physical tests that are standard, fitted to each model's commands and checked by people cost a lot. They are slow to build. They struggle to keep up with models that each take commands in a different form.
- **Disproof Test:** how to prove it wrong. Take the models that rank highest on picture-quality leaderboards. Check their ranks on controlled real physics tests, on command accuracy, and on robot task success in the loop. If the same models come out on top everywhere, without special physics tests, the gap is smaller than claimed.
- **Source file and its SHA-256 fingerprint:** `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803` (`frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt`)

<!-- Speaker Notes: Physics Adherence, Control-Systems Probing & Counterfactual Evaluation. Most video tests grade looks, not physics. A model can score top marks while a rolling ball shrinks or a hidden chair vanishes. New tests send the same steering command to every model. They time how fast the scene reacts, check whether shapes keep their size, and test memory when the camera returns to a room. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: 7e12f9cb3e2ff54c (claims_allowed: false). -->

---

# Subtopic 2 of 3: Exact-Likelihood Normalizing Flows as Probabilistic World Models
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **What this is:** A normalizing flow is a type of model that links each scene to simple random noise by a two-way map. Every step of the map can run backwards. So the model can draw possible futures and also give an exact score for how likely any given future is.
- **Why It Is a Problem:** Most video models can draw a sharp next frame. They cannot easily score how likely a given future state is. A planner is the part of a system that picks the next actions. Without that score, a planner can chase made-up states that look neat but could never happen.
- **When This Answer Flips:** Exact scoring stops helping if the two-way layers are too stiff to show sudden jumps at contact. It also stops helping if they run too slowly for a fast real-time control loop.
- **What teams change:** Likelihood here means how probable the model finds a state. Older models either estimated it with a lower bound, as VAEs do, or gave up exact scores, as diffusion models and GANs do. Transformer normalizing-flow world models stack two-way blocks that are built to be cheap to reverse. They also shape their internal space using how actions change states. So every continuous state maps back to simple noise with an exact probability.
- **Why the Mechanism Works:** Because the map runs both ways exactly, one model does two jobs in one pass. It draws sharp futures and keeps separate branches apart. Branches are different possible outcomes, such as a ball rolling left or right. It also computes the exact likelihood of any proposed next state. A low score flags a made-up state outside what the model learned. Separate branches are not averaged into one blurry middle.
- **The limit underneath (Information Limit):** Planning under uncertainty needs to know how much information supports a predicted branch. Without it, the planner cannot tell a supported prediction from a made-up state the data never backed.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Recent Transformer normalizing flows bring back exact likelihood for continuous data. The source names TARFlow, STARFlow, STARFlow-V and STARFlow2. Their blocks make the needed volume change cheap to compute, and they add a noise-and-clean-up step called Tweedie denoising. Normalizing Flow World Models (NFWM) shape the internal space using how actions change states. The source reports this lifts success on a robot pushing task, Push-T, from 34% to 86% (Assumed: the source reports it, not checked here). It also reports an exact 6-step collision readout of 0.97, against 0.05–0.07 (Assumed), on tasks with branching outcomes.
  - *Research labs:* Most leading labs use diffusion or flow matching to make video. Diffusion builds a sample from random noise step by step. Some research groups are testing large Transformer flows instead. The source reports an image quality score, FID, of 2.40 for STARFlow (Assumed: the source reports it, not checked here). It reports VBench video scores of 78.67/79.70 for STARFlow-V (Assumed). The reason is that two-way maps give exact likelihoods. They also flag unusual states at no extra cost.
  - *Companies:* Robot and safety-critical planning teams need honest uncertainty. They need to know when an imagined state is impossible or unlike anything in the training data. Normalizing flows are still hard to adopt. The two-way blocks cost extra computing, and the tools are less mature than the tools for diffusion models.
  - *The gap between them:* Diffusion and flow-matching world models make sharp samples. They cannot cheaply give the exact likelihood of a state, which uncertainty-aware planning needs. Transformer normalizing flows give exact likelihoods with competitive picture quality. They are still early in large 3D and robot use.
- **Disproof Test:** how to prove it wrong. Take a normalizing-flow world model and a diffusion world model with the same count of stored model numbers. Test which one detects unusual step-by-step failures and scores branching outcomes more often correctly. If the flow model cannot win, exact likelihood gives no planning advantage.
- **Source file and its SHA-256 fingerprint:** `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json`)

<!-- Speaker Notes: Exact-Likelihood Normalizing Flows as Probabilistic World Models. Most video models draw a sharp next frame but cannot score how likely a future is. A planner can then chase states that could never happen. A two-way flow model can run every step in reverse. So it can draw separate possible futures and also compute an exact likelihood for any planned state. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 717427433a29a52c (claims_allowed: false). -->

---

# Subtopic 3 of 3: World Foundation Model Data Flywheels, Video Curation & Compute Walls
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** A world foundation model is one large shared video simulator trained on a huge set of video clips. Robot and driving teams adapt it to their own machines. This saves each team from training its own simulator from nothing.
- **Why It Is a Problem:** Training a strong video simulator from nothing needs a large computing budget. It also needs hundreds of millions of carefully filtered clips. Few robot teams can pay that alone. So teams are moving to shared base models.
- **When This Answer Flips:** Action logs record which command a machine received at each moment. A shared video base model stops improving when the task depends on exact touch forces or rare machine quirks. It also stops improving when the task needs action logs, which plain video clips never show.
- **What teams change:** Each robot or driving team used to train its own simulator on small in-house logs, and the result broke easily. Now platforms filter hundreds of millions of video clips into one shared pretrained model. It comes in sizes from 2B to 14B stored numbers (Assumed: the source reports it, not checked here). They pair it with a compressed transfer model that is 3.5x smaller (Assumed). It turns simulated scenes into realistic ones. Teams then use reinforcement learning, which updates a model from rewards for good outcomes.
- **Why the Mechanism Works:** Filtering the video and pretraining once spreads the large computing cost across many later uses. Each team then pays only for its own short extra training. The smaller transfer models move less data in and out of memory for each frame. So making practice data and testing robot control programs takes less clock time.
- **The limit underneath (Waiting or Movement Limit):** Video world models wait on two things. Filtering raw video costs a lot, and web video with cuts and camera shake wastes training work. Large untrimmed models must also move many stored numbers through memory for each frame. That data movement stalls real-time simulation loops.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Scaling and systems studies show scraped web video lacks four things a physical world model needs. It lacks the action taken, what-if variations, informative physical contact and checked true measurements. Attention is the step where a model compares each part of its input with every other part. Over long videos, its computing cost grows with the square of the video length. The saved prompt memory also runs into the limit on how fast data moves.
  - *Research labs:* NVIDIA's Cosmos platform is the main example in the source. Cosmos-Predict1 was followed by Cosmos-Predict2.5, in 2B and 14B sizes (Assumed: the source reports it, not checked here). It was trained on 200M filtered video clips (Assumed), with reinforcement-learning training afterwards. Cosmos-Reason1 ties it to physical facts. Cosmos-Transfer2.5 is 3.5x smaller (Assumed). It turns simulated scenes into realistic ones, or one real scene into another. The weights are open, so anyone can download and adapt them.
  - *Companies:* Robot and self-driving startups cannot afford to pretrain a 14B video world model alone (Assumed: the source reports it, not checked here). It would need 200M training clips (Assumed). So the market is splitting in two. Large cloud and chip companies release open base models. Smaller teams add their own extra training and compressed transfer models that fit their speed and chip budgets.
  - *The gap between them:* Large filtered video sets and open base models make realistic simulation cheaper to start. But raw video volume alone stops helping at a hard limit. Teams also need logs that line up actions with video, 3D shape data, and model designs that fit in limited memory.
- **Disproof Test:** how to prove it wrong. Train small simulators only on in-house robot or driving logs. Compare them with a world foundation model pretrained on 200M clips (Assumed: the source reports it, not checked here). If the small ones generalize to new physical scenes and make useful practice data at lower total computing cost, general pretraining is not paying off.
- **Source file and its SHA-256 fingerprint:** `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe` (`frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt`)

<!-- Speaker Notes: World Foundation Model Data Flywheels, Video Curation & Compute Walls. Training a strong video simulator from nothing needs a huge computing budget and hundreds of millions of filtered clips. Raw web video has quick scene cuts and shaky zooms that teach wrong physics. So a strict filter must clean it first. Labs release one shared base model and smaller fast transfer tools. Each team adapts the base to its own robots and keeps the simulator fast. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: a4be98c9b07a80f0 (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 3 subtopics in `world_model_evaluation_and_economics` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `22bdcbe6939f3132248f463f`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt` (fingerprint starts `7e12f9cb3e2ff54c`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json` (fingerprint starts `717427433a29a52c`)
  - `frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt` (fingerprint starts `a4be98c9b07a80f0`)
- **The longer write-up of this topic:** `docs/whitepapers/world_model_evaluation_and_economics.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
