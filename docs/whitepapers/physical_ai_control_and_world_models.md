# Physical AI, Control & World Models

> **Topic ID:** `physical_ai_control_and_world_models` | **Subtopics:** 6 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98037e067f7784670a28867795ab0a0a6d961d30cff3c79744`)

## 1. Plain-Language Big Picture

### Plain-English Topic Primer (Zero Background Needed)

A robot arm, self-driving car, or 3D simulator must predict what will happen next in the physical world before choosing a motor command. This topic studies how programs learn forward physics predictors and turn them into step-by-step movement plans. Small prediction errors matter much more here than in text chat because one slightly wrong move puts the robot into a new physical state it never practiced. Safe physical control requires updating plans quickly, limiting contact force, and keeping predictions short when uncertainty grows.

This whitepaper explains **Physical AI, Control & World Models** across **6 pinned frontier subtopics** in direct everyday language.
Each subtopic names the real problem, why simple fixes fail, what changes, which hard limit binds, and the disproof test.
Across this topic, the binding limits are: `information` (1), `waiting_or_movement` (1), `feedback_or_delay` (2), `incentive_or_proxy_gap` (1), `sample_support` (1).
Current maturity mix: `bottlenecked`: 1, `deploying`: 1, `emerging`: 1, `inflecting`: 3.

### Plain-English Words Defined Before You Read

| Word or Term | Plain-English Meaning |
| --- | --- |
| `autoregressive` | Generating an answer one piece at a time, where each new piece depends on every piece already written. |
| `sde` | Stochastic Differential Equation, a rule for how a system moves step by step when both smooth forces and random noise act on it. |
| `manifold` | A smooth lower-dimensional surface sitting inside a higher-dimensional space, where small neighborhoods look flat. |
| `visuomotor` | Directly mapping live camera images to physical robot joint or hand movement commands. |

### Subtopic Overview

| # | Subtopic | Maturity | Fundamental Limit | Course Anchor Repo | SHA-256 Pin |
| ---: | --- | --- | --- | --- | --- |
| 1 | Receding-Horizon Control with Learned World Models | `deploying` | `feedback_or_delay` | `stanford-aa203-optimal-learning-control-concepts-research` | `2dfd4cf2bd14` |
| 2 | Generative Diffusion for Multimodal Robot & Media Control | `inflecting` | `information` | `stanford-course-concepts-research` | `7cf681d006e9` |
| 3 | Compounding Error & Distribution Shift in Imitation Learning | `bottlenecked` | `sample_support` | `stanford-aa203-optimal-learning-control-concepts-research` | `2674bf29e29a` |
| 4 | Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models | `inflecting` | `incentive_or_proxy_gap` | `upenn-cis6280-world-models-concepts-research` | `c16a72202c9b` |
| 5 | Autoregressive Video World Models: Self Forcing & Fast Flow Sampling | `inflecting` | `feedback_or_delay` | `upenn-cis6280-world-models-concepts-research` | `3ef669d21f11` |
| 6 | 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs) | `emerging` | `waiting_or_movement` | `upenn-cis6280-world-models-concepts-research` | `1e317a6eae02` |

## 2. Deep 5-Whys Breakdown & 3-Lens Triangulation

### 2.1 Receding-Horizon Control with Learned World Models

- **Maturity:** `deploying` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/11.md`
- **Source SHA-256:** `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** How can a robot react to surprises in real time without pre-solving every possible situation in advance? Look a few steps ahead from where you are right now. Pick a short plan that respects every physical limit. Take only the first step and throw the rest away. Measure where you landed, because wind or slip causes drift. Then build a fresh plan from that real spot. To stay safe over time, every short plan must end inside a buffer zone where another legal step always exists.
2. **When This Answer Flips:** This loop breaks if solving one short plan takes longer than the time before the system drifts past its safe buffer. Or if the predictor misjudges where the next step lands.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of precomputing a full closed-loop policy over every possible state or committing blindly to one open-loop plan. The controller measures the live state, solves a constrained finite-horizon plan over the next N steps. Applies only the first action, discards the rest. In addition, replans from the new measurement. Re-anchoring every short plan to the newly measured state injects fresh real-world feedback at every tick. This avoids paying the exponential cost of solving for a global policy across the whole state space. At the same time, explicit terminal sets keep the horizon from steering into a state with no legal future move.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. Physical systems face disturbances, sensor lag, and tight actuator bounds; closing the loop through frequent replanning bounds how far reality can drift between corrections before a safety margin runs out.
5. **What Test Proves It Wrong (Disproof Test):** If a receding-horizon controller with a learned dynamics model keeps hitting infeasible planning steps. Or crossing safety boundaries even when the replanning rate is doubled and the terminal set is tightened. Then model mismatch or unmodeled disturbances. Not feedback delay—is the binding failure.

#### 3-Lens Triangulation

- **Academia:** Control theory formalizes model predictive control as repeated short-horizon open-loop optimization with terminal costs and control-invariant sets that guarantee persistent feasibility and stability. Alongside backward reachable tubes that score the worst safety margin along an entire path rather than only its endpoint.
- **Industrial Lab:** Frontier robotics and autonomous-driving labs replace hand-written physics equations inside the short-horizon planner with learned neural world models and approximate reachability filters. Trying to keep real-time replanning fast enough for high-dimensional state spaces where grid solvers fail.
- **Industry:** Chemical plants, industrial manipulators, drones, and autonomous vehicle stacks deploy receding-horizon controllers because explicit state and actuator bounds can be enforced directly. Yet teams still wrap learned predictors inside conservative fallback controllers whenever solver time or model mismatch spikes.
- **Gap Diagnosis:** Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invariance assumptions that guarantee a next feasible plan exists. This leaves a gap between fast high-dimensional planning and hard safety certificates.

### 2.2 Generative Diffusion for Multimodal Robot & Media Control

- **Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md`
- **Source SHA-256:** `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** How can a computer create a crisp new picture or robot move from pure static without averaging good choices into a bad one? Take clean examples and spoil them with known amounts of noise. Train a learner to look at a grainy example, check how noisy it is, and guess the exact noise that was added. To make something new, start from pure static and peel away the guessed noise step by step. Different random starts lead to different crisp results instead of one blurry blend.
2. **When This Answer Flips:** If taking hundreds of tiny steps is too slow for a live task. You must switch to a fixed no-noise jump rule that skips most steps without losing sharp detail.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of predicting a single clean image or a single averaged robot action in one pass. The model adds known amounts of random noise during training, learns to guess the added noise at any corruption level. In addition, generates outputs by starting from pure static and peeling away noise step by step. Breaking a complex high-dimensional generation problem into many small local noise-removal steps turns an intractable global density calculation into a simple regression at each noise level. Preserving distinct valid modes instead of blurring them together.
4. **The Hard Limit It Hits (`information` — Information Limit):** A system cannot recover a hidden fact that was never measured, or that was lost before the decision. Real images and physical demonstrations contain rich, multi-peaked structure with no simple closed-form formula. Gradual noise removal recovers the fine detail encoded in the training data without forcing a single average answer.
5. **What Test Proves It Wrong (Disproof Test):** If a deterministic few-step sampler collapses distinct valid modes into blurry blends. Or fails to match full-chain quality even as the step budget increases. Then the training noise schedule or conditioning signal lacks the information needed to separate those modes.

#### 3-Lens Triangulation

- **Academia:** Generative modeling theory shows that corrupting clean samples with scheduled Gaussian noise allows a single-jump closed-form forward step. Reducing an intractable path-sum likelihood bound into a simple squared-error noise-prediction objective and deterministic step-skipping samplers like DDIM.
- **Industrial Lab:** Vision and robotics labs extend iterative denoising and flow matching from images to continuous action chunks. This lets a single policy represent multi-peaked human demonstrations without collapsing onto unsafe averages while cutting sampling passes via deterministic solvers.
- **Industry:** Media studios deploy accelerated diffusion models in production pipelines. At the same time, robotics teams pilot visuomotor diffusion policies in bimanual manipulation workcells where multi-step inference latency must be amortized by predicting short action chunks.
- **Gap Diagnosis:** Iterative denoising preserves multi-modal structure that single-pass regression destroys, yet every extra refinement pass adds wall-clock delay. Deterministic skipping and action chunking narrow the latency gap but trade off fine-grained reactivity when scenes change mid-chunk.

### 2.3 Compounding Error & Distribution Shift in Imitation Learning

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md`
- **Source SHA-256:** `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** Why does a robot that copies an expert almost perfectly on recorded examples still drift off course and crash when left on its own? When you copy a flawless expert, every recording stays neatly on the center path. On its own, the learner makes a tiny slip that nudges it toward the edge. The expert never visited that edge, so the learner has never seen how to recover. One small slip causes a bigger drift on the next step, and mistakes snowball fast. Teaching the learner how to recover from off-path spots fixes the gap.
2. **When This Answer Flips:** If the task has two equally good paths around an obstacle, corrective edge examples alone are not enough. You also must stop averaging left and right choices into a straight-ahead crash.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of training a cloned controller solely on flawless expert runs with a single squared-error fit. Engineers collect corrective labels on states the learner itself visits (via DAgger or off-center camera shifts) and switch to multi-peaked action models. Labeling states along the learner's own drifted trajectories puts recovery actions directly into the training set. As a result, small slips get steered back toward familiar ground instead of snowballing into unseen territory.
4. **The Hard Limit It Hits (`sample_support` — Sample Support Limit):** Too few real examples exist in rare or shifted cases to trust a statistical guess. A learner cannot infer how to recover from off-track states that never appeared in the demonstrations. Without sample coverage around the edges of the expert path, errors compound quadratically with run length.
5. **What Test Proves It Wrong (Disproof Test):** If adding more flawless expert runs reduces long-horizon drift failures just as fast as adding interactive recovery interventions at the learner's own drifted states. Then state-coverage shift is not the primary bottleneck.

#### 3-Lens Triangulation

- **Academia:** Imitation-learning theory proves that plain behavior cloning violates independent-data assumptions because each small action error shifts the next visited state off the expert manifold. This causes cumulative errors to grow quadratically with horizon length unless interactive corrective labeling like DAgger supplies on-policy recovery data.
- **Industrial Lab:** Robot-learning labs pair multimodal generative policies and action chunking with human-gated interventions, off-center multi-camera augmentation, and goal-conditioned relabeling to populate recovery states without crashing expensive hardware.
- **Industry:** Warehouse and autonomous-driving deployments hit a stubborn long-tail bottleneck where collecting more flawless teleoperation runs barely reduces rare drift failures. This forces fleets to invest heavily in human-in-the-loop takeover logging and corrective shadow testing.
- **Gap Diagnosis:** Recording flawless demonstrations only thickens coverage where the policy already succeeds. Bridging the gap requires deliberate coverage of off-track recovery states, which remains costly and dangerous to gather at scale in physical environments.

### 2.4 Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models

- **Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json`
- **Source SHA-256:** `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** Why does trying to predict every tiny pixel of a video often make a robot worse at planning its next move? A camera frame is packed with shifting noise like shadows, glare, and background motion that your move cannot change. If a planner tries to predict every dot, it wastes its focus on that noise instead of the object it touches. Predicting a short summary of the scene fixes this focus problem. The catch is a lazy shortcut: the model could turn every scene into the same blank summary so every guess matches. Extra balance rules block that blank shortcut while keeping the summary small.
2. **When This Answer Flips:** This advantage flips if the summary drops a tiny detail that matters for the task. Such as a thin wire or a slight tilt before a cup tips over.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of decoding every predicted future frame back into raw pixels. The world model encodes both current and future observations into a compact feature summary and predicts the future summary directly. Using an exponential-moving-average target encoder or distributional regularizer to stop the encoder from outputting a constant. Predicting in feature space drops unpredictable surface noise like shifting shadows or background foliage. As a result, model capacity concentrates on the controllable object motion and contact states that actually change task outcomes.
4. **The Hard Limit It Hits (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** When a cheap score only approximates the real goal, chasing the score creates shortcuts that fail in real use. Pixel-level reconstruction is a misaligned proxy for control: spending almost all loss weight on irrelevant background variance starves the small spatial regions where actions and contacts actually happen.
5. **What Test Proves It Wrong (Disproof Test):** If adding high-variance random background textures causes a latent joint-embedding planner's success rate to drop just as sharply as a pixel-reconstruction planner of equal capacity. Then the latent objective is not filtering out irrelevant pixel variance.

#### 3-Lens Triangulation

- **Academia:** Representation-learning theory shows that pixel-space squared error weights high-variance background clutter far more heavily than small contact changes (up to roughly 90x in manipulation tasks). Motivating joint-embedding predictive architectures (JEPA) paired with explicit anti-collapse regularizers such as EMA teachers, VICReg. In addition, SIGReg 1D Gaussian projections.
- **Industrial Lab:** Frontier labs split between pixel-generative video simulators and latent-space predictors such as V-JEPA 2, DINO-WM. In addition, LeWorldModel, demonstrating that action-conditioned planning in frozen or jointly regularized feature spaces avoids wasting capacity on leaves, shadows, and texture flicker.
- **Industry:** Embodied-AI and robotics teams favor compact latent predictors for fast receding-horizon planning on edge hardware. Yet still need pixel-level or 3D renderers when human operators must inspect imagined rollouts or verify subtle object contacts visually.
- **Gap Diagnosis:** Latent prediction eliminates the pixel-reconstruction proxy mismatch. However, introduces its own collapse and planner-exploitation risk whenever an uncalibrated feature space hides a physically fatal contact event behind a smooth latent vector.

### 2.5 Autoregressive Video World Models: Self Forcing & Fast Flow Sampling

- **Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json`
- **Source SHA-256:** `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** Why do video simulators that look sharp for one second often melt into blurry chaos when you steer them live? Most video models practice by guessing the next frame from a spotless real past frame. When you steer them live, each new frame has to rely on the model's own slightly flawed last frame. Tiny mistakes stack up into runaway drift because the model never practiced recovering from its own flaws. Making the model practice on its own live rollouts teaches it to catch drift early. Cutting fifty slow polish steps down to a few fast jumps also removes the long wait between actions.
2. **When This Answer Flips:** Even a fast model that catches its own visual drift still fails if it has no memory of objects that left the screen ten seconds earlier.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of training a video generator only on clean ground-truth past frames and running fifty denoising steps per frame. Interactive world models train on their own autoregressively rolled-out frames (Self Forcing / Self-Forcing++). At the same time, distilling multi-step trajectories into few-step flow maps or distribution-matched generators. Exposing the model to its own imperfect past frames during training teaches it to correct small drift before errors compound. At the same time, collapsing dozens of iterative refinement steps into a handful of direct jumps cuts per-frame latency enough for live action feedback.
4. **The Hard Limit It Hits (`feedback_or_delay` — Feedback or Delay Limit):** Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. Interactive control cannot wait seconds per frame, and any tiny error left uncorrected compounds over consecutive generated frames until the imagined world dissolves into artifacts.
5. **What Test Proves It Wrong (Disproof Test):** If a video world model trained with Self Forcing. It also few-step flow distillation still drifts into unrecognizable frames at the exact same rollout step as a teacher-forced baseline of equal size. Then exposure bias was not the main cause of rollout collapse.

#### 3-Lens Triangulation

- **Academia:** Formal analysis of autoregressive video generation isolates two coupled bottlenecks. Exposure bias under teacher forcing and multi-step ODE/SDE sampling latency, driving Diffusion Forcing, Self Forcing, Causal Forcing, MeanFlow, and distribution-matching distillation (DMD/Drifting). Details: where feeding clean ground-truth prefixes during training leaves the model uncalibrated to its own noisy rollout errors.
- **Industrial Lab:** Interactive video world models such as Genie, GAIA-4, and Self-Forcing++ combine causal KV-cached chunk generation with few-step flow maps and rolling self-rollout supervision. As a result, generated worlds respond to user or robot actions in real time over long horizons.
- **Industry:** Simulation and gaming studios want sub-100 ms interactive frame generation that remains visually coherent for minutes. Yet production rollouts still degrade in fine physics, memory persistence, and rare corner cases once the rollout exceeds the training horizon.
- **Gap Diagnosis:** Self Forcing and few-step flow distillation narrow the training-test rollout gap and cut sampling latency by an order of magnitude. However, distribution-matching teachers still bound physical accuracy to whatever short-horizon dynamics the teacher captured.

### 2.6 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs)

- **Maturity:** `emerging` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json`
- **Source SHA-256:** `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f`

