---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Sharp Video Clips Hide Broken Physics Until Command Probes, Exact Crash Scores, and Shared Bases Land
## Direct motion checks, reversible plausibility scoring, and 3.5x smaller transfer models govern safe deployment

- Why sharp-looking video clips still hide broken gravity, mass, and contact rules.
- How reversible two-way models score rare physical failures honestly.
- Why raw video curation and compute bills decide which world models can scale.
- Commercial tools for physics probing, uncertainty audits, and curated training workflows.

<!-- Speaker Notes: Welcome to this session on evaluating, verifying, and funding world models. Pretty video clips do not prove physical accuracy, sharp samples do not tell a planner when a future is impossible, and most robotics teams cannot afford to train a giant video model from scratch. All slides remain at claims_allowed: false until human review. -->

---

# Safe Robot Planning Requires Constant Object Size, Exact Crash Odds, and Shared Pretraining Bills

- Suppose a video predictor draws a 10 cm steel block sliding across a table.
- The picture can look sharp while the block shrinks to 7 cm or passes through a wall.
- Safe planning needs three things beyond clean pictures:
 1. Direct tests of object size, command response, and off-camera room memory.
 2. Exact plausibility scores that flag impossible 0.01% futures before a planner acts.
 3. Shared pretrained bases and 3.5x smaller transfer models to split 200-million-clip bills.

<!-- Speaker Notes: Start from zero. Building a useful world model is not just a graphics problem. You need honest physical tests, exact plausibility scores, and a running cost that fits real hardware budgets. -->

---

# 1. Command-Matched Physics Probes Catch Shrinking Cups and Four-Frame Lag Behind 95/100 Visual Scores

- **Problem:** A robot orders "move right 10 cm," yet a predictor shrinks the cup to 7 cm or lags 4 frames. Visual sharpness still scores 95 out of 100.
- **What Changes:** Suites map models to one shared command list (`WorldMark`) and grade size conservation, command lag, and room memory against real video.
- **Why It Works:** Testing motion and memory apart from picture polish catches exact control bugs that visual charts hide.
- **Hard Limit (`incentive_or_proxy_gap`):** Chasing visual polish rewards crisp pixels even when basic motion laws break.
- **Disproof Test:** If top visual-polish models also rank first on real physics probes and robot control tasks, separate physics tests are unnecessary.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/worldmark-2604.21686.txt` · verified source fingerprint `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803`

*Visual Cue: 2.5D Isometric Cutaway — High Visual Score vs. Failing Conservation, Command Lag, and Room Memory Probes.*

<!-- Speaker Notes: Visual quality scores are easy to game. New suites like WorldMark and Physics-IQ Verified separate how clean a frame looks from whether the world actually obeys steering commands, keeps object sizes constant, and remembers unseen rooms. -->

---

# 2. Reversible Two-Way Layers Output Exact 0.01% Wall-Pass Scores Without Blurring Split Branches

- **Problem:** A ball can bounce left (50%) or right (50%), while passing through a wall has 0.01% chance. Noise-cleaning video models cannot output that exact 0.01% score.
- **What Changes:** Stack reversible two-way math layers shaped by real frame-to-frame actions so every state maps cleanly to simple random numbers and back.
- **Why It Works:** One forward pass draws separate left or right branches and scores exact state plausibility, flagging 0.01% wall-passes without blurring outcomes.
- **Hard Limit (`information`):** Safe planning requires knowing how much past data supports a predicted branch versus an invented event.
- **Disproof Test:** Compare equal-size reversible-layer and noise-cleaning world models on crash detection; if reversible layers do not win, exact scoring adds no gain.
- **Source Pin:** `upenn-cis6280-world-models-concepts-research` · `analysis/why-ladder/st-normalizing-flows-world-models.json` · verified source fingerprint `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145`

*Visual Cue: 2.5D Isometric Cutaway — Reversible Two-Way Map Scoring Branch Probability and Flagging Impossible States.*

<!-- Speaker Notes: Reversible-layer world models restore exact probability scoring. In cited Push-T tests, action-shaped geometry lifted success from 34% to 86% and enabled exact 6-step collision readouts, though large-scale 3D robotics tooling remains early. -->

---

# 3. Shared 200-Million-Clip Bases and 3.5x Smaller Transfer Models Cut Pretraining and Live Loop Costs

- **Problem:** Training a 14B-weight predictor on 200M filtered clips exceeds most budgets. Raw web clips jump scenes every 3 seconds, and giant models stall live loops.
- **What Changes:** Share open-weight base predictors trained on filtered clips (`Cosmos-Predict2.5`, 2B–14B) paired with 3.5x smaller transfer models (`Cosmos-Transfer2.5`).
- **Why It Works:** One shared filtering run splits the 200M-clip bill across teams, while a 3.5x smaller model moves 3.5x fewer weights per frame during live tests.
- **Hard Limit (`waiting_or_movement`):** Raw video wastes training chips on scene cuts, while unpruned models clog memory pipes inside live robot loops.
- **Disproof Test:** If tiny predictors trained only on local robot logs match 200M-clip base models at lower total compute, broad pretraining fails.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt` · verified source fingerprint `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe`

