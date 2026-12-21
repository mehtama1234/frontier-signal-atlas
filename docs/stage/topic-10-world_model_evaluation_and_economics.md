---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World-Model Evaluation, Physics Verification & Deployment Economics
## Measuring True Physics, Scoring Uncertainty, and Sharing Pretraining Cost

- **Topic 10** | **3** source-pinned frontier subtopics
- **Hard Limits Covered:** `incentive_or_proxy_gap` (1) · `information` (1) · `waiting_or_movement` (1)
- **Anchor Repositories:** `frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`
- **Review Gate:** `claims_allowed: false` (human verification required before final approval)

<!-- Speaker Notes: Welcome to Topic 10 on evaluating, verifying, and funding world models. Pretty video clips do not prove physical accuracy, sharp samples do not tell a planner when a future is impossible, and most robotics teams cannot afford to train a giant video model from scratch. All slides remain at claims_allowed: false until human review. -->

---

# Start From Zero: Judging and Paying for a World Model

- A video generator can render crisp lighting while letting solid objects shrink, drift, or pass through walls.
- Safe planning requires three things beyond sharp pictures:
  1. Tests that check real physical laws, command response, and object memory instead of visual polish.
  2. Exact belief scores that tell a planner when a predicted future is genuinely plausible or out of bounds.
  3. Shared pretrained bases and smaller transfer models so teams avoid paying massive video-curation bills alone.

<!-- Speaker Notes: Start from zero. Building a useful world model is not just a graphics problem. You need honest physical tests, calibrated uncertainty scores, and a serving cost structure that fits real hardware budgets. -->

---

# 1. Physics Adherence, Control-Systems Probing & Counterfactual Evaluation

- **Problem:** Video simulators can top visual-realism leaderboards while shrinking objects, ignoring command switches, or forgetting rooms behind the camera.
- **What Changes:** Map different world models to one shared action vocabulary (WorldMark) and grade physical conservation, command latency, and memory against real recordings.
- **Why It Works:** Separating action purity and object persistence from visual sharpness exposes exact physical failures that aesthetic video metrics hide.
- **Hard Limit (`incentive_or_proxy_gap`):** Optimizing for visual polish creates a loose proxy that rewards realistic textures even when basic motion laws break.
- **Disproof Test:** If top visual-realism models automatically rank highest on controlled physics tests and closed-loop robot tasks, dedicated physics benchmarks are unnecessary.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/worldmark-2604.21686.txt` · SHA-256 `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803`

*Visual Cue: 2.5D Isometric Cutaway — High Visual Score vs. Failing Conservation, Command Latency, and Room Memory Probes.*

<!-- Speaker Notes: Visual quality scores are easy to game. New suites like WorldMark and Physics-IQ Verified separate how clean a frame looks from whether the world actually obeys steering commands, keeps object sizes constant, and remembers unseen rooms. -->

---

# 2. Exact-Likelihood Normalizing Flows as Probabilistic World Models

- **Problem:** Diffusion world models draw crisp future frames, yet cannot cheaply compute an exact probability score to flag impossible imagined states.
- **What Changes:** Stack invertible autoregressive Transformer flow blocks with triangular Jacobians and inverse-dynamics shaping so every state maps reversibly to base noise.
- **Why It Works:** Exact invertibility samples distinct future branches and computes exact state likelihood in one pass, catching out-of-distribution hallucinations without averaging modes.
- **Hard Limit (`information`):** Planning safely under uncertainty requires knowing how much evidence supports a predicted branch versus an unsupported hallucination.
- **Disproof Test:** Compare equal-size normalizing-flow and diffusion world models on rollout failure detection; if flows do not beat diffusion, exact likelihood adds no planning gain.
- **Source Pin:** `upenn-cis6280-world-models-concepts-research` · `analysis/why-ladder/st-normalizing-flows-world-models.json` · SHA-256 `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145`

*Visual Cue: 2.5D Isometric Cutaway — Reversible Two-Way Map Scoring Branch Probability and Flagging Hallucinated States.*

<!-- Speaker Notes: Normalizing-flow world models restore exact continuous probability scoring. In cited benchmarks like Push-T, inverse-dynamics geometry shaping lifted success from 34% to 86% and enabled exact 6-step collision readouts, though large-scale 3D robotics tooling remains early. -->

---

# 3. World Foundation Model Data Flywheels, Video Curation & Compute Walls

- **Problem:** Pretraining a 2B–14B video simulator on 200M curated clips exceeds most robotics budgets, while raw web video teaches bad physics from quick cuts.
- **What Changes:** Share open-weight World Foundation Models pretrained on filtered clips (Cosmos-Predict2.5) paired with 3.5x smaller domain transfer models (Cosmos-Transfer2.5).
- **Why It Works:** Centralizing strict video filtering amortizes pretraining cost across industries, while compressed transfer models slash memory traffic and latency during live policy runs.
- **Hard Limit (`waiting_or_movement`):** Uncurated video wastes training compute on camera cuts, while oversized unpruned models stall memory bandwidth inside live simulation loops.
- **Disproof Test:** If tiny in-house simulators trained only on local robot logs match 200M-clip foundation models at lower total compute, broad pretraining is not paying off.
- **Source Pin:** `frontier-signal-atlas` · `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt` · SHA-256 `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe`

*Visual Cue: 2.5D Isometric Cutaway — 200M Curated Clip Pipeline → Shared Base Model → 3.5x Smaller Transfer Engine.*

<!-- Speaker Notes: Most startups cannot afford to clean 200 million video clips and pretrain a 14B world model alone. The stack is splitting into shared open-weight bases plus smaller compressed transfer models, though passive video still lacks exact contact forces and action logs. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All three subtopics remain in `draft_awaiting_meaning_review` pending independent human verification.
- **No Universal Physics Benchmark Coverage:** Standardized action-adapted physical probes remain expensive and still lag fast-changing simulator interfaces.
- **No Passive-Video Contact Force Substitute:** Even 200M curated clips cannot supply exact touch forces or rare machine quirks absent from video telemetry.
- **Pinned Anchor Repositories:**
  - `frontier-signal-atlas` (`data/sources/world-models/worldmark-2604.21686.txt`, `nvidia-cosmos-predict25-2511.00062.txt`)
  - `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/st-normalizing-flows-world-models.json`)

<!-- Speaker Notes: Honesty first: visual polish is not physics, normalizing flows are still maturing for large-scale 3D control, and raw video volume cannot replace action-aligned force telemetry. All drafts remain at claims_allowed: false until human sign-off. Thank you. -->
