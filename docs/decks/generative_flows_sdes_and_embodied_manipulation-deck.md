---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Flow Matching, SDEs & Contact-Rich Embodied Robotics
## A plain-words slide deck on one frontier topic (`generative_flows_sdes_and_embodied_manipulation`)

This deck explains how robots plan fast motions and touch solid objects without breaking them. It is for anyone who decides how a robot is controlled or tested, with or without a technical background. You will learn why straight-path generators need few steps, why soft contact control prevents jams, and how engineers prove a robot recovers from a push.

- **Subtopics in this deck:** 4 (Measured: counted in the source file).
- **The fundamental limit under each subtopic (Measured):**
  - Information Limit (`information`): 1
  - Boundary Constraint (`boundary_constraint`): 2
  - Waiting or Movement Limit (`waiting_or_movement`): 1
- **How far each subtopic has come (Measured):**
  - `deploying`, in use in real company systems: 3
  - `inflecting`, moving from lab tests into early real use: 1
- **Review status:** Draft. `claims_allowed: false` means no claim here is approved yet. A person must finish the Meaning Review first (`review_status: draft_awaiting_meaning_review`).
- **Source file:** `platform/frontend/src/data/frontier-landscape.json`. Its SHA-256 fingerprint starts `fc28aebe61e1019b`.

<!-- Speaker Notes: This deck covers Flow Matching, SDEs & Contact-Rich Embodied Robotics. It holds 4 subtopics (Measured). They draw on 3 course repositories (Measured). No claim is approved yet: claims_allowed: false stays on until a person finishes the Meaning Review. -->

---

# Plain-Language Big Picture: Flow Matching, SDEs & Contact-Rich Embodied Robotics

### Plain-English Topic Primer (Zero Background Needed)

Robot hands that pick up solid objects must choose smooth, fast motion plans. Often several valid grips exist, and cameras have errors of a few millimetres. This topic covers generation methods that follow straight paths, so they make multi-step action plans in a few steps. It pairs them with soft motor control that limits force. A stiff arm may push on a solid surface using slightly wrong camera positions. Then forces spike until parts jam or break. Safe handling combines fast multi-step planning, soft contact control and proven stability limits.

**The most common limit here is the Information Limit.** A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | How far it has come | Fundamental limit |
| ---: | --- | --- | --- |
| 1 | Straight Optimal-Transport Flows & Few-Step Generative Sampling | `deploying` | Waiting or Movement Limit (`waiting_or_movement`) |
| 2 | Multimodal Action-Chunk Policies for Dexterous Manipulation | `inflecting` | Information Limit (`information`) |
| 3 | Impedance Compliance & Friction-Cone Force Closure Under Contact | `deploying` | Boundary Constraint (`boundary_constraint`) |
| 4 | Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation | `deploying` | Boundary Constraint (`boundary_constraint`) |

### 2.5D Isometric Cutaway Specification

This is the plan for the topic's drawing. It is drawn as a cut-away block in four layers, from the bottom up.

- **Bottom layer, the course material:** the course repositories (`mit-6s184-flow-matching-diffusion-concepts-research`, `mit-64210-robotic-manipulation-concepts-research`, `mit-68210-underactuated-robotics-concepts-research`). They hold the formal limits and the small checks that run on an ordinary computer.
- **Middle layer, the methods:** one track for each of the 4 subtopics. Each track shows what teams change and when that change stops helping.
- **The limit markers:** a cut line for each fundamental limit in this topic. Past this line, a bigger system alone stops helping.
- **Top layer, the tests:** each track's disproof test, under the human Meaning Review check (`claims_allowed: false`).

<!-- Speaker Notes: Read the primer first, so a listener with no background knows the real problem. Then walk the drawing from the bottom up. Start at the course material, follow each method, and stop at the limit it meets. End on the test that could prove it wrong. -->

---

# Words Defined Before You Read
## The technical words this deck uses, in plain English (4 terms)

