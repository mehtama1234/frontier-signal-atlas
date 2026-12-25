---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Physical AI Survives Only When Short Replanning and Fast Motor Loops Beat Compounding Drift
## How robots, cars, and simulators predict motion and stay safe under millisecond physical clocks

- Why small prediction mistakes snowball faster in physical motion than in text.
- How short planning loops, multi-path action sampling, and compact predictors cut drift.
- Where learned video simulators break contact physics and real-time wait time budgets.
- Commercial openings in warehouse robotics, driving validation, and 3D world models.

<!-- Speaker Notes: Welcome to Physical AI, Control, and World Models. Here we use concrete arithmetic to trace what changes when an AI program controls real motors, vehicles, or interactive 3D worlds. Every slide preserves real verified source fingerprint pins and clear disproof tests. -->

---

# Millisecond Clocks and Solid Contact Turn Two-Centimeter Slips Into Immediate Failures

- A robot arm or vehicle must predict what happens next before moving a motor.
- Every physical move permanently changes the position the system faces on the next tick.
- A `2 cm` slip on step `1` puts the hardware in an unpracticed state on step `2`.
- Waiting `810 ms` to render a preview lets a slipping cup drop before the hand reacts.
- Safe control measures real state often, keeps distinct action choices separate, and drops background clutter.
- Fast execution separates slow video-physics training from millisecond live motor commands.

<!-- Speaker Notes: In physical environments, errors do not stay inside one sentence. They compound through mass, friction, and strict millisecond clocks, hitting five distinct hard limits. -->

---

# Short Ten-Step Replanning Every Tenth of a Second Caps Wind Drift Without Trillion-Entry Tables

- **Problem:** How can a robot react to live disturbances without precomputing every possible state in advance?
- **What Changes:** Instead of precomputing `100^6 = 1` trillion table entries, the controller measures state every `0.1` seconds, plans `10` steps, and runs only step `1`.
- **Why It Works:** If wind nudges a drone `5 cm` sideways, the next `0.1`-second tick measures that offset and replans immediately inside safe limits.
- **Hard Limit:** `feedback_or_delay` — Frequent replanning caps drift between ticks before disturbances push hardware past safety walls.
- **Disproof Test:** Doubling replanning rate and tightening safe end zones still hits illegal states, proving physics mismatch rather than delay.
- **Evidence Pin:** `stanford-aa203-optimal-learning-control-concepts-research :: analysis/lectures/11.md` · SHA-256 `2dfd4cf2bd1406959d3a32f26db6e3c6acd49d35afb56f492ee2abe6acf00bfd` · Maturity: `deploying`

*Visual Cue: 2.5D Isometric Cutaway — Live Sensor Reading → Short N-Step Plan Window → Single Executed Motor Step → Next Measurement Loop.*

<!-- Speaker Notes: step-by-step look-ahead control trades global precomputation for fast local replanning. It breaks immediately if solving one short plan takes longer than the time before the hardware drifts outside its safe zone. -->

---

# Step-by-Step Noise Removal Picks Left or Right Around a Pillar Instead of Averaging Into Zero

- **Problem:** How can a program pick a crisp move without averaging two valid choices into one crash?
- **What Changes:** Training adds known noise levels and learns to peel noise away step by step, starting from random static.
- **Why It Works:** Passing a pillar at `-1 m` (left) or `+1 m` (right) averages to `(-1 + 1) / 2 = 0` (crash); step-by-step noise removal commits cleanly to `-1` or `+1`.
- **Hard Limit:** `information` — Gradual noise removal preserves separate valid peaks instead of collapsing them into one bad average.
- **Disproof Test:** An exact, repeatable sampler still blurs valid choices into averages even with more steps, showing missing input signal.
- **Evidence Pin:** `stanford-course-concepts-research :: analysis/lectures/cme296-01.md` · SHA-256 `7cf681d006e9026c001419d800df765869b7587717ee7c32f8fffa0789bcf084` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Pure Static Block → Sequential Noise-Removal Gates → Distinct Sharp Action Branches.*

<!-- Speaker Notes: When a robot can pass left at minus one meter or right at plus one meter, plain averaging drives straight into zero. Step-by-step noise removal picks one crisp valid branch at a time. -->

---

# Flawless Center-Line Runs Leave Robots Blind Ten Centimeters Off Track Until Recovery Data Arrives

