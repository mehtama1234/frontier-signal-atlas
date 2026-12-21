---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Physical AI, Control & World Models
## A Zero-Background, First-Principles Stage Keynote

- **Topic 03** | **6** source-pinned frontier subtopics
- **Hard Limits Hit:** Feedback/Delay (2) · Information (1) · Sample Support (1) · Incentive/Proxy Gap (1) · Waiting/Movement (1)
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 3: Physical AI, Control, and World Models. Here we examine what changes when an AI program leaves text chat and controls real motors, vehicles, or interactive 3D worlds. Every slide uses direct physical mechanisms, real SHA-256 pins, and clear disproof tests. -->

---

# Start From Zero: Acting Inside a Moving Physical World

- A robot arm or driving system must predict what happens next before moving a motor.
- Unlike text chat, every physical action permanently changes the state the system faces next.
- A tiny mistake on step one pushes the hardware into an unpracticed position on step two.
- Waiting too long to compute a plan lets gravity, momentum, or contact slips cause crashes.
- Safe physical systems measure real state often, preserve multi-choice options, and skip irrelevant background noise.
- Fast execution requires separating slow world-physics training from millisecond live motor commands.

<!-- Speaker Notes: Start from zero background. In physical environments, errors do not stay isolated to one sentence. They compound through real physics and strict millisecond clocks, which is why control, video world models, and robotics hit five distinct hard limits. -->

---

# 1. Receding-Horizon Control with Learned World Models

- **Problem:** How can a robot react to live disturbances without pre-solving every possible state in advance?
- **What Changes:** The controller measures live state, plans N short steps ahead, runs only step one, and immediately replans.
- **Why It Works:** Re-anchoring every short plan to fresh measurements injects real feedback while terminal safety sets block dead-end moves.
- **Hard Limit:** `feedback_or_delay` — Frequent replanning bounds physical drift between ticks before disturbances push hardware past safety margins.
- **Disproof Test:** Doubling replanning rate and tightening terminal sets still hits infeasible states, showing model mismatch rather than delay.
- **Evidence Pin:** `stanford-aa203-optimal-learning-control-concepts-research :: analysis/lectures/11.md` · SHA-256 `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Live Sensor Reading → Short N-Step Plan Window → Single Executed Motor Step → Next Measurement Loop.*

<!-- Speaker Notes: Receding-horizon control trades away global precomputation for fast local replanning. It breaks immediately if solving one short plan takes longer than the time the system needs to stay inside its safe operating margin. -->

---

# 2. Generative Diffusion for Multimodal Robot & Media Control

- **Problem:** How can a program generate crisp actions or images without averaging two valid choices into one bad choice?
- **What Changes:** Training adds known noise levels and learns to remove noise step by step, starting generation from pure static.
- **Why It Works:** Small local noise-removal steps preserve separate valid action paths instead of blending left and right moves into a collision.
- **Hard Limit:** `information` — Gradual noise removal recovers multi-peaked structure encoded in data without collapsing distinct modes into an average.
- **Disproof Test:** A deterministic sampler collapses valid choices into blurry blends even with more steps, showing missing conditioning information.
- **Evidence Pin:** `stanford-course-concepts-research :: analysis/lectures/cme296-01.md` · SHA-256 `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Pure Static Block → Sequential Noise-Removal Gates → Distinct Sharp Action Branches.*

<!-- Speaker Notes: When a robot can go either left or right around an obstacle, simple averaging drives straight into the middle. Step-by-step noise removal commits to one valid path at a time, though live control often needs faster jump rules. -->

---

# 3. Compounding Error & Distribution Shift in Imitation Learning

