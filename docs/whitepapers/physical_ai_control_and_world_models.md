# Physical AI, Control & World Models

> **Topic ID:** `physical_ai_control_and_world_models` | **Subtopics:** 6 | **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98037e067f7784670a28867795ab0a0a6d961d30cff3c79744`)

## 1. Plain-Language Big Picture

This whitepaper breaks down **Physical AI, Control & World Models** across **6 pinned frontier subtopics**.
Instead of repeating marketing claims, each subtopic climbs a 5-rung Why-Ladder until it hits a physical, data, time, or incentive limit.
Across this topic, the binding limits are: `information` (1), `waiting_or_movement` (1), `feedback_or_delay` (2), `incentive_or_proxy_gap` (1), `sample_support` (1).
Current maturity mix: `bottlenecked`: 1, `deploying`: 1, `emerging`: 1, `inflecting`: 3.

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

1. **Why It Is a Problem:** How can a robot react to surprises in real time without pre-solving every possible situation in advance?
2. **Plain-Language Answer:** Look a few steps ahead from where you are right now. Pick a short plan that respects every physical limit. Take only the first step and throw the rest away. Measure where you landed, because wind or slip causes drift. Then build a fresh plan from that real spot. To stay safe over time, every short plan must end inside a buffer zone where another legal step always exists.
3. **Why It Is Hard (Answer-Changing Condition):** This loop breaks if solving one short plan takes longer than the time before the system drifts past its safe buffer, or if the predictor misjudges where the next step lands.
4. **What Changed (Solution Approach):** Instead of precomputing a full closed-loop policy over every possible state or committing blindly to one open-loop plan, the controller measures the live state, solves a constrained finite-horizon plan over the next N steps, applies only the first action, discards the rest, and replans from the new measurement.
5. **Why the Mechanism Works:** Re-anchoring every short plan to the newly measured state injects fresh real-world feedback at every tick without paying the exponential cost of solving for a global policy across the whole state space, while explicit terminal sets keep the horizon from steering into a state with no legal future move.
6. **Why That Matters & Fundamental Limit (`feedback_or_delay`):** Physical systems face disturbances, sensor lag, and tight actuator bounds; closing the loop through frequent replanning bounds how far reality can drift between corrections before a safety margin runs out.
7. **Simple Everyday Picture:** Picture walking through a crowded train station: you look ahead five paces, pick a path around moving people, take only the first step, look up again to see who moved, and immediately plan a fresh five-pace path from where your foot actually landed.
8. **Disproof Test:** If a receding-horizon controller with a learned dynamics model keeps hitting infeasible planning steps or crossing safety boundaries even when the replanning rate is doubled and the terminal set is tightened, then model mismatch or unmodeled disturbances—not feedback delay—is the binding failure.

#### 3-Lens Triangulation

- **Academia:** Control theory formalizes model predictive control as repeated short-horizon open-loop optimization with terminal costs and control-invariant sets that guarantee persistent feasibility and stability, alongside backward reachable tubes that score the worst safety margin along an entire path rather than only its endpoint.
- **Industrial Lab:** Frontier robotics and autonomous-driving labs replace hand-written physics equations inside the short-horizon planner with learned neural world models and approximate reachability filters, trying to keep real-time replanning fast enough for high-dimensional state spaces where grid solvers fail.
- **Industry:** Chemical plants, industrial manipulators, drones, and autonomous vehicle stacks deploy receding-horizon controllers because explicit state and actuator bounds can be enforced directly, yet teams still wrap learned predictors inside conservative fallback controllers whenever solver time or model mismatch spikes.
- **Gap Diagnosis:** Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invariance assumptions that guarantee a next feasible plan exists, leaving a gap between fast high-dimensional planning and hard safety certificates.

### 2.2 Generative Diffusion for Multimodal Robot & Media Control

- **Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-course-concepts-research` -> `analysis/lectures/cme296-01.md`
- **Source SHA-256:** `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** How can a computer create a crisp new picture or robot move from pure static without averaging good choices into a bad one?
2. **Plain-Language Answer:** Take clean examples and spoil them with known amounts of noise. Train a learner to look at a grainy example, check how noisy it is, and guess the exact noise that was added. To make something new, start from pure static and peel away the guessed noise step by step. Different random starts lead to different crisp results instead of one blurry blend.
3. **Why It Is Hard (Answer-Changing Condition):** If taking hundreds of tiny steps is too slow for a live task, you must switch to a fixed no-noise jump rule that skips most steps without losing sharp detail.
4. **What Changed (Solution Approach):** Instead of predicting a single clean image or a single averaged robot action in one pass, the model adds known amounts of random noise during training, learns to guess the added noise at any corruption level, and generates outputs by starting from pure static and peeling away noise step by step.
5. **Why the Mechanism Works:** Breaking a complex high-dimensional generation problem into many small local noise-removal steps turns an intractable global density calculation into a simple regression at each noise level, preserving distinct valid modes instead of blurring them together.
6. **Why That Matters & Fundamental Limit (`information`):** Real images and physical demonstrations contain rich, multi-peaked structure with no simple closed-form formula; gradual noise removal recovers the fine detail encoded in the training data without forcing a single average answer.
7. **Simple Everyday Picture:** Picture a sculptor chipping away a rough block of stone in small passes: each pass removes a thin layer of unwanted rock based on how rough the block still looks, gradually revealing one clear statue rather than mushing ten statues into one lump.
8. **Disproof Test:** If a deterministic few-step sampler collapses distinct valid modes into blurry blends or fails to match full-chain quality even as the step budget increases, then the training noise schedule or conditioning signal lacks the information needed to separate those modes.

#### 3-Lens Triangulation

- **Academia:** Generative modeling theory shows that corrupting clean samples with scheduled Gaussian noise allows a single-jump closed-form forward step, reducing an intractable path-sum likelihood bound into a simple squared-error noise-prediction objective and deterministic step-skipping samplers like DDIM.
- **Industrial Lab:** Vision and robotics labs extend iterative denoising and flow matching from images to continuous action chunks, letting a single policy represent multi-peaked human demonstrations without collapsing onto unsafe averages while cutting sampling passes via deterministic solvers.
- **Industry:** Media studios deploy accelerated diffusion models in production pipelines, while robotics teams pilot visuomotor diffusion policies in bimanual manipulation workcells where multi-step inference latency must be amortized by predicting short action chunks.
- **Gap Diagnosis:** Iterative denoising preserves multi-modal structure that single-pass regression destroys, yet every extra refinement pass adds wall-clock delay; deterministic skipping and action chunking narrow the latency gap but trade off fine-grained reactivity when scenes change mid-chunk.

### 2.3 Compounding Error & Distribution Shift in Imitation Learning

- **Maturity:** `bottlenecked` | **Fundamental Limit:** `sample_support` (Sample Support Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `stanford-aa203-optimal-learning-control-concepts-research` -> `analysis/lectures/15.md`
- **Source SHA-256:** `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why does a robot that copies an expert almost perfectly on recorded examples still drift off course and crash when left on its own?
2. **Plain-Language Answer:** When you copy a flawless expert, every recording stays neatly on the center path. On its own, the learner makes a tiny slip that nudges it toward the edge. The expert never visited that edge, so the learner has never seen how to recover. One small slip causes a bigger drift on the next step, and mistakes snowball fast. Teaching the learner how to recover from off-path spots fixes the gap.
3. **Why It Is Hard (Answer-Changing Condition):** If the task has two equally good paths around an obstacle, corrective edge examples alone are not enough—you also must stop averaging left and right choices into a straight-ahead crash.
4. **What Changed (Solution Approach):** Instead of training a cloned controller solely on flawless expert runs with a single squared-error fit, engineers collect corrective labels on states the learner itself visits (via DAgger or off-center camera shifts) and switch to multi-peaked action models.
5. **Why the Mechanism Works:** Labeling states along the learner's own drifted trajectories puts recovery actions directly into the training set so small slips get steered back toward familiar ground instead of snowballing into unseen territory.
6. **Why That Matters & Fundamental Limit (`sample_support`):** A learner cannot infer how to recover from off-track states that never appeared in the demonstrations; without sample coverage around the edges of the expert path, errors compound quadratically with run length.
7. **Simple Everyday Picture:** Picture learning to ride a bicycle by watching a pro ride in a dead-straight line: the first tiny wobble leans you sideways into a tilt the pro never showed, so you have no idea how to steer back upright unless someone teaches you how to recover from wobbles.
8. **Disproof Test:** If adding more flawless expert runs reduces long-horizon drift failures just as fast as adding interactive recovery interventions at the learner's own drifted states, then state-coverage shift is not the primary bottleneck.

