# DECK-04: World-Action OS: Steady 3D Maps and Safe Robot Contact

> **Realistic video is not physics. Camera checks and hard force limits stop crashes.**
>
> This talk explains why robots and driving simulators fail when their plans meet small bumps in the real world. It is for robotics, self-driving and physical control teams, with or without a control background. You will learn why soft force control and short lookahead plans help, where they stop helping, and which test would prove the idea wrong.
>
> **For:** Robotics, Autonomous Driving & Physical Control Teams · **Length:** about 25 minutes, 11 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: World-Action OS: Steady 3D Maps and Safe Robot Contact
*Track talk · DECK-04 · about 2.0 minutes*

**Realistic video is not physics. Camera checks and hard force limits stop crashes.**

- Fundamental limit: late feedback. A correction that arrives too late cannot stop a motion already under way.
- This talk covers 5 topics (Measured) and 25 trends with pinned evidence (Measured).
- A laptop lab, `lab04_compliant_flow_mpc`, tests the main idea. The talk also draws on 3 pinned papers (Measured).
- Every claim here is still a draft awaiting human review: `draft_awaiting_meaning_review`, `claims_allowed = false`.

> **Speaker Notes:** Introduce World-Action OS to robotics, self-driving and physical control teams. World-Action OS is this project's platform plan for robots and driving simulators. Start with the plain question: why does a small bump make a stiff robot jam? Pinned evidence means each claim names its source file and a fingerprint code that shows the file has not changed.

---
## Slide 2: Video Frames Ignore Hard Contact
*The problem · about 2.5 minutes*

**Why do stiff robots jam, and long imagined plans crash, after one small bump in the real world?**

- Problem: pictures that look real do not guarantee safe physical motion.
- Why it is hard: real objects obey solid contact, gravity and force limits. These cannot be averaged away.
- Everyday words in the record: spring, bump, steps, drift, horizon.

> **Speaker Notes:** Video programs can draw scenes that look real for two seconds. Yet objects vanish behind corners, and robot arms hit tables when they act. Small prediction mistakes add up step by step. They can push a moving arm past a hard safety limit before a slow planner reacts. The horizon is how many steps ahead a planner predicts.

---
## Slide 3: Five Whys: Why Stiff Plans Crash on Unexpected Contact
*Root cause, step by step · about 3.0 minutes*

**Five cause-and-effect steps, each one leading to the next.**

- First cause: predicting pixel colours rewards smooth surfaces. It does not reward exact solid contact, or objects that still exist when hidden.
- Second cause: each move depends on the last predicted position. So a tiny error grows at every step.
- Third cause: the average of going left and going right is going straight, into the obstacle.
- Fourth cause: when a late correction arrives, the arm's motion has already carried it past recovery.

> **Speaker Notes:** The fifth why names the limit at the bottom: a hard physical limit paired with late feedback. Solid objects, force limits and timing delays cannot be softened by averaging. A pixel is one dot of colour in an image.

---
## Slide 4: Short Lookahead Keeps Contact Safe
*How the fix works · about 3.0 minutes*

**The planner looks ahead while physical safety limits block any unsafe move.**

- What changed: robot controllers now combine four parts. They use few-step action generators, soft force control, fixed 3D anchor points, and a lookahead that shortens when the model is unsure.
- Direct cause: straight-path generators cut the delay from dozens of steps to a handful. Soft force control limits peak contact force when parts are off by millimetres.
- A shorter lookahead stops model errors from piling up.
- Underlying rule: a robot arm with a short lookahead and soft force control adjusts smoothly when it touches something.

> **Speaker Notes:** Walk across the diagram from left to right. First, keep a steady 3D map of where solid objects sit. Second, check predicted frames against real camera views. Third, place hard force limits around every robot command. Together these stop small drift from turning into a crash. Soft force control means the arm gives way by a set amount when it meets force, instead of pushing harder. An action generator is the part that turns the plan into motor commands.

---
## Slide 5: Control: Theory vs. Live Use
*Three views: universities, research labs, companies · about 3.0 minutes*

**Main gaps across the 25 pinned trends in this area (Measured).**

- Receding-Horizon Control with Learned World Models: plan a few steps ahead, act one step, then plan again. Status: in use at companies. Limit: late feedback.
- Generative Diffusion for Multimodal Robot & Media Control: making actions through many small clean-up steps that start from noise. Status: growing fast. Limit: what the data can tell.
- Compounding Error & Distribution Shift in Imitation Learning: a robot that copies people drifts into states it never saw. Status: held up by an unsolved problem. Limit: too few examples.
- Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models: predicting a short summary of the scene, not every pixel. Status: growing fast. Limit: score versus real goal.

> **Speaker Notes:** A world model is a program that predicts what happens next. Gap for receding-horizon control (`sha256:2dfd4cf2`). Exact safety maps stall past roughly five or six state measures, such as position and speed. Learned world models break the exact assumptions that guarantee a next safe plan exists. So fast planning with many measures and hard safety proofs do not yet meet. Gap for generative diffusion (`sha256:7cf681d0`). Repeated clean-up steps keep several valid choices apart, where a one-pass guess blends them. But each extra step adds delay in real time. Skipping steps and sending actions in chunks cut the delay. They also slow the reaction when the scene changes during a chunk.

---
## Slide 6: Simulated Check: Soft Contact and Short Lookahead Cut Crashes to Zero
*Lab results (Simulated) · about 2.5 minutes*

