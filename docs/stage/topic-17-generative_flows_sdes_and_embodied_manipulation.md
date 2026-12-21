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

- Generative models turn random noise into a sharp image or robot movement plan across repeated small steps.
- Curved paths force dozens of slow tiny steps; straight paths reach the target in far fewer passes.
- Real robots also face a second challenge: cameras always have millimeter errors, and solid objects do not yield.
- Averaging two valid paths sends a robot straight into an obstacle, while rigid position commands create huge jamming forces.
- Safe physical systems therefore pair straight flows, multi-step action sampling, force-limiting compliance, and energy-aware stability proofs.

<!-- Speaker Notes: Notice the link between generative math and physical robotics. Both deal with paths through space. In media generation, straight paths cut waiting time. In robotics, choosing one clean path and limiting contact force stops crashes and broken parts. -->

---

# 1. Straight Paths Cut Generation Steps
## Straight Optimal-Transport Flows & Few-Step Generative Sampling

- **Problem:** Curved noise-to-data schedules need 50 to 100 slow neural passes to draw one sharp image or frame.
- **What Changes:** Train linear conditional flow paths inside compressed latent grids instead of curved random diffusion schedules.
- **Why It Works:** Nearly constant speed along straight paths keeps coarse numerical steps accurate, cutting passes down to 4 to 15.
- **Hard Limit:** `waiting_or_movement` (`deploying`) — every extra step multiplies total memory reads, latency, and GPU cost.
- **Disproof Test:** Falsified if a 4-step straight solver shows higher error than a 50-step curved schedule on non-crossing paths.
- **Evidence Pin:** `mit-6s184-flow-matching-diffusion-concepts-research` · `sha256: 195b38f24488405dff439f37277e067dd61f64993118aa76a3165a0f8a2375aa`

*Visual Cue: 2.5D Isometric Cutaway — Long Curved 80-Step Track vs. Direct 8-Step Straight Velocity Track Between Noise and Target Grid.*

<!-- Speaker Notes: Every step in a generator runs the full neural network again. When the velocity field curves sharply, big jumps miss the target. Straight optimal-transport paths hold direction steady so large steps land accurately, unless crossing training paths still force a bend. -->

---

# 2. Sample One Clean Plan Instead of Averaging
## Multimodal Action-Chunk Policies for Dexterous Manipulation

- **Problem:** When human demonstrations go both left and right around an obstacle, predicting the average move crashes straight ahead.
- **What Changes:** Generate multi-step action chunks from conditional diffusion or flow distributions instead of one mean action per frame.
- **Why It Works:** Sampling one full sequence commits cleanly to either the left path or the right path without blending them together.
- **Hard Limit:** `information` (`inflecting`) — unimodal averaging destroys valid branching choices present in real human demonstrations.
- **Disproof Test:** Falsified if plain squared-error regression matches multimodal diffusion policies on a two-way branching obstacle task.
- **Evidence Pin:** `mit-64210-robotic-manipulation-concepts-research` · `sha256: fee30753503fab686f4fbe82b9e0e6f365fbfebe5236aeeb893a258a3e3b653e`

*Visual Cue: 2.5D Isometric Cutaway — Robot Arm Choosing One Clean Left or Right Action Chunk Around a Central Block Instead of Averaging Into It.*

<!-- Speaker Notes: Real physical tasks almost always have multiple valid solutions. Plain average prediction fails whenever two good solutions sit on opposite sides of an obstacle. If a task only ever has one valid path on a rail, plain averaging still works faster. -->

---

# 3. Soft Force-Limiting Control Under Contact
## Impedance Compliance & Friction-Cone Force Closure Under Contact

- **Problem:** Rigid millimeter position commands turn tiny 2 mm camera errors into massive jamming forces against solid surfaces.
- **What Changes:** Command programmable force-limiting impedance and check opposing friction cones instead of enforcing stiff coordinates.
- **Why It Works:** Capping contact force to stiffness times position error cuts peak force by 100x, while friction cones stop slip ejection.
- **Hard Limit:** `boundary_constraint` (`deploying`) — solid contact walls never bend, so perception noise becomes destructive under rigid gains.
- **Disproof Test:** Falsified if raising rigid position gain lowers jamming force under 2 mm error, or if squeezing outside friction cones stops slip.
- **Evidence Pin:** `mit-64210-robotic-manipulation-concepts-research` · `sha256: 4fa9bb3d84857f682f90c0d29b0158e38cacc0413f60a8ca7d2196d82b4b1c59`

*Visual Cue: 2.5D Isometric Cutaway — Robot Gripper Contacting a Solid Peg With Programmable Force-Limiting Joints and Opposing Friction Cones.*

<!-- Speaker Notes: In open empty air, stiff position control moves fast and accurately. The moment a gripper touches a rigid surface, even two millimeters of camera noise creates huge forces. Force-limiting impedance and verified friction cones prevent jammed pegs and dropped parts. -->

---

# 4. Cooperating With Momentum & Proving Recovery
## Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation

- **Problem:** Weak motors cannot overpower gravity directly, and random test runs can never prove safety across every possible push.
- **What Changes:** Pump natural momentum with energy shaping, transcribe plans via direct collocation, and certify recovery with Lyapunov sets.
- **Why It Works:** Energy shaping bypasses torque ceilings, collocation avoids shooting drift, and Lyapunov bounds certify entire continuous regions at once.
- **Hard Limit:** `boundary_constraint` (`deploying`) — actuator torque caps and battery limits stop brute-force static control.
- **Disproof Test:** If real friction or payload mass differs sharply from the model equations, the certified safe basin shrinks and trajectories escape.
- **Evidence Pin:** `mit-68210-underactuated-robotics-concepts-research` · `sha256: f237a3f1559fc0cfac8c6cdbd2d58a0debb975a8222cfbe519ab5e2eae1be6b8`

*Visual Cue: 2.5D Isometric Cutaway — Underactuated Swing-Up Trajectory Inside a Certified Lyapunov Safe Recovery Rim.*

<!-- Speaker Notes: Brute-force motors waste battery and still hit torque walls. Pumping natural dynamics lets lighter hardware move dynamically, while Lyapunov level sets certify infinitely many disturbed starting states inside one safe rim—until a gust pushes past motor limits. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All four subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Uncalibrated Hardware Guarantees:** Certified recovery basins and contact force bounds depend on accurate physical friction and mass parameters.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `mit-6s184-flow-matching-diffusion-concepts-research`
  - `mit-64210-robotic-manipulation-concepts-research`
  - `mit-68210-underactuated-robotics-concepts-research`

<!-- Speaker Notes: Keep the evidence boundary clear. These mechanisms capture the math of straight flows, action chunks, compliant contact, and Lyapunov recovery, while live physical calibration and human meaning review remain mandatory before production sign-off. Thank you. -->