#### 3-Lens Triangulation

- **Academia:** Imitation-learning theory proves that plain behavior cloning violates independent-data assumptions because each small action error shifts the next visited state off the expert manifold, causing cumulative errors to grow quadratically with horizon length unless interactive corrective labeling like DAgger supplies on-policy recovery data.
- **Industrial Lab:** Robot-learning labs pair multimodal generative policies and action chunking with human-gated interventions, off-center multi-camera augmentation, and goal-conditioned relabeling to populate recovery states without crashing expensive hardware.
- **Industry:** Warehouse and autonomous-driving deployments hit a stubborn long-tail bottleneck where collecting more flawless teleoperation runs barely reduces rare drift failures, forcing fleets to invest heavily in human-in-the-loop takeover logging and corrective shadow testing.
- **Gap Diagnosis:** Recording flawless demonstrations only thickens coverage where the policy already succeeds; bridging the gap requires deliberate coverage of off-track recovery states, which remains costly and dangerous to gather at scale in physical environments.

### 2.4 Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models

- **Maturity:** `inflecting` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l06-jepa-masked-latent-prediction.json`
- **Source SHA-256:** `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why does trying to predict every tiny pixel of a video often make a robot worse at planning its next move?
2. **Plain-Language Answer:** A camera frame is packed with shifting noise like shadows, glare, and background motion that your move cannot change. If a planner tries to predict every dot, it wastes its focus on that noise instead of the object it touches. Predicting a short summary of the scene fixes this focus problem. The catch is a lazy shortcut: the model could turn every scene into the same blank summary so every guess matches. Extra balance rules block that blank shortcut while keeping the summary small.
3. **Why It Is Hard (Answer-Changing Condition):** This advantage flips if the summary drops a tiny detail that matters for the task, such as a thin wire or a slight tilt before a cup tips over.
4. **What Changed (Solution Approach):** Instead of decoding every predicted future frame back into raw pixels, the world model encodes both current and future observations into a compact feature summary and predicts the future summary directly, using an exponential-moving-average target encoder or distributional regularizer to stop the encoder from outputting a constant.
5. **Why the Mechanism Works:** Predicting in feature space drops unpredictable surface noise like shifting shadows or background foliage so model capacity concentrates on the controllable object motion and contact states that actually change task outcomes.
6. **Why That Matters & Fundamental Limit (`incentive_or_proxy_gap`):** Pixel-level reconstruction is a misaligned proxy for control: spending almost all loss weight on irrelevant background variance starves the small spatial regions where actions and contacts actually happen.
7. **Simple Everyday Picture:** Picture a coach sketching a soccer play on a whiteboard with moving magnets instead of painting every blade of grass and every fan in the stadium: keeping only player positions lets the team test ten plays in a minute.
8. **Disproof Test:** If adding high-variance random background textures causes a latent joint-embedding planner's success rate to drop just as sharply as a pixel-reconstruction planner of equal capacity, then the latent objective is not filtering out irrelevant pixel variance.