*Visual Cue: 2.5D Isometric Cutaway — 200M Filtered Clip Workflow → Shared Base Model → 3.5x Smaller Transfer Engine.*

<!-- Speaker Notes: Most startups cannot afford to clean 200 million video clips and train a 14B world model alone. The stack is splitting into shared open-weight bases plus 3.5x smaller transfer models, though passive video still lacks exact touch forces and action logs. -->

---

# Next 3–5 Years: Command-Matched Physics Probes and Touch-Force Logs Replace Visual-Sharpness Charts

- **Engineering Milestones:** Shared command-matched physics suites will replace visual-polish charts. Reversible-layer scorers will reach 3D robot arms, and 3.5x smaller transfer models will hit live 10-frame-per-second loops.
- **Walls That Move Next:** Shared open bases ease the 200-million-clip `waiting_or_movement` bill. The main limit shifts to missing touch-force logs (`information`) and private non-leaked physics probes (`incentive_or_proxy_gap`).
- **Measurable Debate Test:** Grade simulators on unseen physical push-and-grasp tasks with 0.01% crash scoring; matching real robot failure ranks settles the debate.
- **What Stalls:** Visual-sharpness leaderboards lose buyer trust, and passive web-video scaling alone stalls on tight contact tasks that require exact force and torque readings.

*Visual Cue: 2.5D Isometric Cutaway — Shared 200M-Clip Base + Touch-Force Add-On → Live 10-fps Verified Robot Loop.*

<!-- Speaker Notes: Over the next three to five years, world-model buyers stop grading picture polish and demand command-matched physics probes plus exact crash probabilities. Shared open bases cut raw video pretraining costs, which pushes the true wall onto touch forces, contact physics, and live 10-frame-per-second speed. -->

---

# Adapting an Open Base for $250,000 Saves $4,750,000 Over $5,000,000 Scratch Video Pretraining

- **Who Pays:** Warehouse robotics firms, factory automation builders, self-driving teams, and defense simulation buyers pay for safe simulator screening before hardware runs.
- **Plain Unit Economics:** Suppose pretraining a 14B predictor from scratch costs $5,000,000 in chips and curation. Adapting an open base with a 3.5x smaller transfer model for $250,000 saves $4,750,000 (20x less).
- **Where Durable Value Sits:** Raw open video bases are free; durable advantage sits in force-and-action robot logs, private physics grading suites, and exact crash-scoring plugins.
- **Concrete Product Wedges:** Robotics startups should buy open base weights and managed physics grading suites while building proprietary contact-force datasets on their own hardware.

*Visual Cue: 2.5D Isometric Cutaway — $5M Scratch Pretraining vs. $250k Transfer Adaptation + Private Physics Audit Suite.*

<!-- Speaker Notes: Most robotics companies cannot justify a five-million-dollar video pretraining run. The winning business model is adapting an open base for a fraction of the cost and investing capital in proprietary touch-force logs and independent physics test suites. -->

---

# Scope Boundary: Draft Physics Probes Remain Early and Passive Video Cannot Replace Touch-Force Logs

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics remain in draft awaiting human review pending independent human verification.
- **No Universal Physics Benchmark Coverage:** Standardized command-matched physical probes remain costly and still trail fast-changing simulator interfaces.
- **No Passive-Video Contact Force Substitute:** Even 200M filtered clips cannot supply exact touch forces or rare machine quirks absent from camera logs.
- **Pinned Anchor Repositories:**
 - `frontier-signal-atlas` (`data/sources/world-models/worldmark-2604.21686.txt`, `nvidia-cosmos-predict25-2511.00062.txt`)
 - `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/st-normalizing-flows-world-models.json`)

<!-- Speaker Notes: Honesty first: visual polish is not physics, reversible-layer models are still maturing for large 3D robots, and raw video volume cannot replace exact force logs. All drafts remain at claims_allowed: false until human sign-off. Thank you. -->
