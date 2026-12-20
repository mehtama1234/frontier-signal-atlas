---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Flow Matching, SDEs & Contact-Rich Embodied Robotics
## Frontier Topic Conference Deck (`generative_flows_sdes_and_embodied_manipulation`)

- **Subtopic Count:** 4 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `boundary_constraint` (2), `waiting_or_movement` (1)
- **Maturity Distribution:** `deploying` (3), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for Flow Matching, SDEs & Contact-Rich Embodied Robotics. We cover 4 pinned subtopics anchored to 3 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Flow Matching, SDEs & Contact-Rich Embodied Robotics

In everyday terms, **Flow Matching, SDEs & Contact-Rich Embodied Robotics** asks where real systems hit hard physical, data, time, or rule walls across **4 concrete subproblems**.
The binding walls here are Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Straight Optimal-Transport Flows & Few-Step Generative Sampling | `deploying` | `waiting_or_movement` |
| 2 | Multimodal Action-Chunk Policies for Dexterous Manipulation | `inflecting` | `information` |
| 3 | Impedance Compliance & Friction-Cone Force Closure Under Contact | `deploying` | `boundary_constraint` |
| 4 | Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation | `deploying` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`mit-6s184-flow-matching-diffusion-concepts-research`, `mit-64210-robotic-manipulation-concepts-research`, `mit-68210-underactuated-robotics-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 4 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (1), `boundary_constraint` (2), `waiting_or_movement` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame Flow Matching, SDEs & Contact-Rich Embodied Robotics in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/4: Straight Optimal-Transport Flows & Few-Step Generative Sampling
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-6s184-flow-matching-diffusion-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do straight noise-to-data paths let modern generators draw sharp results in ten steps instead of a hundred?
- **Why It Is Hard:** Where many training paths cross each other, the average direction still bends, so dropping all the way to one step still drifts without extra straightening.
- **Why the Mechanism Works:** Nearly constant velocity along straight paths keeps coarse numerical solver steps accurate, cutting required neural forward passes from 50–100 down to 4–15.
- **Fundamental Limit (`waiting_or_movement`):** Every extra numerical integration step multiplies inference latency and GPU cost across every generated frame or image.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.S184 (IAP 2026) proves that conditional flow matching recovers the exact marginal velocity field via single-pair squared error and that straighter optimal-transport paths slash ODE discretization error.
  - *Industrial Lab:* Image, video, and audio foundation models (Flux, SD3, Sora-class latent flows) migrated from curved variance-preserving diffusion schedules to rectified/optimal-transport flow matching in compressed latent spaces.
  - *Industry:* Production creative and simulation APIs cut inference latency by 5x–10x by pairing straight flow paths with latent autoencoders, hitting new ceilings only where autoencoder bottlenecks erase fine text or geometry.
  - *Gap Diagnosis:* Marketing claims '1-step generation' everywhere, while MIT 6.S184 shows that path crossings still create local curvature unless straightened by reflow/distillation, and autoencoder compression permanently caps fine detail.
- **Disproof Test:** Falsified if a 4-step straight-path Euler solver shows higher endpoint error than a 50-step curved schedule on non-crossing paths, or plateaus when random pair crossings remain un-reflowed.
- **SHA-256 Source Pin:** `195b38f24488405dff439f37277e067dd61f64993118aa76a3165a0f8a2375aa` (`mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json`)

<!-- Speaker Notes: Everyday picture for Straight Optimal-Transport Flows & Few-Step Generative Sampling: Driving down a straight highway with a handful of gentle steering checks instead of creeping through fifty hairpin switchbacks. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 195b38f24488405d... (claims_allowed: false). -->

---

# Subtopic 2/4: Multimodal Action-Chunk Policies for Dexterous Manipulation
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does teaching a robot from diverse human demonstrations work better when it samples one full plan instead of predicting the average move?
- **Why It Is Hard:** If a task only ever has one single valid path, predicting the plain average works cleanly and reacts faster.
- **Why the Mechanism Works:** Sampling one coherent action sequence commits cleanly to either the left path or the right path instead of averaging both into the obstacle in between.
- **Fundamental Limit (`information`):** Real physical tasks almost always admit multiple valid ways to succeed; unimodal averaging destroys valid demonstrations.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.4210 (Fall 2026) explains why standard MSE behavior cloning averages incompatible human demonstrations (going left vs. right around an obstacle) straight into collisions, while conditional diffusion/flow action chunks sample one coherent mode.
  - *Industrial Lab:* Robotics foundation labs combine Vision-Language-Action (VLA) backbones with flow-matching / diffusion action heads predicting 16–50 step chunks at 10–50 Hz.
  - *Industry:* Warehouse and kitchen manipulation pilots see major gains on deformable objects (folding cloth, pouring) from multimodal action chunks, yet still fail sharply outside camera viewpoints and demo support.
  - *Gap Diagnosis:* Demo videos show fluid bimanual dexterity in familiar lab kitchens, while first-principles analysis highlights that generative imitation still lacks out-of-distribution physics recovery and struggles when latency lags fast contact.
- **Disproof Test:** Falsified if plain squared-error regression matches multimodal diffusion policy on a branching two-way obstacle task, or if generative sampling fails to outperform MSE on single-solution rail tasks.
- **SHA-256 Source Pin:** `fee30753503fab686f4fbe82b9e0e6f365fbfebe5236aeeb893a258a3e3b653e` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json`)