- **Problem:** Why does a robot copying flawless expert runs still drift off course and crash when left alone?
- **What Changes:** Engineers collect corrective labels on drifted states the learner actually visits and use multi-peaked action models.
- **Why It Works:** Adding recovery examples on off-track states teaches the controller to steer back before small slips snowball.
- **Hard Limit:** `sample_support` — Without training coverage around drifted edges, tiny errors compound quadratically with run length.
- **Disproof Test:** Adding more flawless expert runs cuts drift crashes as fast as adding corrective labels on drifted states.
- **Evidence Pin:** `stanford-aa203-optimal-learning-control-concepts-research :: analysis/lectures/15.md` · SHA-256 `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — Narrow Expert Track → Drifted Learner Path → Corrective Recovery Arrows Back to Support.*

<!-- Speaker Notes: Perfect demonstrations never show how to recover from a mistake. Once a cloned controller slips slightly outside the expert track, it enters unmapped territory where errors multiply rapidly unless recovery states are explicitly sampled. -->

---

# 4. Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models

- **Problem:** Why does predicting every raw video pixel often make a robot worse at planning its next move?
- **What Changes:** The model encodes scenes into compact feature summaries and predicts future summaries directly instead of reconstructing raw pixels.
- **Why It Works:** Dropping unpredictable shadows and background clutter focuses model capacity on controllable object motion and contact states.
- **Hard Limit:** `incentive_or_proxy_gap` — Pixel-squared error spends most loss weight on irrelevant background variance instead of small contact regions.
- **Disproof Test:** Adding random background textures drops a latent planner's success rate as sharply as a pixel-reconstruction planner.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l06-jepa-masked-latent-prediction.json` · SHA-256 `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Cluttered Camera Frame → Compact Feature Encoder → Direct Latent Transition Predictor.*

<!-- Speaker Notes: Raw pixel reconstruction is a mismatched proxy for physical control because shifting background clutter dominates pixel error. Latent prediction fixes this proxy gap, unless the compact summary accidentally discards a tiny critical detail such as a thin wire. -->

---

# 5. Autoregressive Video World Models: Self Forcing & Fast Flow Sampling

- **Problem:** Why do video simulators that look sharp for one second dissolve into blurry chaos under live steering?
- **What Changes:** Training rolls out the model's own imperfect frames (Self Forcing) and distills fifty slow steps into few-step flow jumps.
- **Why It Works:** Practicing on its own flawed frames teaches early drift recovery, while few-step jumps cut per-frame wait times.
- **Hard Limit:** `feedback_or_delay` — Uncorrected frame errors compound across steps, while multi-second rendering stalls live interactive steering.
- **Disproof Test:** A Self-Forcing few-step model collapses at the exact same rollout step as a teacher-forced baseline of equal size.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json` · SHA-256 `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Generated Frame Loop → Self-Forcing Error Correction → Few-Step Fast Flow Output.*

<!-- Speaker Notes: Teacher forcing trains a video model only on spotless ground-truth past frames, leaving it helpless when its own live frames contain slight flaws. Self Forcing plus few-step flow distillation attacks both error pile-up and frame delay at once. -->

---

# 6. 3D/4D Spatial Worlds & Real-Time World-Action Models (WAMs)

- **Problem:** How can a robot learn physics from abundant video without becoming too slow to catch slipping objects?
- **What Changes:** World-Action Models co-train future 3D or video prediction with motor actions, then skip visual rendering during live execution.
- **Why It Works:** Shared future-prediction training builds contact physics from broad video, while direct action decoding removes live rendering wait times.
- **Hard Limit:** `waiting_or_movement` — Robots run on strict millisecond clocks, so waiting 810 ms for rendered frames turns slips into drops.
- **Disproof Test:** Skipping live visual rollout drops success to an action-only baseline, or 810 ms render-then-act beats 190 ms direct control.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l18-robotics-vla-world-action-models.json` · SHA-256 `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Shared Video-Physics Training Backbone → Fast 190 ms Direct Motor Output Path.*

<!-- Speaker Notes: World-Action Models split training time from live reaction time. They use abundant video during training to learn object motion and contact, then bypass heavy frame rendering at run time so motor commands arrive within strict millisecond budgets. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All six subtopics stay in `draft_awaiting_meaning_review` until human sign-off.
- **No Live Robot Fleet Safety Certification:** Latency figures such as 190 ms vs. 810 ms come from pinned literature summaries, not attached hardware.
- **No Long-Horizon Memory Guarantee:** Fast frame models still fail when key objects leave the camera view for extended periods.
- **Pinned Anchor Repositories:** `stanford-aa203-optimal-learning-control-concepts-research`, `stanford-course-concepts-research`, and `upenn-cis6280-world-models-concepts-research`.

<!-- Speaker Notes: Always close by naming what the slides do not prove. Physical control still demands real hardware testing, persistent 3D memory for hidden objects, and human review before any claim leaves claims_allowed: false. Thank you. -->