#### 3-Lens Triangulation

- **Academia:** Representation-learning theory shows that pixel-space squared error weights high-variance background clutter far more heavily than small contact changes (up to roughly 90x in manipulation tasks), motivating joint-embedding predictive architectures (JEPA) paired with explicit anti-collapse regularizers such as EMA teachers, VICReg, and SIGReg 1D Gaussian projections.
- **Industrial Lab:** Frontier labs split between pixel-generative video simulators and latent-space predictors such as V-JEPA 2, DINO-WM, and LeWorldModel, demonstrating that action-conditioned planning in frozen or jointly regularized feature spaces avoids wasting capacity on leaves, shadows, and texture flicker.
- **Industry:** Embodied-AI and robotics teams favor compact latent predictors for fast receding-horizon planning on edge hardware, yet still need pixel-level or 3D renderers when human operators must inspect imagined rollouts or verify subtle object contacts visually.
- **Gap Diagnosis:** Latent prediction eliminates the pixel-reconstruction proxy mismatch, but introduces its own collapse and planner-exploitation risk whenever an uncalibrated feature space hides a physically fatal contact event behind a smooth latent vector.

### 2.5 Autoregressive Video World Models: Self Forcing & Fast Flow Sampling

- **Maturity:** `inflecting` | **Fundamental Limit:** `feedback_or_delay` (Feedback or Delay Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json`
- **Source SHA-256:** `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** Why do video simulators that look sharp for one second often melt into blurry chaos when you steer them live?
2. **Plain-Language Answer:** Most video models practice by guessing the next frame from a spotless real past frame. When you steer them live, each new frame has to rely on the model's own slightly flawed last frame. Tiny mistakes stack up into runaway drift because the model never practiced recovering from its own flaws. Making the model practice on its own live rollouts teaches it to catch drift early. Cutting fifty slow polish steps down to a few fast jumps also removes the long wait between actions.
3. **Why It Is Hard (Answer-Changing Condition):** Even a fast model that catches its own visual drift still fails if it has no memory of objects that left the screen ten seconds earlier.
4. **What Changed (Solution Approach):** Instead of training a video generator only on clean ground-truth past frames and running fifty denoising steps per frame, interactive world models train on their own autoregressively rolled-out frames (Self Forcing / Self-Forcing++) while distilling multi-step trajectories into few-step flow maps or distribution-matched generators.
5. **Why the Mechanism Works:** Exposing the model to its own imperfect past frames during training teaches it to correct small drift before errors compound, while collapsing dozens of iterative refinement steps into a handful of direct jumps cuts per-frame latency enough for live action feedback.
6. **Why That Matters & Fundamental Limit (`feedback_or_delay`):** Interactive control cannot wait seconds per frame, and any tiny error left uncorrected compounds over consecutive generated frames until the imagined world dissolves into artifacts.
7. **Simple Everyday Picture:** Picture learning to balance a broomstick on your palm: studying still photos of a perfectly upright broom will not save you once it tilts, so you must practice catching your own wobbles in real time before the tilt runs away.
8. **Disproof Test:** If a video world model trained with Self Forcing and few-step flow distillation still drifts into unrecognizable frames at the exact same rollout step as a teacher-forced baseline of equal size, then exposure bias was not the main cause of rollout collapse.

#### 3-Lens Triangulation

- **Academia:** Formal analysis of autoregressive video generation isolates two coupled bottlenecks: exposure bias under teacher forcing (where feeding clean ground-truth prefixes during training leaves the model uncalibrated to its own noisy rollout errors) and multi-step ODE/SDE sampling latency, driving Diffusion Forcing, Self Forcing, Causal Forcing, MeanFlow, and distribution-matching distillation (DMD/Drifting).
- **Industrial Lab:** Interactive video world models such as Genie, GAIA-4, and Self-Forcing++ combine causal KV-cached chunk generation with few-step flow maps and rolling self-rollout supervision so generated worlds respond to user or robot actions in real time over long horizons.
- **Industry:** Simulation and gaming studios want sub-100 ms interactive frame generation that remains visually coherent for minutes, yet production rollouts still degrade in fine physics, memory persistence, and rare corner cases once the rollout exceeds the training horizon.
- **Gap Diagnosis:** Self Forcing and few-step flow distillation narrow the training-test rollout gap and cut sampling latency by an order of magnitude, but distribution-matching teachers still bound physical accuracy to whatever short-horizon dynamics the teacher captured.

### 2.6 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs)

- **Maturity:** `emerging` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)
- **Course Anchor:** `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/l18-robotics-vla-world-action-models.json`
- **Source SHA-256:** `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f`