| Word or term | What it means |
| --- | --- |
| `lyapunov` | A nonnegative energy-like score used to prove that a moving system settles back to safety instead of drifting out of control. |
| `collocation` | A planning method that picks states and controls at fixed time checkpoints and enforces the laws of motion at every checkpoint. |
| `sdes` | Stochastic Differential Equations, rules for how a system moves step by step when both smooth forces and random noise act on it. |
| `impedance` | Controlling how stiffly or softly a robot joint pushes back against outside contact force instead of forcing a rigid position. |

<!-- Speaker Notes: Define each word in this table before the subtopic slides. A listener then needs no background to follow the rest of the deck. -->

---

# Subtopic 1 of 4: Straight Optimal-Transport Flows & Few-Step Generative Sampling
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Waiting or Movement Limit (`waiting_or_movement`) | **Course source:** `mit-6s184-flow-matching-diffusion-concepts-research` | `claims_allowed: false`

- **What this is:** A generator is a model that turns random noise into an image, a video clip, a sound or a robot plan. It does this in a series of small steps. Flow matching trains the generator to move along straight paths from noise to data, so it needs fewer steps.
- **Why It Is a Problem:** Each generation step costs computing time on every frame or image. Curved paths from noise to data need many small steps. Straight paths let a generator make sharp results in ten steps instead of a hundred.
- **When This Answer Flips:** Where many training paths cross each other, the average direction still bends. So cutting all the way to one step still drifts off target. Extra straightening is needed first.
- **What teams change:** Diffusion builds a sample from random noise step by step. Older generators used curved diffusion schedules with random noise added along the way. Newer ones use straight paths, called optimal-transport paths, trained by conditional flow matching. They run inside a compressed internal space instead of on full-size pixels.
- **Why the Mechanism Works:** A solver is the program that follows the path step by step. Along a straight path, the speed and direction stay almost constant. So the solver can take large steps and still stay accurate. The count of model runs falls from 50–100 to 4–15 (Assumed: the source reports it, not checked here).
- **The limit underneath (Waiting or Movement Limit):** Every extra step adds waiting time and chip cost for every frame or image made. Those costs add up across all the output a service produces.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* MIT 6.S184 (IAP 2026) proves two results. First, conditional flow matching recovers the exact average direction field from simple paired training examples. Second, straighter paths cut the error that comes from taking large solver steps.
  - *Research labs:* Image, video and audio base models moved from curved diffusion schedules to straight flow matching. The source names Flux, SD3 and compact flows of the Sora class. They run in compressed internal spaces.
  - *Companies:* Production creative and simulation services cut waiting time by 5x–10x (Assumed: the source reports it, not checked here). An autoencoder squeezes an image into a small internal code and expands it back. These services pair straight flow paths with compact autoencoders. They hit new limits only where that squeezing erases fine text or shapes.
  - *The gap between them:* Marketing claims '1-step generation' everywhere (Assumed: a marketing claim, not checked here). MIT 6.S184 shows that crossing paths still create local bends. Extra training rounds, called reflow or distillation, must straighten them. Squeezing images through an autoencoder also caps fine detail for good.
- **Disproof Test:** how to prove it wrong. Run a 4-step straight-path solver and a 50-step curved schedule on paths that do not cross (Planning estimate: test settings the source proposes). The idea fails if the 4-step solver (Planning estimate) lands farther from the target. It also fails if gains stop while crossing random pairs stay unstraightened.
- **Source file and its SHA-256 fingerprint:** `195b38f24488405dff439f37277e067dd61f64993118aa76a3165a0f8a2375aa` (`mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json`)

<!-- Speaker Notes: Straight Optimal-Transport Flows & Few-Step Generative Sampling. Each generation step moves a short straight line in the local direction. On a curved path, big steps miss the turn, so the generator needs many small, slow steps. Training along straight paths keeps the direction steady. Then a few big steps land on target with far less waiting. Name the Waiting or Movement Limit (waiting_or_movement) and read the test that could prove it wrong before the next slide. Source fingerprint: 195b38f24488405d (claims_allowed: false). -->