#### 5-Whys First-Principles Breakdown

1. **Why This Is a Real Problem:** How can a robot learn physics from watching videos without becoming too slow to catch a slipping object in real time? Robot action logs are scarce, while videos of how objects move are abundant. A robot can practice predicting how a scene changes next while learning how to move at the same time. That shared practice builds a strong feel for weight, shape, and push. But if the robot stops to simulate a full future video before every tiny hand move, the delay makes it react too late. Keeping the shared practice during training while letting the hand react directly during live work avoids that delay.
2. **When This Answer Flips:** Direct fast reaction stops being enough when a task needs multi-step lookahead around obstacles, where slow planning or a lightweight 3D map must step back in.
3. **What Actually Changes & Step-by-Step Mechanism:** Instead of training a robot policy only on scarce teleoperated action labels (VLA). Or waiting for a slow video simulator to imagine every future frame before moving. World-Action Models jointly train future 3D/video prediction and action generation. Then skip or overlap visual generation during live execution. Joint future-prediction training forces the shared backbone to learn object motion and contact geometry from broad video data. At the same time, direct or overlapped action decoding removes the hundreds of milliseconds of waiting time that would otherwise stall closed-loop physical control.
4. **The Hard Limit It Hits (`waiting_or_movement` — Waiting or Movement Limit):** Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. Physical robots operate under strict millisecond control clocks. Waiting for a heavy world simulator to render future frames before every joint command turns small contact slips into dropped objects or collisions.
5. **What Test Proves It Wrong (Disproof Test):** If a World-Action Model. That skips visual rollout at test time drops to the exact same success rate as a pure action-only VLA on novel objects. Or if imagine-then-act at 810 ms beats direct 190 ms control on fast dynamic catches. Then decoupling test-time imagination is not preserving the physical gain.

