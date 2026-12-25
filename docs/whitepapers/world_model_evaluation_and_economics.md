# Sharp Video Clips Hide Broken Physics Until Command Probes, Exact Crash Scores, and Shared Bases Land
## Direct motion checks, reversible plausibility scoring, and 3.5x smaller transfer models govern safe deployment

---

## 1. Safe Robot Planning Requires Constant Object Size, Exact Crash Odds, and Shared Pretraining Bills

Suppose a video predictor draws a 10 cm steel block sliding across a table. The lighting looks real, yet the block shrinks to 7 cm and passes through a wall. Judging simulators by picture polish alone leads teams to ship broken planners.

Turning world models into dependable engineering tools requires solving three linked problems. First, teams must measure object size, command delay. Also, room memory directly instead of grading visual polish. Second, safe planners need an exact plausibility score for each predicted step instead of just one sharp picture. Third, teams must split the huge bill of filtering 200 million video clips while keeping live models small enough to run fast.

Each challenge bottoms out in a hard limit: misleading score proxies, missing uncertainty information, and heavy data-movement walls.

---

## 2. Command Probes, Exact Crash Scores, and Shared Bases Expose Today's Physics and Cost Walls

### 2.1 Command-Matched Physics Probes Catch Shrinking Cups and Four-Frame Lag Behind 95/100 Visual Scores

**Why It Is a Problem:** Suppose a robot orders "move right 10 cm," yet a video predictor shrinks the cup from 10 cm to 7 cm or lags 4 frames. A visual sharpness chart can still grade that clip 95 out of 100. Ranking simulators by clean frames hides broken motion, command lag. Also, rooms vanishing behind the camera.

**What Physically Changes & Why It Works:** Modern test suites map different predictors into one shared command vocabulary (`WorldMark`). They measure object-size conservation, command delay, direction accuracy. Also, off-camera room memory against real clips (`Physics-IQ Verified`, `WorldModelBench`, `WorldScore`). Separating motion rules from picture polish isolates exact control failures.

**Hard Limit (`incentive_or_proxy_gap`):** Tuning models for visual polish rewards crisp pixels that break basic motion laws. Even strict physics suites fail if models memorize fixed public test clips instead of facing fresh unseen setups.

**What Proves It Wrong:** Compare top-ranked models on visual-polish charts against real physics tests, command accuracy probes. Also, live robot tasks. If visual winners also win physics and robot tests, the visual-proxy gap is overstated.

- **Anchor Repo:** `frontier-signal-atlas` (`data/sources/world-models/worldmark-2604.21686.txt`)
- **Pinned SHA-256:** `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803`

### 2.2 Reversible Two-Way Layers Output Exact 0.01% Wall-Pass Scores Without Blurring Split Branches

**Why It Is a Problem:** Suppose a rolling ball can bounce left (50% chance) or right (50% chance). Meanwhile, passing through a solid wall has 0.01% chance. Noise-cleaning video predictors draw crisp clips, yet cannot cheaply compute that exact 0.01% score. Without a clear plausibility number, a planner cannot tell real branches apart from invented events.

**What Physically Changes & Why It Works:** Reversible-layer world models stack two-way math blocks shaped by the real actions connecting two frames. Every physical state maps cleanly to simple random numbers and back without losing information. In one forward pass, the model draws separate left or right branches and outputs an exact plausibility score without averaging them together.

**Hard Limit (`information`):** Safe planning under uncertainty requires knowing how much past data supports a predicted branch. Exact scoring stops helping if reversible layers are too stiff for sharp contact collisions or too slow for live robot loops.

**What Proves It Wrong:** Test a reversible-layer world model against an equal-size noise-cleaning predictor on unseen crash detection and multi-branch scoring. If exact scores do not improve failure detection, exact scoring adds no planning gain.

- **Anchor Repo:** `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/st-normalizing-flows-world-models.json`)
- **Pinned SHA-256:** `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145`

### 2.3 Shared 200-Million-Clip Bases and 3.5x Smaller Transfer Models Cut Pretraining and Live Loop Costs

**Why It Is a Problem:** Training a visual simulator on small local robot logs fails the moment lighting or objects change. Yet training a 14-billion-weight predictor on 200 million filtered clips exceeds most budgets. Raw web video jumps scenes every 3 seconds, teaching broken motion. Meanwhile, giant unpruned models stall live 10-frame-per-second loops.