#### 5-Whys First-Principles Breakdown

1. **Why It Is a Problem:** How can a robot learn physics from watching videos without becoming too slow to catch a slipping object in real time?
2. **Plain-Language Answer:** Robot action logs are scarce, while videos of how objects move are abundant. A robot can practice predicting how a scene changes next while learning how to move at the same time. That shared practice builds a strong feel for weight, shape, and push. But if the robot stops to imagine a full future movie before every tiny hand move, the delay makes it react too late. Keeping the shared practice during training while letting the hand react directly during live work avoids that delay.
3. **Why It Is Hard (Answer-Changing Condition):** Direct fast reaction stops being enough when a task needs multi-step lookahead around obstacles, where slow planning or a lightweight 3D map must step back in.
4. **What Changed (Solution Approach):** Instead of training a robot policy only on scarce teleoperated action labels (VLA) or waiting for a slow video simulator to imagine every future frame before moving, World-Action Models jointly train future 3D/video prediction and action generation—then skip or overlap visual generation during live execution.
5. **Why the Mechanism Works:** Joint future-prediction training forces the shared backbone to learn object motion and contact geometry from broad video data, while direct or overlapped action decoding removes the hundreds of milliseconds of waiting time that would otherwise stall closed-loop physical control.
6. **Why That Matters & Fundamental Limit (`waiting_or_movement`):** Physical robots operate under strict millisecond control clocks; waiting for a heavy world simulator to render future frames before every joint command turns small contact slips into dropped objects or collisions.
7. **Simple Everyday Picture:** Picture a tennis player who watches hours of match film during practice to read spin and bounce, then reacts on court in a split second without pausing mid-swing to replay a full slow-motion video in their head.
8. **Disproof Test:** If a World-Action Model that skips visual rollout at test time drops to the exact same success rate as a pure action-only VLA on novel objects, or if imagine-then-act at 810 ms beats direct 190 ms control on fast dynamic catches, then decoupling test-time imagination is not preserving the physical gain.