**In the simulation, soft force control removed jams from millimetre jitter. Short lookaheads that adapt to uncertainty removed crashes from model drift.**

- Stiff-arm jams: 170 out of 200 contact trials (Simulated).
- Soft-control jams: 0 out of 200 contact trials (Simulated).
- Crashes with a long 25-step forecast: 106 out of 200 runs (Simulated).
- Crashes with a short, adaptive 6-step forecast: 0 out of 200 runs (Simulated).

> **Speaker Notes:** Every number on this slide comes from a small laptop simulation. It is not a test on a real robot. Rerun it with `python3 labs/run_all_labs.py`; it gives the same numbers each time. A contact trial is one simulated attempt to fit a part in place with small position errors. A crash is a simulated run where the plan hits an obstacle.

---
## Slide 7: World-Action OS: Soft Control and 3D Simulators
*Platform plan · about 2.5 minutes*

**World-Action OS plans to combine 4-step straight-path action generators with soft force control (Planning estimate). It adds lasting 3D anchor points and short lookaheads that shrink when the model is unsure.**

- Live workspaces: `/labs`, `/atlas`.
- Failure it avoids: running slow diffusion with many curved steps and rigid, high-force stiffness in tasks full of contact.
- Next 2-week target (Planning estimate): check 4-step straight-path generators, soft force control and physics conservation probes at 2 Hz in simulations that need no GPU.

> **Speaker Notes:** World-Action OS is this project's platform plan for robots and driving simulators. The goal is that they stay safe under contact jitter and drift. A flow policy is an action generator that turns random noise into a motion along a straight path, in few steps. Soft force control, also called impedance control, lets the arm give way by a set amount under force. MPC means planning a few steps ahead, acting one step, then planning again. A conservation probe checks that the simulation keeps quantities such as energy in balance.

---
## Slide 8: Where This Rule Holds, and Where It Stops
*Exact boundary · about 2.0 minutes*

**The direct cause and its limits, with no shortcuts.**

- Where the rule stops: control that is too soft cannot hold precise positions against heavy outside loads.
- A lookahead that is too short can miss traps that need a detour of several steps.
- Limit behind this boundary: late feedback.
- Linked stress tests: 4 benchmarks recorded in this repo (Measured).

> **Speaker Notes:** Softness and short plans each have a price. An arm that is too soft sags under a heavy load and loses precision. A short plan cannot see a trap that only a longer detour avoids. Teams must set both to fit the task.

---
## Slide 9: What Would Prove This Wrong?
*Disproof test and stop rules · about 2.5 minutes*

**Run rigid, high-force control with 50-step diffusion and a fixed 25-step lookahead (Planning estimate). If it matches soft 4-step control with adaptive lookahead on jittery insertions (Planning estimate), this limit does not bind.**

- Stop rule: drop the 3D point method if it cuts map mismatch at loop closure by less than 3x (Planning estimate).
- Also drop it if the variety of rare events collapses to replays of fixed logs.
- Review status: `draft_awaiting_meaning_review` (`claims_allowed = false`). No claim here is approved yet.

> **Speaker Notes:** An insertion is a task where the robot fits one part into another. Jitter means small random position errors of about a millimetre. Loop closure is the moment a robot returns to a place it has mapped before. There its new map should match its old map. Replays of fixed logs show only events that were already recorded.

---
## Slide 10: Physical AI Outlook (2026–2031)
*Forecast, 2026–2031 · about 2.5 minutes*

**Forecast: by 2031, factory, warehouse and field robots may run short camera-checked loops inside hard force limits. Simulators may test thousands of rare failure scenes before robots go into use.**

- Forecast for 2027–2028: robots and driving simulators may adopt fast 4-step action generators (Planning estimate).
- These would pair with soft contact control and live 3D camera anchors, so small bumps stop causing jams.
- Forecast for 2028–2030, the next hard problem: collecting rare contact data, such as slippery parts, bendable cables and sudden human movements. That may matter more than video generation speed.
- Likely buyers: factory automation teams, warehouse operators, self-driving vehicle fleets, surgical and lab robot builders, and industrial simulation vendors.
- Market view: good-looking video demos with no grounding in physics may become cheap and common.

> **Speaker Notes:** Say plainly that this slide is a forecast and a market view, not a result. Possible products are contact-safe robot control software, physics-checked 3D world simulators for rare-event testing, and low-delay navigation kits anchored to cameras.

---
## Slide 11: Practical Checks Before Adopting Physical Control Systems
*Next steps · about 2.0 minutes*

**Full whitepaper: `whitepapers/wp-03-world-models-and-embodied-physical-control.md`.**

- Read WP-03: Why Soft Grips and Short Lookahead Beat Rigid Planning in the Real World.
- Open all 25 trend packets (Measured) and the 3 pinned papers (Measured). A trend packet is the record file for one trend.
- Run the laptop lab `lab04_compliant_flow_mpc` on your own machine. It needs no graphics card.
- Before anyone publishes a claim, complete human Meaning Review in the Workbench.

> **Speaker Notes:** Close with one concrete step. First, run `python3 labs/run_all_labs.py` and check that the lab numbers from this talk come back. Then pick one trend packet and complete its Meaning Review in the Workbench. Meaning Review is a person checking what a claim means before anyone may publish it. Take questions about real robots and simulators where late feedback caused jams or crashes.
