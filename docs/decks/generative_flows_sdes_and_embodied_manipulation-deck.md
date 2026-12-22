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
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`22bdcbe6939f3132...`)

<!-- Speaker Notes: Welcome to the topic deck for Flow Matching, SDEs & Contact-Rich Embodied Robotics. We cover 4 pinned subtopics anchored to 3 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: Flow Matching, SDEs & Contact-Rich Embodied Robotics

### Plain-English Topic Primer (Zero Background Needed)

Robot hands picking up solid objects must choose smooth, fast motion plans when several valid grips exist and cameras have millimeter errors. This topic studies straight-path generation methods that compute multi-step action plans in just a few steps, paired with soft force-limiting motor control. If a stiff robot arm pushes against a solid surface using slightly off camera coordinates, forces spike until parts jam or break. Safe physical manipulation combines fast multi-step planning with soft contact control and proven stability bounds.

**Binding Limits Here:** Information Limit (`information`); Boundary Constraint (`boundary_constraint`); Waiting or Movement Limit (`waiting_or_movement`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Straight Optimal-Transport Flows & Few-Step Generative Sampling | `deploying` | `waiting_or_movement` |
| 2 | Multimodal Action-Chunk Policies for Dexterous Manipulation | `inflecting` | `information` |
| 3 | Impedance Compliance & Friction-Cone Force Closure Under Contact | `deploying` | `boundary_constraint` |
| 4 | Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation | `deploying` | `boundary_constraint` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`mit-6s184-flow-matching-diffusion-concepts-research`, `mit-64210-robotic-manipulation-concepts-research`, `mit-68210-underactuated-robotics-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 4 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `boundary_constraint` (2), `waiting_or_movement` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for Flow Matching, SDEs & Contact-Rich Embodied Robotics so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (5 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `lyapunov` | A nonnegative energy-like score used to prove that a moving system settles back to safety instead of drifting out of control. |
| `collocation` | A planning method that picks states and controls at fixed time checkpoints and enforces the laws of motion at every checkpoint. |
| `sdes` | Stochastic Differential Equations, rules for how a system moves step by step when both smooth forces and random noise act on it. |
| `visuomotor` | Directly mapping live camera images to physical robot joint or hand movement commands. |
| `impedance` | Controlling how stiffly or softly a robot joint pushes back against outside contact force instead of forcing a rigid position. |

<!-- Speaker Notes: Define only the exact technical words that appear in the Flow Matching, SDEs & Contact-Rich Embodied Robotics slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/4: Straight Optimal-Transport Flows & Few-Step Generative Sampling
**Maturity:** `deploying` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `mit-6s184-flow-matching-diffusion-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why do straight noise-to-data paths let modern generators draw sharp results in ten steps instead of a hundred?
- **When This Answer Flips:** Where many training paths cross each other, the average direction still bends, so dropping all the way to one step still drifts without extra straightening.
- **What Actually Changes:** Generative training replaces curved stochastic diffusion schedules with linear conditional flow matching (optimal-transport paths) run inside compressed compact internal grids.
- **Why the Mechanism Works:** Nearly constant velocity along straight paths keeps coarse numerical solver steps accurate, cutting required neural forward passes from 50–100 down to 4–15.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Every extra numerical integration step multiplies inference latency and GPU cost across every generated frame or image.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.S184 (IAP 2026) proves that conditional flow matching recovers the exact marginal velocity field via single-pair squared error. It also that straighter optimal-transport paths slash ODE discretization error.
  - *Industrial Lab:* Image, video, and audio foundation models (Flux, SD3, Sora-class compact internal flows) migrated from curved variance-preserving diffusion schedules to rectified/optimal-transport flow matching in compressed compact internal spaces.
  - *Industry:* Production creative and simulation APIs cut inference latency by 5x–10x by pairing straight flow paths with compact internal autoencoders. Hitting new ceilings only where autoencoder bottlenecks erase fine text or geometry.
  - *Gap Diagnosis:* Marketing claims '1-step generation' everywhere. At the same time, MIT 6.S184 shows that path crossings still create local curvature unless straightened by reflow/distillation, and autoencoder compression permanently caps fine detail.
- **Disproof Test:** Falsified if a 4-step straight-path Euler solver shows higher endpoint error than a 50-step curved schedule on non-crossing paths, or plateaus when random pair crossings remain un-reflowed.
- **SHA-256 Source Pin:** `195b38f24488405dff439f37277e067dd61f64993118aa76a3165a0f8a2375aa` (`mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json`)

<!-- Speaker Notes: Direct system explanation for Straight Optimal-Transport Flows & Few-Step Generative Sampling: Every generation step moves in a short straight line along the local direction. On a curved road with tight bends, big steps miss the turn and force many tiny slow steps. Training along straight paths keeps direction steady so a few big steps land on target with far less wait. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: 195b38f24488405d... (claims_allowed: false). -->

---

# Subtopic 2/4: Multimodal Action-Chunk Policies for Dexterous Manipulation
**Maturity:** `inflecting` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does teaching a robot from diverse human demonstrations work better when it samples one full plan instead of predicting the average move?
- **When This Answer Flips:** If a task only ever has one single valid path, predicting the plain average works cleanly and reacts faster.
- **What Actually Changes:** Visuomotor policies generate multi-step action chunks from conditional diffusion/flow distributions instead of regressing one mean action per frame.
- **Why the Mechanism Works:** Sampling one coherent action sequence commits cleanly to either the left path or the right path instead of averaging both into the obstacle in between.
- **Fundamental Limit (`information` — Information Limit):** Real physical tasks almost always admit multiple valid ways to succeed; unimodal averaging destroys valid demonstrations.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.4210 (Fall 2026) explains why standard MSE behavior cloning averages incompatible human demonstrations (going left vs. right around an obstacle) straight into collisions, while conditional diffusion/flow action chunks sample one coherent mode.
  - *Industrial Lab:* Robotics foundation labs combine Vision-Language-Action (VLA) backbones with flow-matching / diffusion action heads predicting 16–50 step chunks at 10–50 Hz.
  - *Industry:* Warehouse and home manipulation pilots see major gains on deformable objects (folding cloth, pouring) from multimodal action chunks, yet still fail sharply outside camera viewpoints and demo support.
  - *Gap Diagnosis:* Demo videos show fluid bimanual dexterity in familiar lab rooms. At the same time, first-principles analysis highlights that generative imitation still lacks out-of-distribution physics recovery and struggles when latency lags fast contact.
- **Disproof Test:** Falsified if plain squared-error regression matches multimodal diffusion policy on a branching two-way obstacle task, or if generative sampling fails to outperform MSE on single-solution rail tasks.
- **SHA-256 Source Pin:** `fee30753503fab686f4fbe82b9e0e6f365fbfebe5236aeeb893a258a3e3b653e` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json`)

<!-- Speaker Notes: Direct system explanation for Multimodal Action-Chunk Policies for Dexterous Manipulation: When half of human teachers go left around a post and half go right, predicting the average steering move points straight into the post and causes a crash. Generating one complete short plan from a set of distinct choices lets the robot commit cleanly to left or right. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: fee30753503fab68... (claims_allowed: false). -->

---

# Subtopic 3/4: Impedance Compliance & Friction-Cone Force Closure Under Contact
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why must a robot hand use a soft spring force law when touching solid objects instead of holding rigid exact coordinates?
- **When This Answer Flips:** In open empty air far from any solid surface, stiff position tracking moves faster and hits targets more accurately without contact force spikes.
- **What Actually Changes:** Low-level robot controllers command virtual spring-damper impedance and verify antipodal friction cones instead of enforcing rigid millimeter coordinates.
- **Why the Mechanism Works:** Programmable compliance caps peak contact force to stiffness times position error (100x lower on 2 mm camera noise), while friction-cone closure prevents squeeze-induced ejection.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Perception will always carry millimeter uncertainty; rigid controllers amplify tiny errors into broken parts or jammed pegs.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.4210 (Fall 2026) and Stanford AA203 prove that stiff position tracking converts millimeter perception errors into destructive jamming forces. In contrast, programmable impedance control and antipodal friction-cone grasps keep forces bounded.
  - *Industrial Lab:* Embodied-AI labs pair high-level learned vision policies with low-level 1 kHz torque/impedance controllers and tactile force sensors so learned millimeter jitter never breaks parts.
  - *Industry:* Factory assembly and humanoid pilots discover that pure kinematic position playback fails on peg-in-hole and slippery objects until compliant wrists and force closure are enforced.
  - *Gap Diagnosis:* End-to-end vision-only robot demos often hide rigid-contact fragility on soft props; real metal-on-metal assembly hits hard Coulomb friction-cone and stiffness boundaries immediately.
- **Disproof Test:** Falsified if increasing rigid position gain lowers jamming force under 2 mm alignment error, or if squeezing an oiled taper outside the friction cone stops slipping.
- **SHA-256 Source Pin:** `4fa9bb3d84857f682f90c0d29b0158e38cacc0413f60a8ca7d2196d82b4b1c59` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json`)