#### 3-Lens Triangulation

- **Academia:** Spatial world modeling separates explicit 3D/4D physical state (pointmaps, 3D Gaussian splats, persistent point tracks as in PointWorld) from 2D rendering. At the same time, robotics research distinguishes Vision-Language-Action (VLA) policies from joint World-Action Models (WAMs) that co-train future visual/spatial prediction with motor actions. Highlighting the sharp training-vs-deployment latency split (e.g., Fast-WAM 190 ms direct action vs. 810 ms imagine-then-act).
- **Industrial Lab:** Labs are rapidly converging on joint World-Action Models (DreamZero, UWM, DreamDojo, Fast-WAM, LingBot-VA) and native 3D spatial generators (World Labs Marble, PointWorld). As a result, robots learn physics from abundant video while still emitting closed-loop actions at 7 Hz or faster.
- **Industry:** Warehouse and manipulation teams hit a hard deployment wall when multi-step video imagination adds hundreds of milliseconds of control lag. This pushes production stacks toward joint world-action training with overlapped or direct action decoding at runtime.
- **Gap Diagnosis:** Joint world-action pretraining transfers rich physical dynamics from unlabeled video. However, imagining full high-resolution future frames inside the live robot control loop violates real-time latency budgets unless visual imagination is decoupled. Overlapped, or compressed into lightweight 3D point flows.

