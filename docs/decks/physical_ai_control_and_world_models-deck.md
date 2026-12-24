---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Physical AI, Control & World Models
## A plain-words slide deck on one frontier topic (`physical_ai_control_and_world_models`)

This deck explains how robots, self-driving cars and 3D simulators predict the physical world before they move. It is for anyone who must judge whether such a system is safe to trust, with or without a technical background. You will learn how each method works, where it breaks, and which test would show that it breaks.

- **Subtopics in this deck:** 8 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Waiting or Movement Limit (`waiting_or_movement`): 1
  - Feedback or Delay Limit (`feedback_or_delay`): 3
  - Incentive or Proxy Gap (`incentive_or_proxy_gap`): 1
  - Sample Support Limit (`sample_support`): 2
- **How far each subtopic has come (Measured):**
  - `bottlenecked`, stopped by a hard physical, data or checking limit: 1
  - `deploying`, in use in real company systems: 1
  - `emerging`, an active research area with open failures: 3
  - `inflecting`, moving from lab tests into early real use: 3
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Physical AI, Control & World Models. It holds 8 subtopics (Measured). They draw on 4 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Physical AI, Control & World Models

### Plain-English Topic Primer (Zero Background Needed)

A robot arm, a self-driving car or a 3D simulator must predict what happens next before it chooses a motor command. This topic studies how programs learn these physics predictors. It also studies how they turn predictions into step-by-step movement plans. Small prediction errors matter more here than in a text chat. One slightly wrong move puts the robot in a new physical state it never practised. Safe control needs fast plan updates and limits on contact force. It also needs short predictions when uncertainty grows.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Receding-Horizon Control with Learned World Models | `deploying` | Feedback or Delay Limit (`feedback_or_delay`) |
| 2 | Generative Diffusion for Multimodal Robot & Media Control | `inflecting` | Information Limit (`information`) |
| 3 | Compounding Error & Distribution Shift in Imitation Learning | `bottlenecked` | Sample Support Limit (`sample_support`) |
| 4 | Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models | `inflecting` | Incentive or Proxy Gap (`incentive_or_proxy_gap`) |
| 5 | Autoregressive Video World Models: Self Forcing & Fast Flow Sampling | `inflecting` | Feedback or Delay Limit (`feedback_or_delay`) |
| 6 | 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs) | `emerging` | Waiting or Movement Limit (`waiting_or_movement`) |
| 7 | Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat) | `emerging` | Feedback or Delay Limit (`feedback_or_delay`) |
| 8 | Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT) | `emerging` | Sample Support Limit (`sample_support`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`stanford-aa203-optimal-learning-control-concepts-research`, `stanford-course-concepts-research`, `upenn-cis6280-world-models-concepts-research`, `frontier-signal-atlas`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 8 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (3 terms)

| Word or term | What it means |
| --- | --- |
| `kv cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `autoregressive` | Generating an answer one piece at a time, where each new piece depends on every piece already written. |
| `decode` | The second serving stage that writes one output word-piece at a time, spending most of its time reading stored weights from memory. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 8: Receding-Horizon Control with Learned World Models
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `stanford-aa203-optimal-learning-control-concepts-research` | `claims_allowed: false`

- **What this is:** Receding-horizon control, also called model predictive control, is a way to steer a machine. The controller plans a few steps ahead, takes only the first step, then plans again from where it landed. Here the predictions come from a learned world model: a program trained on data to predict the next physical state.
- **Why It Is a Problem:** A robot must react to surprises in real time. It cannot solve every possible situation in advance, because there are far too many.
- **When This Answer Flips:** The loop breaks if solving one short plan takes longer than the time before the machine drifts out of its safety margin. It also breaks if the predictor misjudges where the next step lands.
- **What teams change:** One old way computes a full rule for every possible state in advance. Another commits blindly to one long plan. Now the controller measures the live state and solves a short plan over the next few steps. That plan must respect every limit on the state and the motors. The controller applies only the first action, throws the rest away, and plans again from the new measurement.
- **Why the Mechanism Works:** Each new plan starts from the freshly measured state. So real-world feedback enters at every tick of the control clock. The controller never has to solve for every possible state at once, a cost that grows exponentially. Each plan must also end in a terminal set. A terminal set is a safe zone from which another legal move always exists.
- **The limit underneath (Feedback or Delay Limit):** Physical machines face pushes from outside, delays in their sensors and tight limits on their motors. Frequent replanning limits how far reality can drift between corrections. Without it, the safety margin can run out before the next correction.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Control theory defines model predictive control as repeated short open-loop plans. Open-loop means a plan does not react to new measurements while it runs. Terminal costs and safe sets guarantee that a next legal plan always exists and that the machine stays stable. Another tool, the backward reachable tube, scores the worst safety margin along a whole path, not only at its end.
  - *Research labs:* Robotics and self-driving research labs replace hand-written physics equations inside the planner with learned neural world models. They also use approximate reachability filters: fast checks of which states could lead to danger. The goal is to keep replanning fast when the state has many variables. Exact grid solvers fail in that setting.
  - *Companies:* Chemical plants, factory robot arms, drones and self-driving car systems use receding-horizon controllers. The reason is that limits on the state and the motors can be enforced directly. Yet teams still wrap learned predictors inside cautious backup controllers. The backup takes over whenever solver time or prediction error jumps.
  - *The gap between them:* Exact reachability grids stall past about five or six state variables. Learned world models break the exact assumptions that guarantee a next legal plan exists. So fast planning with many variables and hard safety proofs do not yet meet.
- **Disproof Test:** how to prove it wrong. Double the replanning rate and tighten the terminal safe zone. If the controller with a learned model still hits impossible plans or crosses safety limits, feedback delay is not the main failure. The main failure is then a wrong model, or pushes from outside that the model never saw.
- **Source file and its SHA-256 fingerprint:** `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd` (`stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/11.md`)

<!-- Speaker Notes: Receding-Horizon Control with Learned World Models. Look a few steps ahead from where the machine is now. Pick a short plan that respects every physical limit. Take only the first step and drop the rest. Measure where the machine landed, because wind or slip causes drift. Then make a fresh plan from that real spot. Each short plan must end in a safe zone where another legal step always exists. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 2dfd4cf2bd140695 (claims_allowed: false). -->

---

# Subtopic 2 of 8: Generative Diffusion for Multimodal Robot & Media Control
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `stanford-course-concepts-research` | `claims_allowed: false`

- **What this is:** A diffusion model is a program that makes new pictures or robot movements by removing noise step by step. It starts from pure random static. At each step it guesses which noise to remove, until a clean result is left.
- **Why It Is a Problem:** Many tasks have several good answers. A model that predicts one averaged answer blends good choices into a bad one. Pictures made this way also come out blurry.
- **When This Answer Flips:** Hundreds of small steps can be too slow for a live task. Then the model must switch to a fixed rule, with no added noise, that skips most steps. That rule must still keep the sharp detail.
- **What teams change:** Old models predicted one clean picture, or one averaged robot action, in a single pass. Now, during training, the model adds known amounts of random noise to clean examples. It learns to guess the added noise at every noise level. To make something new, it starts from static and removes the guessed noise step by step.
- **Why the Mechanism Works:** A hard problem, making a whole detailed output at once, is split into many small noise-removal steps. Each step becomes a simple guessing task with a clear right answer. This avoids a direct calculation over all possible outputs, which cannot be done. Different random starts keep distinct good answers apart instead of blending them.
- **The limit underneath (Information Limit):** Real pictures and recorded human demonstrations have many separate peaks of likely answers. No simple formula describes them. Removing noise gradually recovers the fine detail in the training data. It does not force one average answer.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The theory of generative models shows a key shortcut. Clean samples are corrupted by scheduled Gaussian noise, which is random noise with a bell-shaped spread. Then any noise level can be reached in one jump. This turns a hard probability calculation into a plain task: guess the noise. It also allows fixed samplers that skip steps, such as DDIM.
  - *Research labs:* Vision and robotics labs extend step-by-step noise removal from pictures to short chunks of robot actions. They also use a related method called flow matching. A policy is the rule that maps what a robot sees to what it does. One such policy can then hold human demonstrations with several good options. It does not collapse onto an unsafe average. Fixed solvers cut the number of passes needed.
  - *Companies:* Media studios use sped-up diffusion models in production. Robotics teams test diffusion policies that turn camera views into two-arm movements in work cells. Each decision takes several steps, so they predict a short chunk of actions at a time. That spreads the waiting time over several moves.
  - *The gap between them:* Step-by-step noise removal keeps several good answers apart, which a single-pass prediction destroys. But every extra pass adds real waiting time. Step skipping and action chunks shrink the wait. The cost is slower reaction when the scene changes in the middle of a chunk.
- **Disproof Test:** how to prove it wrong. Run a fixed sampler with only a few steps. Check whether it blends distinct good answers into blurry mixes. Check whether it still falls short of the full step chain as its step budget grows. Either result shows that the training noise schedule or the guiding input lacks the information to separate the answers.
- **Source file and its SHA-256 fingerprint:** `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084` (`stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md`)

<!-- Speaker Notes: Generative Diffusion for Multimodal Robot & Media Control. Take clean examples and spoil them with known amounts of noise. Train a model to look at a noisy example and guess the exact noise that was added. To make something new, start from pure static and remove the guessed noise step by step. Different random starts lead to different sharp results, not one blurry blend. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: 7cf681d006e9026c (claims_allowed: false). -->

---

# Subtopic 3 of 8: Compounding Error & Distribution Shift in Imitation Learning
**How far it has come:** `bottlenecked` (stopped by a hard physical, data or checking limit) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `stanford-aa203-optimal-learning-control-concepts-research` | `claims_allowed: false`

- **What this is:** Imitation learning trains a robot to copy recorded expert actions. Behaviour cloning is its plainest form: fit the robot's actions to the expert's, example by example. This subtopic is about why small copying errors grow over a run.
- **Why It Is a Problem:** A robot can copy an expert almost perfectly on recorded examples. Left on its own, it still drifts off course and crashes.
- **When This Answer Flips:** Sometimes a task has two equally good paths around an obstacle. Then recovery examples alone are not enough. The model must also stop averaging left and right into a straight-ahead crash.
- **What teams change:** Teams used to train only on flawless expert runs, with a single squared-error fit. Now they collect correct actions for states the robot itself reaches. One method is DAgger, where an expert labels the robot's own drifted states. Another shifts cameras off centre to show off-path views. Teams also switch to action models that can hold several good options.
- **Why the Mechanism Works:** Labels on the robot's own drifted paths put recovery actions into the training data. Small slips then get steered back to familiar states. They no longer grow into states the robot has never seen.
- **The limit underneath (Sample Support Limit):** A robot cannot learn to recover from off-track states that never appear in the demonstrations. Without examples near the edges of the expert path, errors grow with the square of the run length.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Imitation-learning theory proves that plain behaviour cloning breaks a key assumption: that each training example is independent. Each small action error moves the next state away from where the expert went. So total error grows with the square of the run length. Interactive correction, such as DAgger, fixes this with recovery data from the robot's own runs.
  - *Research labs:* Robot-learning labs combine several tools. They use generative policies that hold several options and predict short chunks of actions. Humans step in at chosen moments to correct the robot. Labs also add off-centre camera views and relabel past runs with new goals. Together these fill in recovery states without crashing costly hardware.
  - *Companies:* Warehouse and self-driving fleets hit a stubborn problem with rare failures. More flawless remote-control runs by humans barely reduce rare drift failures. So fleets invest heavily in logging the moments when a human takes over. They also run corrective shadow tests, where new software runs silently next to the real controller.
  - *The gap between them:* More flawless demonstrations only add examples where the robot already succeeds. Closing the gap needs planned coverage of off-track recovery states. Gathering those in the physical world at scale stays costly and dangerous.
- **Disproof Test:** how to prove it wrong. Compare two ways to add data. One adds more flawless expert runs. The other adds human corrections at the robot's own drifted states. If both cut long-run drift failures equally fast, missing coverage of off-path states is not the main limit.
- **Source file and its SHA-256 fingerprint:** `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b` (`stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md`)

<!-- Speaker Notes: Compounding Error & Distribution Shift in Imitation Learning. Expert recordings stay on the centre of the path. On its own, the robot makes a tiny slip toward the edge. The expert never went there, so the robot has never seen how to recover. Each slip leads to a bigger drift on the next step. Training on recovery from off-path spots closes this gap. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: 2674bf29e29aadcb (claims_allowed: false). -->

---

# Subtopic 4 of 8: Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Incentive or Proxy Gap (`incentive_or_proxy_gap`) | **Course source:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **What this is:** A world model predicts what a robot will see after an action. A pixel world model predicts every dot of the next camera frame. A joint-embedding predictor, or JEPA, predicts a short summary of the next scene instead.
- **Why It Is a Problem:** Trying to predict every tiny pixel of a video often makes a robot worse at planning its next move. Most pixels show shadows, glare and background motion that the robot's move cannot change.
- **When This Answer Flips:** This advantage flips if the summary drops a small detail that matters. Examples are a thin wire, or a slight tilt before a cup tips over.
- **What teams change:** Old world models turned every predicted future frame back into raw pixels. Now an encoder turns both the current and the future view into a compact summary made of numbers. The model predicts the future summary directly. A slowly updated copy of the encoder, or an extra spread rule, stops the summary from becoming a constant.
- **Why the Mechanism Works:** Predicting summaries drops surface noise that cannot be predicted, such as moving shadows or leaves. So the model spends its effort on object motion and contact. Those are the things that decide whether the task succeeds.
- **The limit underneath (Incentive or Proxy Gap):** Rebuilding pixels is a poor stand-in score for control. Almost all of the error weight goes to background changes that do not matter. The small areas where the hand touches objects get almost none.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Theory shows that pixel squared error weights busy background far above small contact changes. The source reports up to roughly 90x in tasks where a robot handles objects (Assumed: the source reports it, not checked here). This motivates JEPA models with explicit rules that stop collapse. Collapse means every scene maps to the same summary. Such rules include EMA teachers, VICReg and SIGReg.
  - *Research labs:* Labs are split. Some build video simulators that generate pixels. Others build compact summary predictors such as V-JEPA 2, DINO-WM and LeWorldModel. These show that planning with actions inside a summary space avoids spending effort on leaves, shadows and flickering texture.
  - *Companies:* Robotics teams prefer compact summary predictors for fast replanning on small onboard computers. They still need pixel or 3D renderers in some cases. Human operators may need to inspect the imagined trials. They may also need to check fine object contact by eye.
  - *The gap between them:* Summary prediction removes the mismatch of the pixel score. But it adds its own risks: collapse, and planners that exploit flaws in the summary. An unchecked summary can hide a fatal contact event behind a smooth list of numbers.
- **Disproof Test:** how to prove it wrong. Add busy random background textures to the scenes. Compare a summary planner with a pixel planner of equal size. If both success rates drop by the same amount, the summary planner's training goal is not filtering out the useless pixel changes.
- **Source file and its SHA-256 fingerprint:** `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json`)

<!-- Speaker Notes: Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models. A camera frame holds shadows, glare and background motion that the robot's move cannot change. A planner that predicts every dot spends its effort on that noise. Predicting a short summary of the scene avoids this. The risk is that the model maps every scene to the same blank summary, so every guess matches. Extra rules block that shortcut while keeping the summary small. Name the Incentive or Proxy Gap (incentive_or_proxy_gap) and read the test that could prove it wrong before the next slide. Source fingerprint: c16a72202c9bc232 (claims_allowed: false). -->

---

# Subtopic 5 of 8: Autoregressive Video World Models: Self Forcing & Fast Flow Sampling
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **What this is:** An autoregressive video world model makes a video one frame at a time. Each new frame is built from the frames it made before. A user or a robot can steer it live with actions.
- **Why It Is a Problem:** Such video simulators can look sharp for one second. When steered live, they often break down into blurry noise.
- **When This Answer Flips:** Even a fast model that corrects its own visual drift still fails without memory. It cannot keep track of objects that left the screen several seconds earlier.
- **What teams change:** Old video generators trained only on clean, real past frames. They then ran fifty noise-removal steps for each frame (Assumed: the source reports it, not checked here). Interactive world models now train on frames they generated themselves. This method is called Self Forcing, or Self-Forcing++. They also compress many-step generation into a few steps, with few-step flow maps or distribution-matched generators.
- **Why the Mechanism Works:** During training the model sees its own imperfect past frames. So it learns to correct small drift before errors pile up. Collapsing dozens of refinement steps into a handful of direct jumps cuts the time per frame. That makes it fast enough to respond to live actions.
- **The limit underneath (Feedback or Delay Limit):** Live control cannot wait seconds for each frame. Any small error left uncorrected builds up over the frames that follow. In the end the imagined world breaks apart into visual errors.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Formal analysis finds two linked problems. The first is exposure bias. Training on clean real frames, called teacher forcing, leaves the model unready for its own errors. The second is the waiting time of many-step sampling. Answers include Diffusion Forcing, Self Forcing, Causal Forcing and MeanFlow. Another is distribution-matching distillation (DMD, Drifting), which trains a fast model to copy a slow one.
  - *Research labs:* Interactive video world models such as Genie, GAIA-4 and Self-Forcing++ combine several parts. They generate chunks in time order and keep a store of past work, the KV cache. They use few-step flow maps. They also train on their own rolling trials. So the generated world responds to user or robot actions in real time over long runs.
  - *Companies:* Simulation and gaming studios want each interactive frame in under 100 ms (Assumed: the source reports it, not checked here). They want the picture to stay coherent for minutes. Yet production trials still lose fine physics, memory of objects and rare cases. This happens once a trial runs longer than the training runs.
  - *The gap between them:* Self Forcing and few-step distillation shrink the gap between training and live use. They cut sampling time by an order of magnitude (Assumed: the source reports it, not checked here). But the teacher model still caps physical accuracy. The fast model only learns the short-range physics the teacher captured.
- **Disproof Test:** how to prove it wrong. Train one video model with Self Forcing and few-step distillation. Train a same-size model with teacher forcing. If both drift into unrecognisable frames at the same step, exposure bias was not the main cause of collapse.
- **Source file and its SHA-256 fingerprint:** `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json`)

<!-- Speaker Notes: Autoregressive Video World Models: Self Forcing & Fast Flow Sampling. Most video models practise by guessing the next frame from a clean real past frame. When steered live, each new frame must build on the model's own slightly flawed last frame. Small mistakes pile up into runaway drift, because the model never practised recovering. Training on its own live trials teaches it to catch drift early. Cutting many slow refinement steps down to a few also removes the long wait between actions. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: 3ef669d21f11f8c5 (claims_allowed: false). -->

---

# Subtopic 6 of 8: 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs)
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **What this is:** A World-Action Model, or WAM, is one robot model trained on two jobs at once. It predicts how the scene will change, in video or in 3D, and it chooses motor actions. 4D here means 3D space plus time.
- **Why It Is a Problem:** Robot action recordings are scarce, while videos of moving objects are plentiful. A robot should learn physics from video. But it must not become too slow to catch a slipping object.
- **When This Answer Flips:** Direct fast reaction is not enough when a task needs looking several steps ahead, such as going around obstacles. Then slow planning, or a light 3D map, must step back in.
- **What teams change:** One old way trains a robot policy only on scarce action labels from remote control. Such a model is called a Vision-Language-Action model, or VLA. Another old way waits for a slow video simulator to predict every future frame before moving. World-Action Models train future prediction and action choice together. During live work they skip the video generation, or run it alongside the actions.
- **Why the Mechanism Works:** Training to predict the future forces the shared core of the model to learn object motion and contact shapes from broad video. At run time the model outputs actions directly, or overlaps them with prediction. This removes hundreds of milliseconds of waiting that would stall the control loop.
- **The limit underneath (Waiting or Movement Limit):** Physical robots run on strict control clocks measured in milliseconds. A heavy simulator that renders future frames before every joint command adds delay. That delay turns small contact slips into dropped objects or crashes.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* Research on spatial world models separates explicit 3D and 4D physical state from flat 2D images. Explicit state can be point maps, tracked points as in PointWorld, or 3D Gaussian splats. Gaussian splats are many small soft blobs of colour that together form a scene. Robotics research also separates VLA policies from WAMs. Fast-WAM acts directly in 190 ms (Assumed: the source reports it, not checked here). Predicting video first and then acting takes 810 ms (Assumed).
  - *Research labs:* Labs are moving toward joint WAMs such as DreamZero, UWM, DreamDojo, Fast-WAM and LingBot-VA. They also build native 3D scene generators, such as World Labs Marble and PointWorld. Robots then learn physics from plentiful video. They still send actions in a closed loop at 7 Hz or faster (Assumed: the source reports it, not checked here). That means seven or more updates per second.
  - *Companies:* Warehouse and object-handling teams hit a hard limit when predicting video over several steps adds hundreds of milliseconds of control delay. This pushes production systems toward joint world-action training. At run time they decode actions directly, or overlap them with prediction.
  - *The gap between them:* Joint training carries rich physical knowledge over from unlabelled video. But predicting full high-resolution future frames inside the live loop breaks the time budget. It only fits if that prediction is split off, overlapped, or reduced to light 3D point motion.
- **Disproof Test:** how to prove it wrong. Test a WAM that skips video prediction at test time against a plain action-only VLA on new objects. If both reach the same success rate, the physical gain is lost. Next, test fast catches. Predicting video first takes 810 ms (Assumed: the source reports it, not checked here), and direct control takes 190 ms (Assumed). If the slower path catches more, the idea also fails.
- **Source file and its SHA-256 fingerprint:** `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json`)

<!-- Speaker Notes: 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs). Robot action logs are scarce, while videos of moving objects are plentiful. A robot can learn to predict how a scene changes while it learns to move. That shared practice teaches weight, shape and push. But predicting a full future video before every small hand move makes the robot react too late. So the shared practice stays in training, and the hand reacts directly during live work. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 1e317a6eae024332 (claims_allowed: false). -->

---

# Subtopic 7 of 8: Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat)
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Feedback or Delay Limit (`feedback_or_delay`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** ReCoSplat is a method that builds a 3D map from a live camera stream, frame by frame. It stores the scene as 3D Gaussians: many small soft blobs of colour placed in space. It checks its map against each new camera picture and keeps its memory small.
- **Why It Is a Problem:** A live camera must build a sharp 3D map over hundreds of frames. Two things go wrong. Small errors in the camera's estimated position add up into drift. Saving every past frame detail fills memory and slows the system.
- **When This Answer Flips:** The check fails if the camera jumps to an unseen room with no overlap. It also fails if the current map is too blurry to compare.
- **What teams change:** Older one-pass methods predicted the 3D blobs without any check. They also kept the full history of past frames, called the KV cache. ReCoSplat instead runs a loop in time order. It draws the current map from the camera's estimated position. It compares that drawing with the new picture. It also cuts the saved history by more than 90% (Assumed: the source reports it, not checked here).
- **Why the Mechanism Works:** Comparing the drawn map with each new frame gives an instant error signal. This fixes position errors before they build up across chunks of frames. The memory cut has two parts. Early network layers keep only a short history. Later, only chosen chunks of history are kept. Peak memory stays below 12 GiB at 600 views (Assumed: the source reports it, not checked here). The method without these steps passes 48 GB by 256 views (Assumed).
- **The limit underneath (Feedback or Delay Limit):** Without a draw-and-compare check on each chunk, position and shape errors grow unchecked over long streams. Without cutting saved memory by more than 90% (Assumed: the source reports it, not checked here), memory and delay stall live frame rates.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The ReCoSplat paper (`arXiv:2603.09968`, 2026) sets out live 3D Gaussian splatting from image streams. The camera positions may be known or unknown. The method draws the stored scene from the estimated position and compares it with each new picture. This fixes a mismatch in camera positions between training and live use.
  - *Research labs:* The source reports results on one RTX 6000 Ada graphics card at 224x224 image size (Assumed: the source reports it, not checked here). It runs at 45.1 frames per second on average across 256 views (Assumed). It still runs at 41.1 frames per second at the end of those views (Assumed). Peak memory averages under 12 GiB at 600 views (Assumed). PSNR is an image-quality score in decibels. On DL3DV streams without camera data, PSNR falls from 22.097 dB at 32 views to 20.220 dB at 256 views (Assumed). The baseline with full saved memory scores 21.705 dB and 19.819 dB at those points (Assumed). AnySplat needs more than 48 GB at 256 views (Assumed).
  - *Companies:* Robotics, AR/VR and 3D-mapping teams run live 3D capture on a single graphics card. AR/VR means headsets that add to or replace what the wearer sees. These teams face two hard limits at once. The saved history grows without bound and passes 48 GB memory budgets on long streams (Assumed: the source reports it, not checked here). Position drift also smears maps made without known camera positions. They need fixed-memory map updates above 40 frames per second (Assumed).
  - *The gap between them:* Demos of one-pass 3D mapping often rely on short view windows, slow offline clean-up, or full saved history. Long streams without camera positions still lose quality step by step. ReCoSplat drops from 22.097 dB at 32 views to 20.220 dB at 256 views, at 224x224 (Assumed: the source reports it, not checked here). Such streams need an explicit draw-and-compare check and strong trimming of saved history inside the live loop.
- **Disproof Test:** how to prove it wrong. Remove the draw-and-compare step but keep the same memory cut. Test DL3DV streams from 32 to 256 views (Assumed: the source reports it, not checked here). If PSNR does not drop, the check is not what fixes drift. The same holds if PSNR falls below the uncut-memory baseline beyond 600 views (Assumed).
- **Source file and its SHA-256 fingerprint:** `ea1d914d31c4a0cf96e242ea0e0399e2fa330815840c04f6d9fb3d43eac7fa8f` (`frontier-signal-atlas` -> `sources/recosplat-arXiv-2603.09968.md`)

<!-- Speaker Notes: Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat). When a camera moves through a room, small errors in its estimated position add up into drift. Saving every past frame detail also fills memory and slows the system. Instead, the system draws a quick view from its current 3D map and checks it against the new picture. Spotting the mismatch at once fixes drift before the next step. The live map already holds the scene, so most old short-term notes can be dropped. Name the Feedback or Delay Limit (feedback_or_delay) and read the test that could prove it wrong before the next slide. Source fingerprint: ea1d914d31c4a0cf (claims_allowed: false). -->

---

# Subtopic 8 of 8: Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT)
**How far it has come:** `emerging` (an active research area with open failures) | **Fundamental limit:** Sample Support Limit (`sample_support`) | **Course source:** `frontier-signal-atlas` | `claims_allowed: false`

- **What this is:** DriveMoT is a driving World Action Model: it predicts future road video and the car's own path together. During training only, a side network checks its internal picture of the future road. This side network is called a plug-in visual expert. It is removed when the car drives, so it adds no delay.
- **Why It Is a Problem:** A driving planner trained only on human driving logs runs out of labelled examples fast. Raw road video holds far more scenes. But predicting bare pixels does not teach which shapes and distances matter for a safe path. Adding a teacher network while driving would slow the car down.
- **When This Answer Flips:** This shortcut fails if the training-time teacher misses rare road hazards. It also fails if test scenes differ widely from the training video.
- **What teams change:** DriveMoT is built on a Mixture-of-Transformers (MoT) design. A transformer is the standard type of neural network behind today's large AI models. The model removes noise from future video codes and from the car's future path together. The added visual expert pulls the model's future planning codes toward a frozen teacher. The teacher is DINOv3, an image-feature model, or a model that measures depth. The expert is removed when driving, because the core model never reads it.
- **Why the Mechanism Works:** Checking planning codes against frozen DINOv3 features or measured depth puts shape and object knowledge into the core model's weights. NAVSIM navhard is a hard driving test, and EPDMS is its driving-quality score. The source reports that 1,000 extra hours of unlabelled video raised EPDMS from 41.0 to 43.9 (Assumed: the source reports it, not checked here). That is a gain of 7.1% (Assumed). Planning time while driving stays the same, because the expert is left out.
- **The limit underneath (Sample Support Limit):** Labelled examples of the car's own path cost a lot to collect. They cover only a narrow slice of road scenes. Training-only teacher checks turn raw unlabelled video into structured plans for the future. They add no computing cost while the car drives.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* The DriveMoT paper (`arXiv:2612.12541`, December 2026) pairs a MoT driving World Action Model with a training-only visual expert. The model removes noise from future video codes and the car's path together. A frozen teacher, either DINOv3 features or measured depth, guides the expert. The core model never reads the expert.
  - *Research labs:* On the NAVSIM navhard test, DriveMoT-DINO reaches an EPDMS score of 41.0 (Assumed: the source reports it, not checked here). That is 7.6% above the strongest driving WAM it was compared with (Assumed). Adding 1,000 hours of driving video without human labels raises the score by 7.1% to 43.9 (Assumed). The expert is left out while driving, so planning delay does not grow. The work also tests planning on nuScenes without extra training. It tests closed-loop driving in HUGSIM, and steady results on damaged images.
  - *Companies:* Self-driving teams have few labelled path logs and strict time budgets for planning on board. This creates a design choice. One option is training-only guidance, as in DriveMoT, which drops the expert when driving. The other is a live geometry check while driving, as in ReCoSplat. ReCoSplat spends computing power on every frame to correct drift.
  - *The gap between them:* Training-only experts store meaning and depth knowledge in the weights at no cost while driving. They also grow with unlabelled video. But once the expert is dropped, no live outside check of geometry remains. Live loops such as ReCoSplat keep one. So DriveMoT has no live check when driving meets large shifts in conditions or new kinds of image damage.
- **Disproof Test:** how to prove it wrong. Remove the training-only visual expert. Keep the same MoT core and the 1,000 extra hours of unlabelled video (Assumed: the source reports it, not checked here). If the navhard EPDMS score still rises from 41.0 to 43.9 (Assumed), the expert is not the active cause. The idea also fails if planning on nuScenes and in HUGSIM breaks on damaged images without a live geometry checker such as ReCoSplat.
- **Source file and its SHA-256 fingerprint:** `d2d2b278c03c4cbeed21575e42f2ddc61412e1179249f043b6c7a53dfd4a46bb` (`frontier-signal-atlas` -> `sources/drivemot-arXiv-2612.12541.md`)

<!-- Speaker Notes: Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT). A planner trained only on human driving logs runs out of labelled examples fast. Raw road video gives far more scenes. But predicting bare pixels does not teach which shapes and distances matter. A side network checks the planner's picture of the future road during training and shapes its internal habits. The planner never asks it for advice while driving, so it is removed then, with no added delay. Name the Sample Support Limit (sample_support) and read the test that could prove it wrong before the next slide. Source fingerprint: d2d2b278c03c4cbe (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 8 subtopics in `physical_ai_control_and_world_models` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/11.md` (fingerprint starts `2dfd4cf2bd140695`)
  - `stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md` (fingerprint starts `7cf681d006e9026c`)
  - `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md` (fingerprint starts `2674bf29e29aadcb`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json` (fingerprint starts `c16a72202c9bc232`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json` (fingerprint starts `3ef669d21f11f8c5`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json` (fingerprint starts `1e317a6eae024332`)
  - `frontier-signal-atlas` -> `sources/recosplat-arXiv-2603.09968.md` (fingerprint starts `ea1d914d31c4a0cf`)
  - `frontier-signal-atlas` -> `sources/drivemot-arXiv-2612.12541.md` (fingerprint starts `d2d2b278c03c4cbe`)
- **The longer write-up of this topic:** `docs/whitepapers/physical_ai_control_and_world_models.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
