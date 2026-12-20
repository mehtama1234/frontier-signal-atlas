# DECK-04: World-Action OS: 4D Spatial Memory & Contact-Safe Physical Control

> **Why Video Pixels Are Not Physics—and How Render-and-Compare + Safety Fences Close the Gap**
> **Audience:** Robotics, Autonomous Driving & Spatial AI Teams · **Duration:** 25 min (10 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: World-Action OS: 4D Spatial Memory & Contact-Safe Physical Control
*Conference Track Talk · 25 Minutes · DECK-04 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Why Video Pixels Are Not Physics—and How Render-and-Compare + Safety Fences Close the Gap**

- Binding Fundamental Limit: Feedback Or Delay
- Covers 5 SOTA themes & 25 evidence-pinned trends
- Backed by Zero-GPU lab `lab04_compliant_flow_mpc` & 3 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce World-Action OS: 4D Spatial Memory & Contact-Safe Physical Control for Robotics, Autonomous Driving & Spatial AI Teams. State the plain question immediately.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:feedback_or_delay`*

**Why do stiff robots jam and long imaginary plans crash when a tiny bump happens in the real world?**

- Video models can paint scenes that look real for two seconds, yet objects vanish behind corners and robot arms smash into tables when they act in the real world. Pretty frames do not guarantee safe physical motion.
- Real motion obeys strict contact, gravity, and torque limits that cannot be averaged away. Small prediction mistakes compound over time and push a moving body past a hard physical boundary before a slow planner can react.
- Everyday words: spring, bump, steps, drift, horizon

> **Speaker Notes:** Ground the talk in everyday words before introducing a single technical term.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Wall
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:world-models-and-embodied-physical-control`*

**Five causal steps with zero circular words.**

- Why 1: Why do impressive video generators fail when asked to steer a real robot or vehicle? -> Pixel prediction rewards smooth textures rather than exact contact forces and solid-object persistence.
- Why 2: Why do tiny position errors ruin multi-second plans? -> When a robot's next move depends on its last imagined state, a millimeter error snowballs step by step.
- Why 3: Why can you not just average two safe paths around an obstacle? -> The average of going left and going right goes straight into the wall.
- Why 4: Why do slow cloud planners miss sudden slips or collisions? -> By the time a delayed correction arrives, real momentum has already carried the arm past recovery.

> **Speaker Notes:** Land on Why 5: The Hard Boundary Constraint (paired with Feedback Delay): solid geometry, contact force, and safety fences cannot be softened by averaging.

---
## Slide 4: Why the Modern SOTA Mechanism Works
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Keeping persistent 3D memory, checking rendered predictions against real camera frames, and wrapping learned motion plans inside hard safety fences prevents drift from becoming a crash. The model imagines futures while physical bounds veto unsafe commands.**

- What changed: Modern embodied controllers combine few-step straight flow policies, compliant impedance springs, 3D point anchors, and uncertainty-gated lookahead horizons.
- Causal mechanism: Straight flow paths cut inference delay from dozens of steps to a handful, soft impedance bounds peak contact force under millimeter jitter, and shorter lookahead prevents compounding model drift.
- Physical picture: Steering a car in thick fog by locking the wheel for ten blocks ahead guarantees a crash, whereas looking two car-lengths ahead with relaxed hands keeps you in the lane.

> **Speaker Notes:** Walk left-to-right across the 2.5D isometric architecture plate.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*3-Lens SOTA Triangulation · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:world-models-and-embodied-physical-control`*

**Key signals across 25 pinned trends in this pillar.**

- Receding-Horizon Control with Learned World Models: Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invar
- Generative Diffusion for Multimodal Robot & Media Control: Iterative denoising preserves multi-modal structure that single-pass regression destroys, yet every extra refinement pass adds wal
- Compounding Error & Distribution Shift in Imitation Learning: Recording flawless demonstrations only thickens coverage where the policy already succeeds; bridging the gap requires deliberate c
- Latent Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models: Latent prediction eliminates the pixel-reconstruction proxy mismatch, but introduces its own collapse and planner-exploitation ris

> **Speaker Notes:** Contrast what theorems prove with what labs ship and where production teams currently hit walls.

---
## Slide 6: Measured Verification: lab04_compliant_flow_mpc
*Deterministic Zero-GPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Compliant impedance eliminates millimeter-jitter contact jams while uncertainty-gated short horizons prevent compounding world-model drift crashes.**

- rigid jams out of 200: 170
- compliant jams out of 200: 0
- fixed h25 crashes out of 200: 106
- adaptive h6 crashes out of 200: 0

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: World-Action OS — Compliant Embodied Control & 3D World Simulators
*Platform North Star Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Combines 4-step straight optimal-transport flow policies, soft impedance compliance, 3D persistent point scaffolds, and uncertainty-gated short MPC horizons so physical robots and driving simulators stay safe under contact jitter and rollout drift.**

- Studio routes: /labs, /atlas
- signal-desk-ui modules: @mehtama1234/signal-desk-ui/vision (ControlGraphStage, ReflexTelemetryHUD, SensorSpectrumViewer, SplatViewport), @mehtama1234/signal-desk-ui/three (3D point-anchor & splat viewports)
- Anti-pattern avoided: Running 50-step curved diffusion with rigid high-gain stiffness in contact-rich manipulation.

> **Speaker Notes:** Connect the research findings directly to the production platform architecture and Signal-Desk UI boards.

---
## Slide 8: Everyday Mental Model — And Where It Stops
*Analogy & Honest Boundary · ~2.0 min · Layout: `before_after` · Visual: `before_after:world-models-and-embodied-physical-control`*

**Every analogy illuminates a mechanism and hides a limit.**

- Familiar situation: Inserting a house key into a lock by feeling gentle resistance with your wrist instead of ramming it straight with a locked arm.
- What the analogy does NOT preserve: Human fingers have dense tactile nerves and sub-millisecond spinal reflexes that visual-only robot cameras lack.
- Linked Collision Bets: 4 measured bets

> **Speaker Notes:** Explicitly call out what the analogy does not preserve—this prevents audience over-generalization.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:world-models-and-embodied-physical-control`*

**If rigid high-gain control with 50-step diffusion and fixed 25-step lookahead matches compliant 4-step flow and adaptive lookahead on millimeter-jitter insertions, this limit does not bind.**

- Kill gate: K
- Kill gate: i
- Kill gate: l
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** State the exact falsification criterion clearly.

---
## Slide 10: Next Steps & Q&A (WP-03)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:feedback_or_delay`*

**Full whitepaper: whitepapers/wp-03-world-models-and-embodied-physical-control.md**

- Read WP-03: Why Soft Grips and Short Lookahead Beat Rigid Planning in the Real World
- Inspect all 25 trend packets and 3 pinned papers
- Run Zero-GPU lab `lab04_compliant_flow_mpc` locally in Python
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
