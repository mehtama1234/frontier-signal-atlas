---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Learned Simulators Speed Up Driving, Weather, and Code Tests Until Physics and Rules Push Back
## Steering-reactive road scenes, 12-hour storm branches, and runnable code checkers hit strict real-world walls

- How driving simulators test rare edge cases without putting test fleets at risk.
- Where learned weather and cell models speed up forecasts while hitting conservation walls.
- How runnable code worlds give reasoning agents exact pass-fail feedback.
- Real deployment economics across automotive, climate, and company software.

<!-- Speaker Notes: Welcome to this session on production world models across driving, weather, and software tasks. Learned predictors are moving into real engineering stacks, yet each field hits a hard limit. All slides remain at claims_allowed: false until human review. -->

---

# Virtual Trials Cut Ten-Million-Mile Road Risk Only When Predictors Obey Geometry, Energy, and Rules

- A world model is a program that predicts what happens next after an action or over time.
- Teams run thousands of virtual trials first instead of risking real cars or waiting hours for supercomputers.
- Suppose a rare road crash happens 1 time in 100,000 miles.
- Gathering 100 real examples would require driving 10,000,000 miles first.
- Three questions separate useful predictors from fragile demos:
 1. How can a self-driving car practice rare hazards absent from road logs?
 2. How can a fast weather program avoid blurring sharp storms into mild averages?
 3. How can a software planner check exact rules instead of trusting smooth text?

<!-- Speaker Notes: Start from zero. A world model predicts the next state of a road, storm, or software task. Its real value depends on handling rare events, obeying physical laws, and catching wrong steps before launch. -->

---

# 1. Steering-Reactive Camera and Laser Simulators Stage Rare Hazards Without Ten Million Road Miles

- **Problem:** A rare hazard occurring 1 time in 100,000 miles needs 10,000,000 miles for 100 logs. Replaying fixed video breaks if the car steers 3 meters left.
- **What Changes:** Teams adapt a broad visual predictor to draw matched camera and 3D laser views controlled by steering, road maps, and text.
- **Why It Works:** Broad training supplies patterns for rare objects, and steering inputs move nearby cars to match the new path.
- **Hard Limit (`sample_support`):** Real road fleets cannot safely drive enough miles to record every rare street emergency.
- **Disproof Test:** If planners trained on synthetic hazards stop-on-error-track tests at the same rate as log-replay planners, synthetic trials fail.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/waymo-world-model-2026.txt` · verified source fingerprint `5a7a4954b1a595a5dc700f960bcc7b5bc8eb895d04f35833d7e34c87c7f8b8b5`

*Visual Cue: 2.5D Isometric Cutaway — Matched Camera + 3D Laser Street Grid Updating Under New Steering Action.*

<!-- Speaker Notes: Replaying old driving video cannot test what happens when a new planner brakes early or swerves left. Steering-controlled multi-sensor predictors stage rare hazards on demand, though exact 3D distance geometry still requires physical track checks. -->

---

# 2. Stepping Twelve Hours Ahead and Sampling Separate Paths Keeps 120-mph Storms Sharp

- **Problem:** A fine-grid solver stepping every 1 minute needs 14,400 steps for 10 days. Simple predictors average two 120 mph storm tracks into one 60 mph breeze.
- **What Changes:** Teams train a multi-scale predictor on decades of weather records to step 12 hours at once (20 steps for 10 days) and draw separate paths.
- **Why It Works:** Larger jumps cut runtimes from hours to minutes, and drawing separate paths keeps sharp storm peaks instead of one flat average.
- **Hard Limit (`boundary_constraint`):** Real air and heat obey strict conservation laws that pure data shortcuts can drift past.
- **Disproof Test:** If a learned weather program breaks energy balance over multi-week runs or fails unseen climate shifts, data jumps alone fail.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/deepmind-gencast-2312.15796.txt` · verified source fingerprint `3ed64ec9cdd29f83bec182ed9ac207f1ad30d050e761e2dd33447c29e82d9531`

*Visual Cue: 2.5D Isometric Cutaway — Multi-Scale Globe Grid → Fast Separate Storm Branches vs. Blurred Average Forecast.*

<!-- Speaker Notes: Stepping 12 hours at a time cuts 10-day forecasts from 14,400 tiny steps to 20 steps. Drawing many separate paths preserves extreme winds. Still, without hard conservation equations, unseen climate shifts need physics checks. -->

---

# 3. Running Five-Line Rule Code Catches Counting Slips That Smooth Prose Plans Hide