## 3. Course Anchors & SHA-256 Source Pins

| Subtopic | Anchor Repository | Anchor Path | SHA-256 Hash |
| --- | --- | --- | --- |
| Receding-Horizon Control with Learned World Models | `stanford-aa203-optimal-learning-control-concepts-research` | `analysis/lectures/11.md` | `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd` |
| Generative Diffusion for Multimodal Robot & Media Control | `stanford-course-concepts-research` | `analysis/lectures/cme296-01.md` | `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084` |
| Compounding Error & Distribution Shift in Imitation Learning | `stanford-aa203-optimal-learning-control-concepts-research` | `analysis/lectures/15.md` | `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b` |
| Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models | `upenn-cis6280-world-models-concepts-research` | `analysis/why-ladder/l06-jepa-masked-latent-prediction.json` | `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0` |
| Autoregressive Video World Models: Self Forcing & Fast Flow Sampling | `upenn-cis6280-world-models-concepts-research` | `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json` | `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36` |
| 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs) | `upenn-cis6280-world-models-concepts-research` | `analysis/why-ladder/l18-robotics-vla-world-action-models.json` | `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f` |

## 4. What This Document Does Not Show

- **Review Status (`claims_allowed: false`):** All subtopics stay in `draft_awaiting_meaning_review` status until a human completes Meaning Review.
- **Scope Boundary:** This document reports only pinned fields in `frontier-landscape.json`. It does not invent benchmark numbers, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each mechanism holds only when its stated condition is met. Run the listed disproof test before relying on it in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