- **Problem:** Why does a robot copying flawless human runs still drift off track and crash when left alone?
- **What Changes:** Engineers record human recovery moves on drifted states (`10 cm` off-center) instead of flawless center-line runs alone.
- **Why It Works:** If center-line error is `1%` per step but off-track error jumps to `20%`, mistakes grow as `steps * steps` until recovery examples teach steering back.
- **Hard Limit:** `sample_support` — Without training examples around drifted edges, tiny slips multiply quadratically with run length.
- **Disproof Test:** Adding more flawless center-line runs cuts drift crashes as fast as adding recovery labels on drifted states.
- **Evidence Pin:** `stanford-aa203-optimal-learning-control-concepts-research :: analysis/lectures/15.md` · SHA-256 `2674bf29e29aadcb71f74b0615c181920980fb3d1470f68a5504fe1c1a91603b` · Maturity: `bottlenecked`

*Visual Cue: 2.5D Isometric Cutaway — Narrow Expert Track → Drifted Learner Path → Corrective Recovery Arrows Back to Support.*

<!-- Speaker Notes: Perfect runs never show how to recover from a mistake. Once a cloned controller slips ten centimeters off track, errors multiply rapidly unless off-track recovery states are recorded. -->

---

# Compact 64-Number Scene Summaries Stop Pixel Predictors From Wasting 99% of Math on Shadows

- **Problem:** Why does predicting every raw camera dot often make a robot worse at planning its next move?
- **What Changes:** The program compresses each camera frame into a `64`-number summary and predicts the next `64` numbers instead of raw image dots.
- **Why It Works:** In a `10,000`-dot frame with `9,900` background shadow dots and `100` cup dots, pixel error wastes `99%` of its weight on irrelevant shadows.
- **Hard Limit:** `incentive_or_proxy_gap` — Raw pixel error rewards predicting background clutter instead of small physical contact points.
- **Disproof Test:** Adding random background textures drops a compact-summary planner's success rate as sharply as a raw-pixel planner.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l06-jepa-masked-latent-prediction.json` · SHA-256 `c16a72202c9bc232ac457d7bfc5e426d105efa48c755531a19263a779e8125c0` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Cluttered Camera Frame → Compact Feature Encoder → Direct Summary Transition Predictor.*

<!-- Speaker Notes: Raw pixel error is a poor score for physical control because shifting background shadows dominate the dot count. Predicting compact scene summaries fixes that gap unless the summary drops a tiny vital object such as a thin wire. -->

---

# Self-Forcing Training and Four-Step Jumps Cut Video Simulator Wait Time From 1,000 ms to 80 ms

