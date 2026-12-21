---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Physical AI, Control & World Models
## Frontier Topic Conference Deck (`physical_ai_control_and_world_models`)

- **Subtopic Count:** 8 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `waiting_or_movement` (1), `feedback_or_delay` (3), `incentive_or_proxy_gap` (1), `sample_support` (2)
- **Maturity Distribution:** `bottlenecked` (1), `deploying` (1), `emerging` (3), `inflecting` (3)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Physical AI, Control & World Models. We cover 8 pinned subtopics anchored to 4 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Physical AI, Control & World Models

### Plain-English Topic Primer (Zero Background Needed)

A robot arm, self-driving car, or 3D simulator must predict what will happen next in the physical world before choosing a motor command. This topic studies how programs learn forward physics predictors and turn them into step-by-step movement plans. Small prediction errors matter much more here than in text chat because one slightly wrong move puts the robot into a new physical state it never practiced. Safe physical control requires updating plans quickly, limiting contact force, and keeping predictions short when uncertainty grows.

**Binding Limits Here:** Information Limit (`information`); Waiting or Movement Limit (`waiting_or_movement`); Feedback or Delay Limit (`feedback_or_delay`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Receding-Horizon Control with Learned World Models | `deploying` | `feedback_or_delay` |
| 2 | Generative Diffusion for Multimodal Robot & Media Control | `inflecting` | `information` |
| 3 | Compounding Error & Distribution Shift in Imitation Learning | `bottlenecked` | `sample_support` |
| 4 | Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models | `inflecting` | `incentive_or_proxy_gap` |
| 5 | Autoregressive Video World Models: Self Forcing & Fast Flow Sampling | `inflecting` | `feedback_or_delay` |
| 6 | 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs) | `emerging` | `waiting_or_movement` |
| 7 | Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat) | `emerging` | `feedback_or_delay` |
| 8 | Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT) | `emerging` | `sample_support` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`stanford-aa203-optimal-learning-control-concepts-research`, `stanford-course-concepts-research`, `upenn-cis6280-world-models-concepts-research`, `frontier-signal-atlas`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 8 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `waiting_or_movement` (1), `feedback_or_delay` (3), `incentive_or_proxy_gap` (1), `sample_support` (2) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Physical AI, Control & World Models so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (3 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `autoregressive` | Generating an answer one piece at a time, where each new piece depends on every piece already written. |
| `sde` | Stochastic Differential Equation, a rule for how a system moves step by step when both smooth forces and random noise act on it. |
| `visuomotor` | Directly mapping live camera images to physical robot joint or hand movement commands. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Physical AI, Control & World Models slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/8: Receding-Horizon Control with Learned World Models
**Maturity:** `deploying` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `stanford-aa203-optimal-learning-control-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a robot react to surprises in real time without pre-solving every possible situation in advance?
- **When This Answer Flips:** This loop breaks if solving one short plan takes longer than the time before the system drifts past its safe buffer. Or if the predictor misjudges where the next step lands.
- **What Actually Changes:** Instead of precomputing a full closed-loop policy over every possible state or committing blindly to one open-loop plan. The controller measures the live state, solves a constrained finite-horizon plan over the next N steps, applies only the first action, discards the rest. In addition, replans from the new measurement.
- **Why the Mechanism Works:** Re-anchoring every short plan to the newly measured state injects fresh real-world feedback at every tick. This avoids paying the exponential cost of solving for a global policy across the whole state space. At the same time, explicit terminal sets keep the horizon from steering into a state with no legal future move.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** Physical systems face disturbances, sensor lag, and tight actuator bounds. Closing the loop through frequent replanning bounds how far reality can drift between corrections before a safety margin runs out.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Control theory formalizes model predictive control as repeated short-horizon open-loop optimization with terminal costs and control-invariant sets that guarantee persistent feasibility and stability. Alongside backward reachable tubes that score the worst safety margin along an entire path rather than only its endpoint.
  - *Industrial Lab:* Frontier robotics and autonomous-driving labs replace hand-written physics equations inside the short-horizon planner with learned neural world models and approximate reachability filters. Trying to keep real-time replanning fast enough for high-dimensional state spaces where grid solvers fail.
  - *Industry:* Chemical plants, industrial manipulators, drones, and autonomous vehicle stacks deploy receding-horizon controllers because explicit state and actuator bounds can be enforced directly. Yet teams still wrap learned predictors inside conservative fallback controllers whenever solver time or model mismatch spikes.
  - *Gap Diagnosis:* Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invariance assumptions that guarantee a next feasible plan exists. This leaves a gap between fast high-dimensional planning and hard safety certificates.
- **Disproof Test:** If a receding-horizon controller with a learned dynamics model keeps hitting infeasible planning steps. Or crossing safety boundaries even when the replanning rate is doubled and the terminal set is tightened. Then model mismatch or unmodeled disturbances. Not feedback delay—is the binding failure.
- **SHA-256 Source Pin:** `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd` (`stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/11.md`)

<!-- Speaker Notes: Direct system explanation for Receding-Horizon Control with Learned World Models: Look a few steps ahead from where you are right now. Pick a short plan that respects every physical limit. Take only the first step and throw the rest away. Measure where you landed, because wind or slip causes drift. Then build a fresh plan from that real spot. To stay safe over time, every short plan must end inside a buffer zone where another legal step always exists. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: 2dfd4cf2bd140695... (claims_allowed: false). -->

---

# Subtopic 2/8: Generative Diffusion for Multimodal Robot & Media Control
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `stanford-course-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a computer create a crisp new picture or robot move from pure static without averaging good choices into a bad one?
- **When This Answer Flips:** If taking hundreds of tiny steps is too slow for a live task. You must switch to a fixed no-noise jump rule that skips most steps without losing sharp detail.
- **What Actually Changes:** Instead of predicting a single clean image or a single averaged robot action in one pass. The model adds known amounts of random noise during training, learns to guess the added noise at any corruption level. In addition, generates outputs by starting from pure static and peeling away noise step by step.
- **Why the Mechanism Works:** Breaking a complex high-dimensional generation problem into many small local noise-removal steps turns an intractable global density calculation into a simple regression at each noise level. Preserving distinct valid modes instead of blurring them together.
- **Fundamental Limit (`information` — Information Limit):** Real images and physical demonstrations contain rich, multi-peaked structure with no simple closed-form formula. Gradual noise removal recovers the fine detail encoded in the training data without forcing a single average answer.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Generative modeling theory shows that corrupting clean samples with scheduled Gaussian noise allows a single-jump closed-form forward step. Reducing an intractable path-sum likelihood bound into a simple squared-error noise-prediction objective and deterministic step-skipping samplers like DDIM.
  - *Industrial Lab:* Vision and robotics labs extend iterative denoising and flow matching from images to continuous action chunks. This lets a single policy represent multi-peaked human demonstrations without collapsing onto unsafe averages while cutting sampling passes via deterministic solvers.
  - *Industry:* Media studios deploy accelerated diffusion models in production pipelines. At the same time, robotics teams pilot visuomotor diffusion policies in bimanual manipulation workcells where multi-step inference latency must be amortized by predicting short action chunks.
  - *Gap Diagnosis:* Iterative denoising preserves multi-modal structure that single-pass regression destroys, yet every extra refinement pass adds wall-clock delay. Deterministic skipping and action chunking narrow the latency gap but trade off fine-grained reactivity when scenes change mid-chunk.
- **Disproof Test:** If a deterministic few-step sampler collapses distinct valid modes into blurry blends or fails to match full-chain quality even as the step budget increases. Then the training noise schedule or conditioning signal lacks the information needed to separate those modes.
- **SHA-256 Source Pin:** `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084` (`stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md`)

<!-- Speaker Notes: Direct system explanation for Generative Diffusion for Multimodal Robot & Media Control: Take clean examples and spoil them with known amounts of noise. Train a learner to look at a grainy example, check how noisy it is, and guess the exact noise that was added. To make something new, start from pure static and peel away the guessed noise step by step. Different random starts lead to different crisp results instead of one blurry blend. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 7cf681d006e9026c... (claims_allowed: false). -->

---

# Subtopic 3/8: Compounding Error & Distribution Shift in Imitation Learning
**Maturity:** `bottlenecked` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `stanford-aa203-optimal-learning-control-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does a robot that copies an expert almost perfectly on recorded examples still drift off course and crash when left on its own?
- **When This Answer Flips:** If the task has two equally good paths around an obstacle, corrective edge examples alone are not enough. You also must stop averaging left and right choices into a straight-ahead crash.
- **What Actually Changes:** Instead of training a cloned controller solely on flawless expert runs with a single squared-error fit. Engineers collect corrective labels on states the learner itself visits (via DAgger or off-center camera shifts) and switch to multi-peaked action models.
- **Why the Mechanism Works:** Labeling states along the learner's own drifted trajectories puts recovery actions directly into the training set. As a result, small slips get steered back toward familiar ground instead of snowballing into unseen territory.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** A learner cannot infer how to recover from off-track states that never appeared in the demonstrations. Without sample coverage around the edges of the expert path, errors compound quadratically with run length.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Imitation-learning theory proves that plain behavior cloning violates independent-data assumptions because each small action error shifts the next visited state off the expert curved surface. This causes cumulative errors to grow quadratically with horizon length unless interactive corrective labeling like DAgger supplies on-policy recovery data.
  - *Industrial Lab:* Robot-learning labs pair multimodal generative policies and action chunking with human-gated interventions, off-center multi-camera augmentation, and goal-conditioned relabeling to populate recovery states without crashing expensive hardware.
  - *Industry:* Warehouse and autonomous-driving deployments hit a stubborn long-tail bottleneck where collecting more flawless human remote-control runs barely reduces rare drift failures. This forces fleets to invest heavily in human-in-the-loop takeover logging and corrective shadow testing.
  - *Gap Diagnosis:* Recording flawless demonstrations only thickens coverage where the policy already succeeds. Bridging the gap requires deliberate coverage of off-track recovery states, which remains costly and dangerous to gather at scale in physical environments.
- **Disproof Test:** If adding more flawless expert runs reduces long-horizon drift failures just as fast as adding interactive recovery interventions at the learner's own drifted states. Then state-coverage shift is not the primary bottleneck.
- **SHA-256 Source Pin:** `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b` (`stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md`)

<!-- Speaker Notes: Direct system explanation for Compounding Error & Distribution Shift in Imitation Learning: When you copy a flawless expert, every recording stays neatly on the center path. On its own, the learner makes a tiny slip that nudges it toward the edge. The expert never visited that edge, so the learner has never seen how to recover. One small slip causes a bigger drift on the next step, and mistakes snowball fast. Teaching the learner how to recover from off-path spots fixes the gap. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: 2674bf29e29aadcb... (claims_allowed: false). -->

---

# Subtopic 4/8: Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models
**Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does trying to predict every tiny pixel of a video often make a robot worse at planning its next move?
- **When This Answer Flips:** This advantage flips if the summary drops a tiny detail that matters for the task. Such as a thin wire or a slight tilt before a cup tips over.
- **What Actually Changes:** Instead of decoding every predicted future frame back into raw pixels. The world model encodes both current and future observations into a compact feature summary and predicts the future summary directly. Using an exponential-moving-average target encoder or distributional regularizer to stop the encoder from outputting a constant.
- **Why the Mechanism Works:** Predicting in feature space drops unpredictable surface noise like shifting shadows or background foliage. As a result, model capacity concentrates on the controllable object motion and contact states that actually change task outcomes.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Pixel-level reconstruction is a misaligned proxy for control. Spending almost all loss weight on irrelevant background variance starves the small spatial regions where actions and contacts actually happen.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Representation-learning theory shows that pixel-space squared error weights high-variance background clutter far more heavily than small contact changes (up to roughly 90x in manipulation tasks). Motivating joint-embedding predictive architectures (JEPA) paired with explicit anti-collapse regularizers such as EMA teachers, VICReg. In addition, SIGReg 1D Gaussian projections.
  - *Industrial Lab:* Frontier labs split between pixel-generative video simulators and compact internal-space predictors such as V-JEPA 2, DINO-WM. In addition, LeWorldModel, demonstrating that action-conditioned planning in frozen or jointly regularized feature spaces avoids wasting capacity on leaves, shadows, and texture flicker.
  - *Industry:* Embodied-AI and robotics teams favor compact compact internal predictors for fast receding-horizon planning on edge hardware. Yet still need pixel-level or 3D renderers when human operators must inspect imagined step-by-step trials or verify subtle object contacts visually.
  - *Gap Diagnosis:* Compact-State prediction eliminates the pixel-reconstruction proxy mismatch. However, introduces its own collapse and planner-exploitation risk whenever an uncalibrated feature space hides a physically fatal contact event behind a smooth compact internal vector.
- **Disproof Test:** If adding high-variance random background textures causes a compact internal joint-embedding planner's success rate to drop just as sharply as a pixel-reconstruction planner of equal capacity. Then the compact internal objective is not filtering out irrelevant pixel variance.
- **SHA-256 Source Pin:** `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json`)

<!-- Speaker Notes: Direct system explanation for Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models: A camera frame is packed with shifting noise like shadows, glare, and background motion that your move cannot change. If a planner tries to predict every dot, it wastes its focus on that noise instead of the object it touches. Predicting a short summary of the scene fixes this focus problem. The catch is a lazy shortcut: the model could turn every scene into the same blank summary so every guess matches. Extra balance rules block that blank shortcut while keeping the summary small. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: c16a72202c9bc232... (claims_allowed: false). -->

---

# Subtopic 5/8: Autoregressive Video World Models: Self Forcing & Fast Flow Sampling
**Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do video simulators that look sharp for one second often melt into blurry chaos when you steer them live?
- **When This Answer Flips:** Even a fast model that catches its own visual drift still fails if it has no memory of objects that left the screen ten seconds earlier.
- **What Actually Changes:** Instead of training a video generator only on clean ground-truth past frames and running fifty denoising steps per frame. Interactive world models train on their own autoregressively rolled-out frames (Self Forcing / Self-Forcing++). At the same time, distilling multi-step trajectories into few-step flow maps or distribution-matched generators.
- **Why the Mechanism Works:** Exposing the model to its own imperfect past frames during training teaches it to correct small drift before errors compound. At the same time, collapsing dozens of iterative refinement steps into a handful of direct jumps cuts per-frame latency enough for live action feedback.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** Interactive control cannot wait seconds per frame. In addition, any tiny error left uncorrected compounds over consecutive generated frames until the imagined world dissolves into artifacts.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Formal analysis of autoregressive video generation isolates two coupled bottlenecks. Exposure bias under teacher forcing and multi-step ODE/SDE sampling latency, driving Diffusion Forcing, Self Forcing, Causal Forcing, MeanFlow, and distribution-matching distillation (DMD/Drifting). Details: where feeding clean ground-truth prefixes during training leaves the model uncalibrated to its own noisy step-by-step trial errors.
  - *Industrial Lab:* Interactive video world models such as Genie, GAIA-4, and Self-Forcing++ combine causal KV-cached chunk generation with few-step flow maps and rolling self-step-by-step trial supervision. As a result, generated worlds respond to user or robot actions in real time over long horizons.
  - *Industry:* Simulation and gaming studios want sub-100 ms interactive frame generation that remains visually coherent for minutes. Yet production step-by-step trials still degrade in fine physics, memory persistence, and rare corner cases once the step-by-step trial exceeds the training horizon.
  - *Gap Diagnosis:* Self Forcing and few-step flow distillation narrow the training-test step-by-step trial gap and cut sampling latency by an order of magnitude. However, distribution-matching teachers still bound physical accuracy to whatever short-horizon dynamics the teacher captured.
- **Disproof Test:** If a video world model trained with Self Forcing. It also few-step flow distillation still drifts into unrecognizable frames at the exact same step-by-step trial step as a teacher-forced baseline of equal size. Then exposure bias was not the main cause of step-by-step trial collapse.
- **SHA-256 Source Pin:** `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json`)

<!-- Speaker Notes: Direct system explanation for Autoregressive Video World Models: Self Forcing & Fast Flow Sampling: Most video models practice by guessing the next frame from a spotless real past frame. When you steer them live, each new frame has to rely on the model's own slightly flawed last frame. Tiny mistakes stack up into runaway drift because the model never practiced recovering from its own flaws. Making the model practice on its own live step-by-step trials teaches it to catch drift early. Cutting fifty slow polish steps down to a few fast jumps also removes the long wait between actions. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: 3ef669d21f11f8c5... (claims_allowed: false). -->

---

# Subtopic 6/8: 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs)
**Maturity:** `emerging` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can a robot learn physics from watching videos without becoming too slow to catch a slipping object in real time?
- **When This Answer Flips:** Direct fast reaction stops being enough when a task needs multi-step lookahead around obstacles, where slow planning or a lightweight 3D map must step back in.
- **What Actually Changes:** Instead of training a robot policy only on scarce teleoperated action labels (VLA) or waiting for a slow video simulator to imagine every future frame before moving. World-Action Models jointly train future 3D/video prediction and action generation. Then skip or overlap visual generation during live execution.
- **Why the Mechanism Works:** Joint future-prediction training forces the shared backbone to learn object motion and contact geometry from broad video data. At the same time, direct or overlapped action decoding removes the hundreds of milliseconds of waiting time that would otherwise stall closed-loop physical control.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Physical robots operate under strict millisecond control clocks. Waiting for a heavy world simulator to render future frames before every joint command turns small contact slips into dropped objects or collisions.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Spatial world modeling separates explicit 3D/4D physical state (pointmaps, 3D Gaussian splats, persistent point tracks as in PointWorld) from 2D rendering. At the same time, robotics research distinguishes Vision-Language-Action (VLA) policies from joint World-Action Models (WAMs) that co-train future visual/spatial prediction with motor actions. Highlighting the sharp training-vs-deployment latency split (e.g., Fast-WAM 190 ms direct action vs. 810 ms imagine-then-act).
  - *Industrial Lab:* Labs are rapidly converging on joint World-Action Models (DreamZero, UWM, DreamDojo, Fast-WAM, LingBot-VA) and native 3D spatial generators (World Labs Marble, PointWorld). As a result, robots learn physics from abundant video while still emitting closed-loop actions at 7 Hz or faster.
  - *Industry:* Warehouse and manipulation teams hit a hard deployment wall when multi-step video imagination adds hundreds of milliseconds of control lag. This pushes production stacks toward joint world-action training with overlapped or direct action decoding at runtime.
  - *Gap Diagnosis:* Joint world-action pretraining transfers rich physical dynamics from unlabeled video. However, imagining full high-resolution future frames inside the live robot control loop violates real-time latency budgets unless visual imagination is decoupled. Overlapped, or compressed into lightweight 3D point flows.
- **Disproof Test:** If a World-Action Model that skips visual step-by-step trial at test time drops to the exact same success rate as a pure action-only VLA on novel objects. Or if imagine-then-act at 810 ms beats direct 190 ms control on fast dynamic catches, then decoupling test-time imagination is not preserving the physical gain.
- **SHA-256 Source Pin:** `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json`)

<!-- Speaker Notes: Direct system explanation for 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs): Robot action logs are scarce, while videos of how objects move are abundant. A robot can practice predicting how a scene changes next while learning how to move at the same time. That shared practice builds a strong feel for weight, shape, and push. But if the robot stops to simulate a full future video before every tiny hand move, the delay makes it react too late. Keeping the shared practice during training while letting the hand react directly during live work avoids that delay. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 1e317a6eae024332... (claims_allowed: false). -->

---

# Subtopic 7/8: Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat)
**Maturity:** `emerging` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a live camera build a sharp 3D map for hundreds of frames without running out of memory or losing its place?
- **When This Answer Flips:** This check fails if the camera jumps to an unseen room with no overlap or if the current map is too blurry to compare.
- **What Actually Changes:** ReCoSplat replaces open-loop feed-forward 3D Gaussian prediction and full-history KV attention. It uses a causal online loop that renders the accumulated explicit Gaussian scene at the estimated assembly pose. Compares that render against the incoming observation. In addition, shrinks attention history by >90% through early-layer truncation plus chunk-level selective retention.
- **Why the Mechanism Works:** Comparing the rendered explicit 3D scene directly against each incoming frame supplies an immediate visual error signal at the estimated assembly pose. This closes train-versus-inference pose mismatch before offsets compound across chunks. At the same time, early-layer truncation and chunk-level selective retention discard redundant token history. As a result, peak memory stays below 12 GiB at 600 views instead of exceeding 48 GB by 256 views.
- **Fundamental Limit (`feedback_or_delay` — Feedback or Delay Limit):** It tightens the feedback_or_delay limit in streaming 3D reconstruction. Without closed-loop render-and-compare feedback on each incoming chunk, pose and geometry errors accumulate unchecked across long unposed streams. In addition, without >90% saved prompt memory compression, attention memory and latency stall interactive frame rates.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* ReCoSplat (arXiv:2603.09968, Cheng et al., 2026) formulates causal. Anytime online feed-forward 3D Gaussian Splatting for posed or unposed image streams by rendering the accumulated explicit Gaussian scene at the estimated assembly pose. It also comparing it directly against each incoming observation to fix train/inference pose distribution mismatch.
  - *Industrial Lab:* Combining render-and-compare conditioning with hybrid saved prompt memory compression sustains 45.1 FPS average across 256 views. It also <12 GiB average peak memory at 600 views on an RTX 6000 Ada at 224x224 (chunk size 8). Reaching DL3DV unposed-uncalibrated PSNR of 22.097 / 21.774 / 21.284 / 20.220 dB at 32 / 64 / 128 / 256 views. Details: 41.1 FPS at the end of 256 views. Details: early-layer truncation plus chunk-level selective retention, cutting saved prompt memory size by >90% for 100+ frame streams. By contrast, 21.705 / 21.302 / 20.784 / 19.819 dB for the saved prompt memory baseline. At the same time, AnySplat exceeds 48 GB at 256 views.
  - *Industry:* Robotics, AR/VR, and spatial-mapping teams deploying live 3D capture on single-GPU hardware face two hard walls simultaneously. Unbounded attention-cache growth that blows past 48 GB memory budgets on long streams and open-loop pose drift. That smears unposed reconstructions unless bounded-memory scene updates run above 40 FPS.
  - *Gap Diagnosis:* Feed-forward 3D reconstruction demos often rely on short view windows, offline global refinement, or full-history attention caches. In contrast, long unposed streams still show gradual quality decay and require explicit scene-render feedback plus aggressive cache pruning inside the live loop. Details: ReCoSplat moves from 22.097 dB at 32 views to 20.220 dB at 256 views at 224x224.
- **Disproof Test:** If removing render-and-compare conditioning while keeping the same hybrid saved prompt memory compression causes no PSNR drop on DL3DV unposed-uncalibrated streams across 32 to 256 views. Or if long-stream PSNR falls below the uncompressed saved prompt memory baseline beyond 600 views, then render-and-compare feedback is not what closes the pose-drift gap.
- **SHA-256 Source Pin:** `ea1d914d31c4a0cf96e242ea0e0399e2fa330815840c04f6d9fb3d43eac7fa8f` (`frontier-signal-atlas` -> `sources/recosplat-arXiv-2603.09968.md`)

<!-- Speaker Notes: Direct system explanation for Online Feed-Forward 3D Reconstruction via Render-and-Compare & KV Compression (ReCoSplat): When a camera moves through a room, small guesses about its position add up into drift. If the system also saves every past frame detail, its memory fills up fast and slows to a crawl. Instead, the system draws a quick view from its current 3D map and runs a check against the new camera picture. Spotting the mismatch right away fixes drift before the next step. Because the live map already holds the scene, the system can drop most old short-term notes and keep memory small. Highlight the Feedback or Delay Limit (feedback_or_delay) and the exact disproof test before moving to the next slide. Provenance pin: ea1d914d31c4a0cf... (claims_allowed: false). -->

---

# Subtopic 8/8: Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT)
**Maturity:** `emerging` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** How can a driving planner learn sharper road sense from raw video without adding extra delay on the road?
- **When This Answer Flips:** This shortcut fails if the offline coach misses rare road hazards or if test scenes drift far from training video.
- **What Actually Changes:** DriveMoT adds a plug-in visual expert alongside a Mixture-of-Transformers (MoT) driving World Action Model that jointly denoises future video latents and ego trajectories. The expert aligns future planning representations with a frozen DINOv3 or metric-depth teacher during training and is removed at inference because the backbone never reads it.
- **Why the Mechanism Works:** Supervising future planning tokens against frozen DINOv3 semantics or metric depth injects dense geometric and object structure directly into the MoT backbone weights. This lets 1,000 additional hours of unlabeled driving video without trajectory labels lift NAVSIM navhard EPDMS from 41.0 to 43.9 (+7.1%). At the same time, keeping test-time planning latency unchanged because the visual expert is omitted at deployment.
- **Fundamental Limit (`sample_support` — Sample Support Limit):** It loosens the sample_support limit in driving World Action Models. Labeled ego-trajectory demonstrations are costly to collect and cover only a narrow slice of road scenes. In contrast, train-only frozen-teacher supervision converts raw unlabeled driving video into structured future planning representations without paying an inference-time compute penalty.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* DriveMoT (arXiv:2612.12541, Dec 2026) pairs a Mixture-of-Transformers (MoT) driving World Action Model that jointly denoises future video latents. It also ego trajectories with a train-only plug-in visual expert supervised by a frozen teacher (DINOv3 features or metric depth). Shaping future planning representations without the backbone ever reading the expert.
  - *Industrial Lab:* On NAVSIM navhard, DriveMoT-DINO reaches 41.0 EPDMS. In addition, scaling to 1,000 additional hours of driving videos without human annotations or trajectory supervision raises navhard EPDMS by +7.1% to 43.9. At the same time, omitting the visual expert at inference for zero added planning latency. Details: +7.6% above the strongest compared driving WAM. The work also evaluates zero-shot planning on nuScenes, closed-loop HUGSIM driving, and steady reliability under visual corruptions.
  - *Industry:* Autonomous driving teams face scarce labeled trajectory logs alongside strict onboard planning latency budgets. This creates a sharp design split between train-only representation supervision (DriveMoT, which drops the visual expert at inference) and live inference-time geometric checks. Details: such as ReCoSplat in online-render-and-compare-3d-kv-compression, which pays continuous closed-loop render-and-compare compute to correct unposed drift.
  - *Gap Diagnosis:* Train-only visual experts absorb semantic and depth priors into weights at zero test-time cost and scale with unlabeled driving video. However, unlike inference-time geometric loops such as ReCoSplat (online-render-and-compare-3d-kv-compression). Dropping the expert at inference leaves no live external geometric verifier when closed-loop driving encounters severe distribution shift or novel visual corruptions.
- **Disproof Test:** If removing the train-only plug-in visual expert. At the same time, keeping the same MoT backbone. It also 1,000 additional hours of unlabeled driving video still raises NAVSIM navhard EPDMS from 41.0 to 43.9. Or if zero-shot nuScenes and closed-loop HUGSIM planning fail to hold up under visual corruptions without keeping an inference-time geometric checker like ReCoSplat active. Then train-only visual supervision is not the active mechanism.
- **SHA-256 Source Pin:** `d2d2b278c03c4cbeed21575e42f2ddc61412e1179249f043b6c7a53dfd4a46bb` (`frontier-signal-atlas` -> `sources/drivemot-arXiv-2612.12541.md`)

<!-- Speaker Notes: Direct system explanation for Train-Only Plug-in Visual Experts for Driving World-Action Models (DriveMoT): A planner trained only on human driving logs runs out of labeled examples quickly. Watching raw road video gives far more scenes, yet predicting bare pixels does not teach which shapes and distances matter for a safe path. Adding a teacher network at test time slows the car down. Instead, a side coach checks the planner's future road picture during practice and shapes its internal habit. Because the planner never asks the coach for advice while driving, the coach stays home at test time with zero added delay. Highlight the Sample Support Limit (sample_support) and the exact disproof test before moving to the next slide. Provenance pin: d2d2b278c03c4cbe... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 8 subtopics in `physical_ai_control_and_world_models` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/11.md` (`2dfd4cf2bd140695...`)
  - `stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md` (`7cf681d006e9026c...`)
  - `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md` (`2674bf29e29aadcb...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json` (`c16a72202c9bc232...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json` (`3ef669d21f11f8c5...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json` (`1e317a6eae024332...`)
  - `frontier-signal-atlas` -> `sources/recosplat-arXiv-2603.09968.md` (`ea1d914d31c4a0cf...`)
  - `frontier-signal-atlas` -> `sources/drivemot-arXiv-2612.12541.md` (`d2d2b278c03c4cbe...`)
- **Companion Whitepaper:** `docs/whitepapers/physical_ai_control_and_world_models.md`

<!-- Speaker Notes: Close the Physical AI, Control & World Models deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