- **Problem:** Suppose 4 boxes sit in room A and 3 move out. A text-only planner can write "2 remain" in smooth prose and build 9 broken steps on top.
- **What Changes:** The agent writes runnable code for the domain rules and updates that code whenever real execution disagrees.
- **Why It Works:** Running a 5-line rule computes `4 - 3 = 1` directly and flags illegal moves on step 1 instead of hiding slips in fluent text.
- **Hard Limit (`incentive_or_proxy_gap`):** Smooth prose sounds right even when the tracked numbers break the true rules.
- **Disproof Test:** If an agent using runnable rule code catches no more state bugs than a text-only planner, code grounding adds no gain.
- **Source Pin:** `upenn-cis6280-world-models-concepts-research` · `analysis/why-ladder/l19-llms-code-executable-world-models.json` · verified source fingerprint `81a2757840a207f88993d85d819e0a6c9b33f7a11b7913cbd805291498c4dbc3`

*Visual Cue: 2.5D Isometric Cutaway — Prose Plan Passing Unchecked vs. Runnable Code Checked by Exact Rule Engine.*

<!-- Speaker Notes: When a program grades its own prose plan, smooth wording hides basic counting errors. Turning beliefs into runnable code exposes every mismatch with reality right away, as long as the domain has clear rules. -->

---

# Next 3–5 Years: Hybrid Predictors Pair Learned Speed With Hard Braking, Conservation, and Code Gates

- **Engineering Milestones:** Driving simulators will link matched camera and 3D laser views to real brake physics. Weather tools will add hard energy-balance layers, and software agents will auto-build runnable rule testers.
- **Walls That Move Next:** Steering-controlled video eases rare-event `sample_support` gaps, shifting the wall to 3D contact accuracy and conservation checks (`boundary_constraint`).
- **Measurable Debate Test:** Grade synthetic-trained driving planners on staged closed-track hazards and check multi-week weather runs for energy drift; beating replay-only baselines settles the debate.
- **What Stalls:** Pure visual predictors without 3D laser checks stall on close-range crashes, and pure text planners without runnable code keep dropping basic counts over 10+ steps.

*Visual Cue: 2.5D Isometric Cutaway — Hybrid Learned Predictor + Hard Physics / Code Checker → Certified Vertical Rollout.*

<!-- Speaker Notes: Over the next three to five years, winning vertical world models stop being pure learned predictors and become hybrids. Driving pairs visual predictors with 3D laser geometry, weather adds conservation checks, and software agents pair prose with runnable code rules. Pure visual or text-only shortcuts stall whenever real physical or logical rules bite. -->

---

# Replacing 80% of Ten-Million-Mile Hazard Screening With a $500,000 Simulator Saves $7,500,000

- **Who Pays:** Self-driving fleets, maritime and energy weather desks, logistics insurers, and company software-testing teams pay to cut real-world trial costs and avoid rare disasters.
- **Plain Unit Economics:** Suppose 10,000,000 test miles at $1 per mile cost $10,000,000. Replacing 80% of rare-hazard discovery with a $500,000 simulator saves $7,500,000 while keeping 2,000,000 track miles.
- **Where Durable Value Sits:** Base video models turn into cheap look-alikes; durable advantage sits in proprietary multi-sensor logs, verified physical rule engines, and regulator-accepted safety reports.
- **Concrete Product Wedges:** Teams buy weather ensemble feeds and automated code-rule test test setups, while top autonomous fleets build closed-loop driving simulators tied to their own vehicle logs.

*Visual Cue: 2.5D Isometric Cutaway — $10M Road-Mile Cost vs. $500k Steering-Reactive Simulator + Focused Track Verification.*

<!-- Speaker Notes: Vertical buyers pay for avoided physical risk and faster test cycles, not pretty videos. A ten-million-mile road campaign is far slower and costlier than targeted virtual hazards paired with closed-track checks. Durable companies own the rare-event logs, multi-sensor accuracy check, and hard rule verifiers. -->

---

# Scope Boundary: Draft Simulators Expand Coverage Without Replacing Closed-Track Safety or Conservation Laws

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three vertical subtopics remain in draft awaiting human review pending independent human review.
- **No Closed-Track Safety Certification:** Visual driving predictors expand test coverage but do not replace physical 3D sensor checks or real track tests.
- **No Guaranteed Physical Conservation:** Learned scientific predictors still risk energy or mass drift outside historical weather records.
- **Pinned Anchor Repositories:**
 - `frontier-signal-atlas` (`data/sources/world-models/waymo-world-model-2026.txt`, `deepmind-gencast-2312.15796.txt`)
 - `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/l19-llms-code-executable-world-models.json`)

<!-- Speaker Notes: Every field shows the same limit: learned predictors speed up testing, yet physical safety, conservation laws, and clear rules remain hard gates. All drafts stay at claims_allowed: false until human sign-off. Thank you. -->
