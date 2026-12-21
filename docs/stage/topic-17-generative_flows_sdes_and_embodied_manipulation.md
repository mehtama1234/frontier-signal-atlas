---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Flow Matching, SDEs & Contact-Rich Embodied Robotics
## Topic 17 — A Zero-Background, First-Principles Keynote

- **4** source-pinned frontier subtopics | **3** hard physical and information walls
- Anchored in `mit-6s184`, `mit-64210`, and `mit-68210`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`review_status: draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 17. Today we trace how modern generators build sharp media in few steps and how real robots grab, push, and balance without jamming or falling. Every explanation starts from zero background. -->

---

# Start From Zero: Moving From Noise to Physical Action

- Generative programs turn random numbers into a sharp image or robot movement plan across repeated small steps.
- Curved paths force 50 to 100 slow steps; straight paths reach the target in 4 to 15 steps.
- Real robots face a second wall: cameras always carry 2 mm errors, and solid objects never yield.
- Averaging two valid paths (-10 cm and +10 cm) sends a robot straight into an obstacle at 0 cm.
- Safe physical systems pair straight paths, full action plans, soft force caps, and momentum-aware recovery proofs.

<!-- Speaker Notes: Both media generators and physical robots trace paths through space. Straight paths cut waiting time on chips. Choosing one clean path and capping contact force stops crashes and broken parts. -->

---

# 1. Straight Paths Cut Generation Steps
## Straight Optimal-Transport Flows & Few-Step Generative Sampling

- **Problem:** Curved paths bend at every step, forcing 50 to 100 full chip passes per sharp image.
- **What Changes:** Train straight velocity lines inside compact number grids instead of curved random-walk schedules.
- **Concrete Math:** Moving from 0 to 100 takes 4 straight steps of +25, versus 50 curved steps of size 2.
- **Why It Works:** Steady speed along straight lines keeps big steps accurate, cutting passes from 80 down to 8.
- **Hard Limit:** `waiting_or_movement` (`deploying`) — every extra step multiplies chip memory reads, waiting time, and energy cost.
- **Disproof Test:** Falsified if a 4-step straight solver shows higher error than a 50-step curved schedule on non-crossing paths.
- **Evidence Pin:** `mit-6s184-flow-matching-diffusion-concepts-research` · `sha256: 195b38f24488405dff439f37277e067dd61f64993118aa76a3165a0f8a2375aa`

*Visual Cue: 2.5D Isometric Cutaway — Long Curved 80-Step Track vs. Direct 8-Step Straight Velocity Track Between Noise and Target Grid.*

<!-- Speaker Notes: Every step runs the full network again. When direction curves sharply, big jumps miss the target. Straight paths hold direction steady so 4 to 15 large steps land cleanly, unless crossing training paths still force a bend. -->

---

# 2. Sample One Clean Plan Instead of Averaging
## Multimodal Action-Chunk Policies for Dexterous Manipulation

- **Problem:** When human demonstrations go both left and right around a post, predicting the average move crashes straight ahead.
- **What Changes:** Draw a full multi-step movement plan from a learned distribution instead of predicting one average move per frame.
- **Concrete Math:** Averaging -10 cm (left) and +10 cm (right) yields 0 cm, driving straight into the center post.
- **Why It Works:** Sampling one 8-step sequence commits cleanly to the -10 cm path or the +10 cm path without blending.
- **Hard Limit:** `information` (`inflecting`) — collapsing two valid branches into one average destroys the separation between safe choices.
- **Disproof Test:** Falsified if plain squared-error averaging matches multi-choice plan sampling on a two-way branching obstacle task.
- **Evidence Pin:** `mit-64210-robotic-manipulation-concepts-research` · `sha256: fee30753503fab686f4fbe82b9e0e6f365fbfebe5236aeeb893a258a3e3b653e`

*Visual Cue: 2.5D Isometric Cutaway — Robot Arm Choosing One Clean Left or Right Action Plan Around a Central Block Instead of Averaging Into It.*

<!-- Speaker Notes: Real physical tasks often have multiple valid paths. Plain averaging fails whenever two safe paths sit on opposite sides of an obstacle. If a task only has one rail path, plain averaging still reacts faster. -->

---

# 3. Soft Force-Limiting Control Under Contact
## Impedance Compliance & Friction-Cone Force Closure Under Contact

- **Problem:** Rigid millimeter position commands turn tiny 2 mm camera errors into massive jamming forces against solid surfaces.
- **What Changes:** Command programmable soft spring-damper force limits and check opposing grip friction angles instead of stiff coordinates.
- **Concrete Math:** A 2 mm error at 50,000 N/m creates 100 N of jamming force; lowering stiffness to 500 N/m caps force at 1 N.
- **Why It Works:** Capping push force to stiffness times error cuts impact 100x, while verified friction angles stop slip ejection.
- **Hard Limit:** `boundary_constraint` (`deploying`) — solid walls never yield, so tiny camera noise becomes destructive under stiff commands.
- **Disproof Test:** Falsified if raising stiff position gain lowers jamming force under 2 mm error, or if gripping outside friction angles stops slip.
- **Evidence Pin:** `mit-64210-robotic-manipulation-concepts-research` · `sha256: 4fa9bb3d84857f682f90c0d29b0158e38cacc0413f60a8ca7d2196d82b4b1c59`

*Visual Cue: 2.5D Isometric Cutaway — Robot Gripper Contacting a Solid Peg With Soft Force-Limiting Joints and Opposing Friction Angles.*

<!-- Speaker Notes: In open empty air, stiff position tracking moves fast and accurately. The moment a gripper touches a rigid surface, a 2 mm error creates 100 N spikes. Soft spring limits and verified friction angles prevent jammed pegs and dropped parts. -->

---

# 4. Cooperating With Momentum & Proving Recovery
## Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation

- **Problem:** Weak motors cannot overpower gravity directly, and random test runs can never prove safety across every possible push.
- **What Changes:** Pump natural swing energy, solve all path points together, and certify a continuous safe recovery rim.
- **Concrete Math:** A 4 N·m motor stalls against 10 N·m gravity statically, yet 3 timed swings add 4 + 4 + 4 = 12 N·m to reach the top.
- **Why It Works:** Pumping momentum bypasses torque caps, joint path solving stops step-by-step drift, and energy-bowl bounds prove recovery across continuous states.
- **Hard Limit:** `boundary_constraint` (`deploying`) — motor torque ceilings and battery limits block brute-force static control.
- **Disproof Test:** If real friction or payload mass differs sharply from the equations, the certified safe rim shrinks and trajectories escape.
- **Evidence Pin:** `mit-68210-underactuated-robotics-concepts-research` · `sha256: f237a3f1559fc0cfac8c6cdbd2d58a0debb975a8222cfbe519ab5e2eae1be6b8`

*Visual Cue: 2.5D Isometric Cutaway — Underactuated Swing-Up Trajectory Inside a Certified Safe Recovery Energy Rim.*

<!-- Speaker Notes: Brute-force motors waste battery and still hit torque walls. Pumping natural swings lets lighter hardware move dynamically. Energy-bowl checks certify infinitely many disturbed starting states inside one safe rim, until a gust pushes past motor limits. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All four subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Uncalibrated Hardware Guarantees:** Certified recovery basins and contact force bounds depend on accurate physical friction and mass parameters.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `mit-6s184-flow-matching-diffusion-concepts-research`
  - `mit-64210-robotic-manipulation-concepts-research`
  - `mit-68210-underactuated-robotics-concepts-research`

<!-- Speaker Notes: Keep the evidence boundary clear. These mechanisms capture straight paths, full action plans, soft contact, and energy-rim recovery. Live physical calibration and human meaning review remain mandatory before production sign-off. Thank you. -->