**What Physically Changes & Why It Works:** Shared platforms filter 200 million clips into one open-weight base predictor (2B–14B weights) paired with 3.5x smaller task-transfer models tuned with trial-and-error feedback. One shared filtering run splits the giant training bill across many teams. A 3.5x smaller transfer model moves 3.5x fewer weights per frame during live testing.

**Hard Limit (`waiting_or_movement`):** Video predictors hit twin walls of clip-filtering compute and live memory movement. A shared video base hits a ceiling when tasks need exact touch forces, machine quirks, or action logs absent from passive camera video.

**What Proves It Wrong:** Train small local simulators solely on in-house robot or driving logs. If they match 200M-clip pretrained base models on unseen physical scenes at lower total compute cost, broad pretraining is not paying off.

- **Anchor Repo:** `frontier-signal-atlas` (`data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt`)
- **Pinned SHA-256:** `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe`

---

## 3. Next 3–5 Years: Command-Matched Physics Probes and Touch-Force Logs Replace Visual-Sharpness Charts

**Concrete Engineering Milestones:** Over the next 3 to 5 years, standardized command-matched physics probes will replace visual-sharpness scores as the buying gate for robotics simulators. Reversible-layer probability scorers will scale from 2D push tasks to 3D articulated robot arms so planners get exact 0.01% crash warnings in one forward pass. Meanwhile, 3.5x smaller task-transfer models will run reliably inside live 10-frame-per-second control loops on single workstation chips.

**Which Walls Move Next:** Shared 200-million-clip open bases and smaller transfer models ease the `waiting_or_movement` cost of video curation and live serving. As raw video pretraining gets cheaper, the primary wall moves to `information` gaps—specifically exact touch forces, joint torques. Also, slip friction absent from passive camera video. Keeping private unseen test scenes fresh also addresses the `incentive_or_proxy_gap` of memorized public clips.

**Measurable Test That Settles the Debate:** Rank candidate world models on unseen physical contact tasks using exact crash-detection scores and live robot transfer rates. If models with exact probability scoring and command-matched physics grades reliably predict real hardware success without expensive physical trials, the evaluation stack has succeeded.

**What Stalls:** Pure visual-sharpness leaderboards will stall as engineering procurement gates because 95/100 frame polish still permits shrinking cups and 4-frame command lag. Scaling passive web video alone will also stall on delicate assembly tasks that require contact-force readings rather than pixels.

---

## 4. Adapting an Open Base for $250,000 Saves $4,750,000 Over $5,000,000 Scratch Video Pretraining

**Who Pays:** Warehouse robotics operators, factory automation suppliers, autonomous vehicle teams. Also, industrial simulation vendors pay for trustworthy virtual testing and affordable model adaptation. They need simulators that catch crashes before expensive robot arms collide in production.

**Unit Economics in Plain Numbers:** Suppose filtering 200 million video clips and pretraining a 14-billion-weight base predictor from scratch costs $5,000,000 in compute and engineering time. Suppose a robotics team instead starts from an open base and adapts a 3.5x smaller transfer model on local robot logs for $250,000. That cuts upfront spend by $4,750,000 (20x less) while moving 3.5x fewer weights per frame during live testing.

**Where Durable Value Sits (Build vs. Buy & Proprietary Edge):** Open-weight video base models are rapidly becoming shared public utilities. Durable commercial advantage sits in proprietary action-and-force robot logs, independent third-party physics certification suites. Also, fast crash-scoring modules. Most robotics firms should adopt open base predictors and external physics grading tools while building proprietary contact-force datasets on their own machines.

**Concrete Product Wedges:**
1. **Independent Physics Certification Service:** A neutral test suite that grades vendor world models on unseen object-size conservation, command lag, and off-camera room memory.
2. **Exact Crash-Score Safety Wrapper:** A reversible-layer plausibility checker that flags 0.01% impossible states and halts unsafe robot plans before execution.
3. **Force-Paired Video Adaptation Kit:** A data-recording and transfer pipeline that pairs open video bases with local wrist-force and joint-torque logs for factory tasks.

---

## 5. Scope Boundary: Draft Physics Probes Remain Early and Passive Video Cannot Replace Touch-Force Logs

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All 3 subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer completes review.
2. **No Universal Deployment Cost Curve:** Total compute savings depend on whether passive video training transfers to contact-rich tasks without heavy real-world tuning.
3. **Pinned Course Anchors:** All 3 subtopics above are anchored to `frontier-signal-atlas` and `upenn-cis6280-world-models-concepts-research`.