---

# Subtopic 2 of 4: Multimodal Action-Chunk Policies for Dexterous Manipulation
**How far it has come:** `inflecting` (moving from lab tests into early real use) | **Fundamental limit:** Information Limit (`information`) | **Course source:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **What this is:** A robot policy is the program that turns what the robot sees into motor commands. A multimodal policy can hold several distinct ways to do a task. It draws one complete short plan, called an action chunk, from those options.
- **Why It Is a Problem:** Human teachers show a robot a task in different valid ways. If the robot predicts the average move, it can pick a move no teacher made. That average can lead straight into an obstacle.
- **When This Answer Flips:** If a task has only one valid path, predicting the plain average works cleanly. It also reacts faster.
- **What teams change:** Robot policies used to predict one average action for each camera frame. Now they draw a multi-step action chunk from a learned set of options. The generator is a diffusion or flow model that takes the camera images as input.
- **Why the Mechanism Works:** Say half the teachers go left around a post and half go right. The average move then points into the post. Drawing one complete plan commits to the left path or the right path. The robot does not blend both into the obstacle between them.
- **The limit underneath (Information Limit):** Real physical tasks almost always have several valid ways to succeed. Averaging them into one answer throws away the valid examples.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* MIT 6.4210 (Fall 2026) explains why standard behaviour cloning fails. Behaviour cloning copies demonstrations by keeping the squared error small. It averages incompatible demonstrations, such as going left or right around an obstacle, into collisions. Diffusion or flow action chunks instead draw one consistent option.
  - *Research labs:* A vision-language-action model takes in images and text and puts out robot actions. Robot research labs combine these models with flow-matching or diffusion action generators. The action part predicts chunks of 16–50 steps at 10–50 Hz (Assumed: the source reports it, not checked here). Hz means times per second.
  - *Companies:* Warehouse and home trials see large gains on soft, bendable objects, such as folding cloth or pouring. Multimodal action chunks drive those gains. The robots still fail sharply when the camera angle changes or the task leaves the range of the demonstrations.
  - *The gap between them:* Demo videos show smooth two-handed skill in familiar lab rooms. Analysis from first principles points to two gaps. Copying demonstrations still cannot recover when the physics leaves the training examples. It also struggles when its delay is too long for fast contact.