#### 3-Lens Triangulation

- **Academia:** Spatial world modeling separates explicit 3D/4D physical state (pointmaps, 3D Gaussian splats, persistent point tracks as in PointWorld) from 2D rendering, while robotics research distinguishes Vision-Language-Action (VLA) policies from joint World-Action Models (WAMs) that co-train future visual/spatial prediction with motor actions—highlighting the sharp training-vs-deployment latency split (e.g., Fast-WAM 190 ms direct action vs. 810 ms imagine-then-act).
- **Industrial Lab:** Labs are rapidly converging on joint World-Action Models (DreamZero, UWM, DreamDojo, Fast-WAM, LingBot-VA) and native 3D spatial generators (World Labs Marble, PointWorld) so robots learn physics from abundant video while still emitting closed-loop actions at 7 Hz or faster.
- **Industry:** Warehouse and manipulation teams hit a hard deployment wall when multi-step video imagination adds hundreds of milliseconds of control lag, pushing production stacks toward joint world-action training with overlapped or direct action decoding at runtime.
- **Gap Diagnosis:** Joint world-action pretraining transfers rich physical dynamics from unlabeled video, but imagining full high-resolution future frames inside the live robot control loop violates real-time latency budgets unless visual imagination is decoupled, overlapped, or compressed into lightweight 3D point flows.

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

- **Review Status (`claims_allowed: false`):** All subtopics in this whitepaper are currently `draft_awaiting_meaning_review` and must not be cited as human-approved claims until Meaning Review is recorded.
- **Scope Boundary:** This document reports only the pinned fields in `frontier-landscape.json` and does not invent benchmark scores, hardware timings, or live deployment metrics.
- **Transfer Boundary:** Each subtopic's mechanism holds only when its stated answer-changing condition is respected; run the listed disproof test before relying on the pattern in production.

---

Back to [Whitepaper Index](./INDEX.md) | [Executive Big-Picture Whitepaper](./00-big-picture-frontier-ai-whitepaper.md)