<!-- Speaker Notes: Everyday picture for Multimodal Action-Chunk Policies for Dexterous Manipulation: Choosing either the northern road or the southern road around a lake instead of averaging both routes straight into the water. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: fee30753503fab68... (claims_allowed: false). -->

---

# Subtopic 3/4: Impedance Compliance & Friction-Cone Force Closure Under Contact
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why must a robot hand act like a soft spring when touching solid objects instead of holding rigid exact coordinates?
- **Why It Is Hard:** In open empty air far from any solid surface, stiff position tracking moves faster and hits targets more accurately without contact force spikes.
- **Why the Mechanism Works:** Programmable compliance caps peak contact force to stiffness times position error (100x lower on 2 mm camera noise), while friction-cone closure prevents squeeze-induced ejection.
- **Fundamental Limit (`boundary_constraint`):** Perception will always carry millimeter uncertainty; rigid controllers amplify tiny errors into broken parts or jammed pegs.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.4210 (Fall 2026) and Stanford AA203 prove that stiff position tracking converts millimeter perception errors into destructive jamming forces, whereas programmable impedance control and antipodal friction-cone grasps keep forces bounded.
  - *Industrial Lab:* Embodied-AI labs pair high-level learned vision policies with low-level 1 kHz torque/impedance controllers and tactile force sensors so learned millimeter jitter never breaks parts.
  - *Industry:* Factory assembly and humanoid pilots discover that pure kinematic position playback fails on peg-in-hole and slippery objects until compliant wrists and force closure are enforced.
  - *Gap Diagnosis:* End-to-end vision-only robot demos often hide rigid-contact fragility on soft props; real metal-on-metal assembly hits hard Coulomb friction-cone and stiffness boundaries immediately.
- **Disproof Test:** Falsified if increasing rigid position gain lowers jamming force under 2 mm alignment error, or if squeezing an oiled taper outside the friction cone stops slipping.
- **SHA-256 Source Pin:** `4fa9bb3d84857f682f90c0d29b0158e38cacc0413f60a8ca7d2196d82b4b1c59` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json`)

<!-- Speaker Notes: Everyday picture for Impedance Compliance & Friction-Cone Force Closure Under Contact: Wiping a glass window with a relaxed springy wrist instead of ramming a rigid steel rod against the pane. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 4fa9bb3d84857f68... (claims_allowed: false). -->

---

# Subtopic 4/4: Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-68210-underactuated-robotics-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can agile robots with weak motors move dynamically and prove they will recover from unexpected pushes?
- **Why It Is Hard:** If a gust or heavy load shoves the robot outside that safe rim where motors max out, the recovery proof no longer holds.
- **Why the Mechanism Works:** Pumping natural dynamics overcomes actuator torque ceilings, collocation eliminates exponential shooting sensitivity, and Lyapunov bowls certify infinitely many initial states at once.
- **Fundamental Limit (`boundary_constraint`):** Brute-force static control hits actuator/battery ceilings, and finite random test flights can never prove safety across a continuous disturbance region.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.8210 and Stanford AA203 show how torque-limited systems exploit natural dynamics via energy shaping, plan long trajectories via sparse direct collocation, and certify whole regions of attraction with Lyapunov bowls.
  - *Industrial Lab:* Locomotion and aerial robotics labs blend sim-to-real RL with model-based Lyapunov safety filters and direct collocation reference trajectories to achieve agile flips and low-energy walking.
  - *Industry:* Humanoid and drone companies face hard battery and safety-certification walls: brute-force stiff controllers drain batteries fast, and black-box RL policies lack formal recovery guarantees for regulators.
  - *Gap Diagnosis:* Pure RL policies often learn twitchy, energy-hungry gaits without formal safety boundaries, whereas underactuated control theory supplies natural limit cycles and certified Lyapunov capture basins.
- **Disproof Test:** If real hardware friction or payload mass differs sharply from the equations, the certified Lyapunov basin shrinks and trajectories can escape the safe rim.
- **SHA-256 Source Pin:** `f237a3f1559fc0cfac8c6cdbd2d58a0debb975a8222cfbe519ab5e2eae1be6b8` (`mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json`)

<!-- Speaker Notes: Everyday picture for Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation: Pumping a playground swing in rhythm with gravity to climb higher than a weak push ever could, while checking that a smooth funnel catches every wobble near the top. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: f237a3f1559fc0cf... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `generative_flows_sdes_and_embodied_manipulation` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json` (`195b38f24488405d...`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json` (`fee30753503fab68...`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json` (`4fa9bb3d84857f68...`)
  - `mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json` (`f237a3f1559fc0cf...`)
- **Companion Whitepaper:** `docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`

<!-- Speaker Notes: Close the Flow Matching, SDEs & Contact-Rich Embodied Robotics deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