<!-- Speaker Notes: Direct system explanation for Impedance Compliance & Friction-Cone Force Closure Under Contact: Cameras always have tiny millimeter errors. A stiff arm fighting a solid wall over a two-millimeter bump cranks motor force until parts jam or snap, and squeezing a steep surface outside its safe grip angle makes it slip out faster. Using a tuned spring force law bounds contact force safely during every bump. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: 4fa9bb3d84857f68... (claims_allowed: false). -->

---

# Subtopic 4/4: Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation
**Maturity:** `deploying` | **Fundamental Limit:** `boundary_constraint` (Boundary Constraint) | **Anchor:** `mit-68210-underactuated-robotics-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** How can agile robots with weak motors move dynamically and prove they will recover from unexpected pushes?
- **When This Answer Flips:** If a gust or heavy load shoves the robot outside that safe rim where motors max out, the recovery proof no longer holds.
- **What Actually Changes:** Control design cooperates with natural momentum (energy shaping, passive limit cycles), transcribes trajectories via direct collocation, and verifies safe recovery via Lyapunov level sets.
- **Why the Mechanism Works:** Pumping natural dynamics overcomes actuator torque ceilings, collocation eliminates exponential shooting sensitivity, and Lyapunov bowls certify infinitely many initial states at once.
- **Fundamental Limit (`boundary_constraint` — Boundary Constraint):** Brute-force static control hits actuator/battery ceilings, and finite random test flights can never prove safety across a continuous disturbance region.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* MIT 6.8210 and Stanford AA203 show how torque-limited systems exploit natural dynamics via energy shaping, plan long trajectories via sparse direct collocation. In addition, certify whole regions of attraction with Lyapunov bowls.
  - *Industrial Lab:* Locomotion and aerial robotics labs blend sim-to-real RL with model-based Lyapunov safety filters and direct collocation reference trajectories to achieve agile flips and low-energy walking.
  - *Industry:* Humanoid and drone companies face hard battery and safety-certification walls: brute-force stiff controllers drain batteries fast, and black-box RL policies lack formal recovery guarantees for regulators.
  - *Gap Diagnosis:* Pure RL policies often learn twitchy, energy-hungry gaits without formal safety boundaries, whereas underactuated control theory supplies natural limit cycles and certified Lyapunov capture basins.
- **Disproof Test:** If real hardware friction or payload mass differs sharply from the equations, the certified Lyapunov basin shrinks and trajectories can escape the safe rim.
- **SHA-256 Source Pin:** `f237a3f1559fc0cfac8c6cdbd2d58a0debb975a8222cfbe519ab5e2eae1be6b8` (`mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json`)

<!-- Speaker Notes: Direct system explanation for Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation: A weak motor cannot brute-force gravity in one stiff push, so it pumps energy in rhythm with natural swing until it coasts near the target. To prove safety against pushes without infinite test runs, engineers build a virtual energy bowl that slopes strictly downhill everywhere inside its safe rim. Highlight the Boundary Constraint (boundary_constraint) and the exact disproof test before moving to the next slide. Provenance pin: f237a3f1559fc0cf... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 4 subtopics in `generative_flows_sdes_and_embodied_manipulation` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`22bdcbe6939f3132248f463f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json` (`195b38f24488405d...`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json` (`fee30753503fab68...`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json` (`4fa9bb3d84857f68...`)
  - `mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json` (`f237a3f1559fc0cf...`)
- **Companion Whitepaper:** `docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`

<!-- Speaker Notes: Close the Flow Matching, SDEs & Contact-Rich Embodied Robotics deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