- **Problem:** Why do video simulators that look sharp for `1` second dissolve into blurry chaos under live steering?
- **What Changes:** Training feeds the program its own flawed past frames (Self Forcing) and shrinks `50` slow noise-removal passes into `4` fast jumps.
- **Why It Works:** Cutting `50` passes at `20 ms` (`1,000 ms`) down to `4` jumps (`80 ms`) enables live steering, while practicing on flawed frames stops drift pile-up.
- **Hard Limit:** `feedback_or_delay` — Uncorrected frame errors compound across steps, while `1`-second rendering stalls interactive steering.
- **Disproof Test:** A Self-Forcing `4`-step model collapses at the exact same rollout frame as a clean-history baseline of equal size.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l14-fast-sampling-self-forcing-interactive.json` · SHA-256 `3ef669d21f11f8c5d773778cf512f34b43c0f207ffb15e507e884c5b06c7ee36` · Maturity: `inflecting`

*Visual Cue: 2.5D Isometric Cutaway — Generated Frame Loop → Self-Forcing Error Correction → Few-Step Fast Flow Output.*

<!-- Speaker Notes: Training only on spotless recorded frames leaves a video simulator helpless when its own live frames contain slight flaws. Self Forcing plus four-step jumps attack both error pile-up and frame wait time at once. -->

---

# Skipping Live Video Rendering Cuts Robot Reaction Time From 810 ms to 190 ms Before Cups Drop

- **Problem:** How can a robot learn physics from abundant video without becoming too slow to catch slipping objects?
- **What Changes:** World-Action Models train future 3D/video prediction together with motor outputs, then skip video rendering during live runs.
- **Why It Works:** Shared video training teaches object motion, while skipping live rendering cuts reaction time from `810 ms` down to `190 ms` before a slipping object falls.
- **Hard Limit:** `waiting_or_movement` — Robots run on strict millisecond clocks, so waiting `810 ms` for rendered frames turns slips into drops.
- **Disproof Test:** Skipping live visual rollout drops success to an action-only baseline, or `810 ms` render-then-act beats `190 ms` direct control.
- **Evidence Pin:** `upenn-cis6280-world-models-concepts-research :: analysis/why-ladder/l18-robotics-vla-world-action-models.json` · SHA-256 `1e317a6eae024332808b7164b64729a3b1e9be9b8a24c0fdea7aab609cc12e3f` · Maturity: `emerging`

*Visual Cue: 2.5D Isometric Cutaway — Shared Video-Physics Training Backbone → Fast 190 ms Direct Motor Output Path.*

<!-- Speaker Notes: World-Action Models separate training time from live reaction time. They learn contact physics from broad video during training, then bypass heavy frame rendering at runtime so motor commands hit strict millisecond budgets. -->

---

# Over 2027–2031, Sub-200 ms Direct Policies Advance in Factories While Unstructured Homes Stall

- **Sub-200 ms Direct Control:** World-Action Models train on broad video physics, then drop live rendering to hit `190 ms` or faster motor reaction loops.
- **Self-Forcing Simulators:** Interactive simulators compress `50` slow passes (`1,000 ms`) into `4` fast jumps (`80 ms`) while practicing drift repair on their own flawed frames.
- **Persistent 3D Memory:** Online render-and-compare maps cut memory by `90%` (`< 12 GiB` at `600` views), keeping pose drift bounded across longer warehouse runs.
- **What Stalls:** General household robots without off-path recovery data (`10 cm` drifted states) and unverified closed-loop safety in unstructured spaces.
- **Settling Test:** Measure drop and crash rates over `100`-step live runs under wind or slip; clean `3`-second demos do not settle real reliability.

<!-- Speaker Notes: Over the next three to five years, physical AI advances fastest in structured cells where short replanning, fast direct motor outputs, and persistent 3D maps hold. Open-ended home tasks stall wherever recovery data is missing. -->

---

# Factory Buyers Pay for Uptime, Force-Capped Controllers, and Recovery Data — Not Video Demos

- **Who Pays:** Warehouse logistics operators, automotive assembly plants, semiconductor fab handlers, and autonomous vehicle validation teams.
- **Plain Unit Economics:** Suppose `1` factory workcell stops `2` hours per week from dropped parts at `$2,500` per downtime hour (`$260,000` per year). Cutting reaction delay from `810 ms` to `190 ms` and logging off-path recoveries pays back hardware cost in months.
- **Build vs. Buy:** Generic video models turn into cheap look-alikes; durable value sits in force-capped controllers, off-track recovery datasets, and `0 ms` train-only 3D experts.
- **Open vs. Proprietary Lasting Advantages:** Open video models are widely shared; proprietary lasting advantages hold in real contact-force logs, recovery human remote control runs, and certified safety envelopes.
- **Concrete Product Wedges:** Fast-reaction workcell controllers, off-path recovery recording rigs, `80 ms` interactive operator simulators, and online 3D pose-drift monitors.

<!-- Speaker Notes: Factory and fleet buyers pay for uptime and safety, not pretty rendered videos. The durable commercial wedges sit in fast direct controllers, off-path recovery data capture, and strict safety envelopes. -->

---

# What These Physical Control Briefs Do Not Certify — And Where Hidden-Object Memory Still Fails

- **No Human-Approved Production Claims (`claims_allowed: false`):** All six subtopics stay in draft awaiting human review until human sign-off.
- **No Live Robot Fleet Safety Certification:** Timing figures such as `190 ms` vs. `810 ms` come from pinned literature summaries, not attached hardware.
- **No Long-Horizon Memory Guarantee:** Fast frame models still fail when key objects leave the camera view for extended periods.
- **Pinned Anchor Repositories:** `stanford-aa203-optimal-learning-control-concepts-research`, `stanford-course-concepts-research`, and `upenn-cis6280-world-models-concepts-research`.

<!-- Speaker Notes: Always close by naming what the slides do not prove. Physical control still demands real hardware testing, persistent 3D memory for hidden objects, and human review before any claim leaves claims_allowed: false. Thank you. -->
