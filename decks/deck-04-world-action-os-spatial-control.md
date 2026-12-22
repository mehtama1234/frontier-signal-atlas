# DECK-04: World-Action OS: Steady 3D Maps & Contact-Safe Physical Control

> **Why Realistic Video Pixels Are Not Physics — and How Camera Checks & Hard Force Limits Stop Crashes**
> **Audience:** Robotics, Autonomous Driving & Physical Control Teams · **Duration:** 25 min (11 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: World-Action OS: Steady 3D Maps & Contact-Safe Physical Control
*Conference Track Talk · 25 Minutes · DECK-04 · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Why Realistic Video Pixels Are Not Physics — and How Camera Checks & Hard Force Limits Stop Crashes**

- Hard Limit: Feedback Or Delay
- Covers 5 frontier topics & 25 evidence-pinned trends
- Verified by CPU lab `lab04_compliant_flow_mpc` & 3 pinned papers
- All claims remain draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Introduce World-Action OS: Steady 3D Maps & Contact-Safe Physical Control for Robotics, Autonomous Driving & Physical Control Teams. State the plain question immediately without assuming background.

---
## Slide 2: Why This Is a Real Problem Today
*Plain-Language Puzzle · ~2.5 min · Layout: `problem` · Visual: `iso25d_limit:feedback_or_delay`*

**Why do stiff robots jam and long imaginary plans crash when a tiny bump happens in the real world?**

- Problem: Realistic pictures do not guarantee safe physical motion
- Why it is hard: Real objects obey strict solid contact, gravity, and force limits that cannot be averaged away
- Everyday words: spring, bump, steps, drift, horizon

> **Speaker Notes:** Full context: Video programs can draw scenes that look real for two seconds, yet objects vanish behind corners and robot arms hit tables when they act in the real world. Realistic pictures do not guarantee safe physical motion. Real objects obey strict solid contact, gravity, and force limits that cannot be averaged away. Small prediction mistakes add up step by step and push a moving arm past a hard safety limit before a slow planner can react.

---
## Slide 3: Deep 5-Whys: Tracing the Failure to the Hard Limit
*First-Principles Root Cause · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:world-models-and-embodied-physical-control`*

**Five direct cause-and-effect steps with zero vague words.**

- Why 1: Predicting pixel colors rewards smooth surfaces rather than exact solid contact and object permanence
- Why 2: When the next move depends on the previous predicted position, a tiny error grows larger at every step
- Why 3: The average of going left and going right goes straight into the obstacle
- Why 4: By the time a late correction arrives, real motion has already carried the arm past recovery

> **Speaker Notes:** Full 5-Whys landing on Why 5: Why 5: What hard limit sits at the bottom? Hard Physical Ceiling paired with Late Feedback: solid objects, force limits, and timing delays cannot be softened by averaging.

---
## Slide 4: Why the Modern Fix Works (Direct Cause)
*2.5D System Architecture · ~3.0 min · Layout: `iso25d` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**The planner looks ahead while physical safety limits block any unsafe move**

- What changed: Modern embodied controllers combine few-step straight flow policies, compliant impedance springs, 3D point anchors, and uncertainty-gated lookahead horizons
- Direct cause: Straight flow paths cut inference delay from dozens of steps to a handful, soft impedance bounds peak contact force under millimeter jitter, and shorter lookahead prevents compounding model drift
- Physical rule: A robot arm with a short lookahead and gentle spring adjusts smoothly on contact

> **Speaker Notes:** Walk left-to-right across the 2.5D plate. Full mechanism: Keeping a steady 3D map of where solid objects sit, checking predicted frames against real camera views, and placing hard force limits around every robot command stops drift from turning into a crash. The planner looks ahead while physical safety limits block any unsafe move.

---
## Slide 5: Academia vs. Industrial Lab vs. Industry Reality
*Three-Angle Reality Check · ~3.0 min · Layout: `three_lens` · Visual: `three_lens:world-models-and-embodied-physical-control`*

**Key gaps across 25 pinned trends in this pillar.**

- Receding-Horizon Control with Learned World Models — deploying (feedback or delay)
- Generative Diffusion for Multimodal Robot & Media Control — inflecting (information)
- Compounding Error & Distribution Shift in Imitation Learning — bottlenecked (sample support)
- Compact-State Joint-Embedding Predictors (JEPA) vs. Pixel-Space World Models — inflecting (incentive or proxy gap)

> **Speaker Notes:** Gap diagnoses (SHA-256 pinned): Receding-Horizon Control with Learned World Models [sha256:2dfd4cf2]: Exact reachability grids stall past roughly five or six state dimensions, while learned world models break the exact control-invariance assumptions that guarantee a next feasible plan exists, leaving a gap between fast high-dimensional planning and hard safety certificates. | Generative Diffusion for Multimodal Robot & Media Control [sha256:7cf681d0]: Iterative denoising preserves multi-modal structure that single-pass regression destroys, yet every extra refinement pass adds wall-clock delay; deterministic skipping and action chunking narrow the latency gap but trade off fine-grained reactivity when scenes change mid-chunk.

---
## Slide 6: Measured Verification: lab04_compliant_flow_mpc
*Repeatable CPU Proof · ~2.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Compliant impedance eliminates millimeter-jitter contact jams while uncertainty-gated short horizons prevent compounding world-model drift crashes.**

- Stiff-arm jams (out of 200 contact trials): 170
- Soft-spring jams (out of 200 contact trials): 0
- Long 25-step forecast crashes (out of 200): 106
- Short adaptive 6-step crashes (out of 200): 0

> **Speaker Notes:** Explain that every number on this slide is reproduced deterministically by `python3 labs/run_all_labs.py`.

---
## Slide 7: World-Action OS — Compliant Embodied Control & 3D World Simulators
*Platform Architecture Blueprint · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Combines 4-step straight optimal-transport flow policies, soft impedance compliance, 3D persistent point scaffolds, and uncertainty-gated short short-step lookahead plans so physical robots and driving simulators stay safe under contact jitter and rollout drift**

- Live workspaces: /labs, /atlas
- Failure avoided: Running 50-step curved diffusion with rigid high-gain stiffness in contact-rich manipulation
- Next 2-week target: Validate 4-step OT flow + impedance compliance + async 2 Hz physics conservation probes in Zero-GPU sims

> **Speaker Notes:** Full North Star thesis: Combines 4-step straight optimal-transport flow policies, soft impedance compliance, 3D persistent point scaffolds, and uncertainty-gated short MPC horizons so physical robots and driving simulators stay safe under contact jitter and rollout drift.

---
## Slide 8: Where This Rule Holds — and Where It Stops
*Exact Boundary · No Analogies · ~2.0 min · Layout: `before_after` · Visual: `before_after:world-models-and-embodied-physical-control`*

**Direct cause-and-effect scope without metaphors or shortcuts.**

- Where this rule stops: Overly soft impedance cannot hold precision against heavy external loads, and overly short horizons can miss traps that require multi-step detour planning
- Hard limit that governs this boundary: Feedback Or Delay
- Linked Stress Tests: 4 measured benchmarks

> **Speaker Notes:** Full boundary: Overly soft impedance cannot hold precision against heavy external loads, and overly short horizons can miss traps that require multi-step detour planning.

---
## Slide 9: What Would Prove This Wrong (And What We Do Not Claim)
*Disproof Test & Kill Gates · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:world-models-and-embodied-physical-control`*

**If rigid high-gain control with 50-step diffusion and fixed 25-step lookahead matches compliant 4-step flow and adaptive lookahead on millimeter-jitter insertions, this limit does not bind**

- Kill gate: Kill 3D point hybridization if loop-closure mismatch drop is <3x or if rare-event diversity collapses to static log replay
- Review gate: draft_awaiting_meaning_review (claims_allowed = false)

> **Speaker Notes:** Full disproof test: If rigid high-gain control with 50-step diffusion and fixed 25-step lookahead matches compliant 4-step flow and adaptive lookahead on millimeter-jitter insertions, this limit does not bind.

---
## Slide 10: Where This Field Is Headed & Where Durable Value Accrues
*Next 3–5 Years & Commercial Opportunity (2026–2031) · ~2.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:world-models-and-embodied-physical-control`*

**Factory, warehouse, and field robots run short, camera-checked control loops inside hard force limits while simulators test thousands of rare failure scenes before deployment**

- 2027–2028 shift: Robots and driving simulators adopt fast 4-step action generators paired with soft spring-like contact laws and live 3D camera anchors so small bumps stop causing jams
- Next bottleneck (2028–2030): Collecting rare edge-case physical contact data—slippery parts, deformable cables, sudden human movements—replaces raw video generation speed as the main hurdle
- Who buys: Factory automation teams, warehouse logistics operators, autonomous vehicle fleets, surgical and lab robotics builders, and industrial simulation vendors
- Moat vs. commodity: Pretty video demos with no physical grounding commoditize

> **Speaker Notes:** 2031 picture: Factory, warehouse, and field robots run short, camera-checked control loops inside hard force limits while simulators test thousands of rare failure scenes before deployment. | Winning products: Contact-safe robot control stacks, physics-verified 3D world simulators for rare-event stress testing, and low-delay camera-anchored navigation kits.

---
## Slide 11: Next Steps & Q&A (WP-03)
*Read the Whitepaper & Run the Lab · ~2.0 min · Layout: `qa` · Visual: `iso25d_limit:feedback_or_delay`*

**Full whitepaper: whitepapers/wp-03-world-models-and-embodied-physical-control.md**

- Read WP-03: Why Soft Grips and Short Lookahead Beat Rigid Planning in the Real World
- Inspect all 25 trend packets and 3 pinned papers
- Run laptop Python lab `lab04_compliant_flow_mpc` locally without a GPU
- Complete Human Meaning Review in the Workbench before publishing claims

> **Speaker Notes:** Invite audience questions focused on real production bottlenecks matching this wall.