- **Disproof Test:** how to prove it wrong. Compare plain squared-error prediction with a multimodal diffusion policy on a task with two branches around an obstacle. The idea fails if plain prediction does as well. It also fails if drawing plans does no better than squared error on tasks with one solution.
- **Source file and its SHA-256 fingerprint:** `fee30753503fab686f4fbe82b9e0e6f365fbfebe5236aeeb893a258a3e3b653e` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json`)

<!-- Speaker Notes: Multimodal Action-Chunk Policies for Dexterous Manipulation. When half of human teachers go left around a post and half go right, the average steering move points into the post. Drawing one complete short plan from distinct options lets the robot commit cleanly to left or right. Name the Information Limit (information) and read the test that could prove it wrong before the next slide. Source fingerprint: fee30753503fab68 (claims_allowed: false). -->

---

# Subtopic 3 of 4: Impedance Compliance & Friction-Cone Force Closure Under Contact
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `mit-64210-robotic-manipulation-concepts-research` | `claims_allowed: false`

- **What this is:** Impedance control makes a robot joint push back softly, with a set stiffness, when it touches something. The joint does not force its way to an exact position. A friction cone is the range of push angles at which a grip holds without slipping.
- **Why It Is a Problem:** Cameras always have small errors of a few millimetres. A stiff arm that pushes hard to reach an exact spot turns that error into large forces. Parts then jam or snap.
- **When This Answer Flips:** In open air, far from any solid surface, stiff position tracking moves faster and hits targets more exactly. There is no contact to cause force spikes.
- **What teams change:** Robot controllers used to enforce exact positions to the millimetre. Now low-level controllers command a virtual spring and damper at each joint. A damper slows motion so the joint does not bounce. They also check that grip forces from opposite sides sit inside the friction cones.
- **Why the Mechanism Works:** With a soft spring setting, peak contact force equals stiffness times position error. The source reports 100x lower force with 2 mm of camera error (Assumed: the source reports it, not checked here). Checking the friction cones stops a squeeze from pushing the object out of the hand.
- **The limit underneath (Boundary Constraint):** Seeing will always carry some millimetre error. Stiff controllers turn small errors into broken parts or jammed pegs. Solid contact sets a hard boundary on how much force a part can take.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* MIT 6.4210 (Fall 2026) and Stanford AA203 show that stiff position tracking turns millimetre errors into destructive jamming forces. Impedance control keeps forces bounded. So do grips that press from opposite sides inside the friction cone.
  - *Research labs:* Embodied-AI labs pair learned high-level vision programs with low-level controllers that run at 1 kHz (Assumed: the source reports it, not checked here). These controllers set joint force or softness. Touch sensors measure force at the fingers. So small shakes in the learned output do not break parts.
  - *Companies:* Factory assembly and humanoid robot trials find that replaying exact positions fails on peg-in-hole tasks and slippery objects. It keeps failing until the teams add soft wrists and enforce a grip that holds from every direction.
  - *The gap between them:* Vision-only robot demos often use soft props, which hide how fragile stiff contact is. Real metal-on-metal assembly meets hard limits at once. These are the friction-cone limits of Coulomb friction and the limits set by stiffness.
- **Disproof Test:** how to prove it wrong. Put 2 mm of alignment error into a peg task (Planning estimate: a test setting the source proposes). The idea fails if raising the stiffness of a rigid controller lowers the jamming force. It also fails if squeezing an oiled tapered part outside its friction cone stops it slipping.
- **Source file and its SHA-256 fingerprint:** `4fa9bb3d84857f682f90c0d29b0158e38cacc0413f60a8ca7d2196d82b4b1c59` (`mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json`)

<!-- Speaker Notes: Impedance Compliance & Friction-Cone Force Closure Under Contact. Cameras always have small millimetre errors. A stiff arm pushing against a solid surface over a two-millimetre bump raises motor force until parts jam or snap. Squeezing a steep surface outside its safe grip angle makes it slip out. A tuned spring force law keeps contact force bounded during every bump. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: 4fa9bb3d84857f68 (claims_allowed: false). -->

---

# Subtopic 4 of 4: Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation
**How far it has come:** `deploying` (in use in real company systems) | **Fundamental limit:** Boundary Constraint (`boundary_constraint`) | **Course source:** `mit-68210-underactuated-robotics-concepts-research` | `claims_allowed: false`

- **What this is:** Some agile robots have motors too weak to push the body straight to a target. Energy shaping adds energy in time with the robot's natural swing instead. Direct collocation plans a motion by fixing checkpoints and enforcing the laws of motion at each one. A Lyapunov function is an energy score used to prove the robot settles back after a push.
- **Why It Is a Problem:** Agile robots with weak motors must move fast and recover from unexpected pushes. Teams need proof that the robot will recover. Random test runs cannot give that proof, because there are endless possible pushes.
- **When This Answer Flips:** A gust or heavy load can shove the robot outside its proven safe region, where the motors reach their maximum force. There, the recovery proof no longer holds.
- **What teams change:** Controllers used to fight the robot's natural motion with stiff force. Now control design works with natural momentum. It uses energy shaping and repeating natural swings, called limit cycles. It plans paths by direct collocation. It checks safe recovery with Lyapunov level sets, which mark regions where the energy score always falls.
- **Why the Mechanism Works:** Adding energy in time with natural motion gets past the motor's force limit. Collocation avoids a problem where small early errors grow fast over a long plan. A Lyapunov function proves recovery for every start state inside a region at once. Testing one start at a time could never cover them all.
- **The limit underneath (Boundary Constraint):** Stiff static control runs into motor and battery limits. A finite number of random test flights can never prove safety across a continuous region of pushes.
- **Academia vs. Lab vs. Industry Gap:** what three groups report.
  - *Universities:* MIT 6.8210 and Stanford AA203 show three methods for robots with limited motor force. Energy shaping uses natural motion. Sparse direct collocation plans long paths. Lyapunov functions prove recovery for whole regions of start states.
  - *Research labs:* Walking and flying robot labs train reinforcement-learning controllers in simulation and move them to real hardware. They blend these with model-based Lyapunov safety filters. They also use direct collocation to make reference paths. This gives agile flips and low-energy walking.
  - *Companies:* Humanoid and drone companies face hard limits on batteries and safety approval. Stiff controllers drain batteries fast. Reinforcement-learning controllers are black boxes, and they lack the formal recovery proofs that regulators ask for.
  - *The gap between them:* Reinforcement-learning controllers alone often learn jerky, energy-hungry gaits without formal safety limits. Control theory for robots with fewer motors than moving joints offers natural repeating swings and proven recovery regions.
- **Disproof Test:** how to prove it wrong. Run the robot where real friction or payload mass differs sharply from the equations. If the proven safe region then shrinks and paths escape it, the proof does not carry over to that hardware.
- **Source file and its SHA-256 fingerprint:** `f237a3f1559fc0cfac8c6cdbd2d58a0debb975a8222cfbe519ab5e2eae1be6b8` (`mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json`)

<!-- Speaker Notes: Underactuated Energy Shaping, Lyapunov ROAs & Direct Collocation. A weak motor cannot beat gravity in one stiff push. So it adds energy in time with the natural swing until the robot nears the target. Testing every push is impossible. So engineers build an energy score that falls everywhere inside a safe region, which proves recovery from any start inside it. Name the Boundary Constraint (boundary_constraint) and read the test that could prove it wrong before the next slide. Source fingerprint: f237a3f1559fc0cf (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **No approved claims (`claims_allowed: false`):** all 4 subtopics in `generative_flows_sdes_and_embodied_manipulation` are drafts (`draft_awaiting_meaning_review`). A person must finish the Meaning Review (`Accept / Revise / Reject`) before any claim counts.
- **No new measurements:** every line here is built from one file, `frontier-landscape.json`. Its fingerprint starts `fc28aebe61e1019b8262d5c7`.
- **No promise that a method works everywhere:** each method stops working outside its stated condition. Run each slide's disproof test on your own data first.
- **Where to check each subtopic at its source:**
  - `mit-6s184-flow-matching-diffusion-concepts-research` -> `analysis/why-ladder/straight-paths-vs-curved-trajectories.json` (fingerprint starts `195b38f24488405d`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/diffusion-policy-multimodal-actions.json` (fingerprint starts `fee30753503fab68`)
  - `mit-64210-robotic-manipulation-concepts-research` -> `analysis/why-ladder/impedance-control-vs-stiff-position.json` (fingerprint starts `4fa9bb3d84857f68`)
  - `mit-68210-underactuated-robotics-concepts-research` -> `analysis/why-ladder/energy-shaping-pendulum-swingup.json` (fingerprint starts `f237a3f1559fc0cf`)
- **The longer write-up of this topic:** `docs/whitepapers/generative_flows_sdes_and_embodied_manipulation.md`

**Next step:** pick one subtopic and run its disproof test on your own data.

<!-- Speaker Notes: Close by saying what this deck does not prove. No slide here is an approved claim yet (claims_allowed: false). Point listeners to the course sources and the longer write-up to check each point themselves. -->
