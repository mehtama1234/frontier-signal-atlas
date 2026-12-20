---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# World-Model Evaluation, Physics Verification & Deployment Economics
## Frontier Topic Conference Deck (`world_model_evaluation_and_economics`)

- **Subtopic Count:** 3 pinned frontier subtopics
- **Primary Fundamental Limits:** `information` (1), `waiting_or_movement` (1), `incentive_or_proxy_gap` (1)
- **Maturity Distribution:** `bottlenecked` (1), `emerging` (1), `inflecting` (1)
- **Provenance Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
- **Pinned Source:** `platform/frontend/src/data/frontier-landscape.json` (`4ae0347063525d98...`)

<!-- Speaker Notes: Welcome to the topic-specific deck for World-Model Evaluation, Physics Verification & Deployment Economics. We cover 3 pinned subtopics anchored to 2 course repositories. Remind the audience that claims_allowed: false holds across every slide until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: World-Model Evaluation, Physics Verification & Deployment Economics

In everyday terms, **World-Model Evaluation, Physics Verification & Deployment Economics** asks where real systems hit hard physical, data, time, or rule walls across **3 concrete subproblems**.
The binding walls here are Information Limit (`information`); Waiting or Movement Limit (`waiting_or_movement`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Information Limit**: You cannot recover a hidden signal that was never measured, or that got mixed away before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Physics Adherence, Control-Systems Probing & Counterfactual Evaluation | `bottlenecked` | `incentive_or_proxy_gap` |
| 2 | Exact-Likelihood Normalizing Flows as Probabilistic World Models | `emerging` | `information` |
| 3 | World Foundation Model Data Flywheels, Video Curation & Compute Walls | `inflecting` | `waiting_or_movement` |

### 2.5D Isometric Cutaway Specification

- **Base Slab (First Principles):** Course anchors (`frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`) supplying formal bounds and Zero-GPU checks.
- **Mid Cutaway (Mechanisms):** 3 parallel tracks showing the exact mechanism and answer-changing condition for each subtopic.
- **Barrier Wall (Fundamental Limits):** Cross-section walls labeled `information` (1), `waiting_or_movement` (1), `incentive_or_proxy_gap` (1) showing where naive scaling stalls.
- **Top Callout (Falsification & Gate):** Disproof tests per track plus `claims_allowed: false` human Meaning Review checkpoint.

<!-- Speaker Notes: Frame World-Model Evaluation, Physics Verification & Deployment Economics in plain language before diving into mechanisms. Point to the 2.5D Isometric Cutaway spec: start at the course foundation slab, trace each subtopic mechanism up to the binding limit wall, and highlight the disproof test at the top. -->

---

# Subtopic 1/3: Physics Adherence, Control-Systems Probing & Counterfactual Evaluation
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can a video simulator win every beauty contest yet still fail simple real-world physics tests?
- **Why It Is Hard:** Even strict physics tests stop telling the full story if every model cheats on fixed public test clips instead of facing fresh unseen physical setups.
- **Why the Mechanism Works:** Separating action responsiveness, object persistence, and physical conservation from visual polish reveals exact failure modes—such as shrinking objects, sluggish command switches, or forgotten rooms—that aesthetic video scores hide.
- **Fundamental Limit (`incentive_or_proxy_gap`):** Optimizing models against visual-quality proxies creates a classic proxy gap where generators look photorealistic to human eyes while violating basic physical laws required for planning and control.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* New 2025–2026 evaluation suites expose a sharp split between visual realism and physical understanding: WorldModelBench (67K human labels across 14 models) flags mass-conservation violations missed by video-quality scores, WorldScore (3,000 test cases) unifies 3D/4D/video controllability, Physics-IQ Verified (refining 57.6% of samples) shifts model rankings (Kendall's tau = 0.46), and WorldMark (500 standardized cases across 10 models) probes interactive response latency, direction purity, and world memory through a control-systems lens.
  - *Industrial Lab:* Labs still market video world models primarily with cherry-picked visual demos and aesthetic leaderboards, yet internal safety and robotics teams increasingly rely on closed-loop downstream task success and bespoke controlled physical-experiment recordings to choose backbones.
  - *Industry:* Autonomous-driving and robotics engineering teams cannot deploy a simulator into safety sign-off or policy training based on visual polish alone, because a single unphysical teleporting object or delayed response to a command switch invalidates closed-loop testing.
  - *Gap Diagnosis:* Visual fidelity scores act as a weak and easily gamed proxy for world-model competence, while building standardized, action-adapted, human-verified physical benchmarks remains expensive and slow to keep pace with heterogeneous model interfaces.
- **Disproof Test:** If models ranked highest on visual-realism leaderboards consistently rank highest on controlled real-world physics tests, per-axis command purity, and closed-loop robot success without bespoke physics benchmarks, then the visual-proxy gap is overstated.
- **SHA-256 Source Pin:** `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803` (`frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt`)

<!-- Speaker Notes: Everyday picture for Physics Adherence, Control-Systems Probing & Counterfactual Evaluation: Picture buying a bridge by judging how glossy the paint looks in a brochure instead of driving a heavy truck across it and measuring how much the deck sags. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 7e12f9cb3e2ff54c... (claims_allowed: false). -->

---

# Subtopic 2/3: Exact-Likelihood Normalizing Flows as Probabilistic World Models
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does being able to score how believable a predicted future is—not just draw one—matter for safe planning?
- **Why It Is Hard:** Exact scoring stops helping if the reversible layers are too rigid to represent sharp contact jumps or too slow to run inside a tight real-time control loop.
- **Why the Mechanism Works:** Exact invertibility lets the world model both sample sharp multimodal future branches and compute the exact likelihood of any candidate next state in one pass, flagging out-of-distribution hallucinations and preserving distinct physical branches without mode averaging.
- **Fundamental Limit (`information`):** Planning under uncertainty requires knowing how much information supports a predicted branch versus whether a planner has wandered into an unsupported hallucination.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Recent autoregressive Transformer normalizing flows (TARFlow, STARFlow, STARFlow-V, STARFlow2) revive exact continuous log-likelihood modeling via triangular Jacobians and noise-augmented Tweedie denoising, while Normalizing Flow World Models (NFWM) show that inverse-dynamics geometry shaping lifts Push-T success from 34% to 86% and enables exact 6-step collision readout (0.97 vs. 0.05–0.07) on multimodal branching tasks.
  - *Industrial Lab:* While most frontier labs default to latent diffusion or flow matching for video generation, specialized research groups are testing scalable Transformer flows (STARFlow FID 2.40, STARFlow-V VBench 78.67/79.70) because invertible mappings provide exact density evaluation, zero-cost out-of-distribution scoring, and exact multimodal branching likelihoods.
  - *Industry:* Production robotics and safety-critical planning teams need calibrated uncertainty—knowing when an imagined state is impossible or out-of-distribution—yet normalizing flows still face adoption hurdles around invertible-block compute overhead and mature tooling compared to diffusion DiTs.
  - *Gap Diagnosis:* Diffusion and flow-matching world models generate crisp samples but cannot cheaply evaluate exact state likelihoods for uncertainty-aware planning, whereas Transformer normalizing flows restore exact likelihoods at competitive visual fidelity yet remain early in large-scale 3D and robotics deployment.
- **Disproof Test:** If an exact-likelihood normalizing-flow world model cannot beat a diffusion world model of equal parameter count at detecting out-of-distribution rollout failures or scoring multimodal branching outcomes, then exact density tractability does not translate into a planning advantage.
- **SHA-256 Source Pin:** `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json`)

<!-- Speaker Notes: Everyday picture for Exact-Likelihood Normalizing Flows as Probabilistic World Models: Picture a two-way translator who not only writes fluent sentences in a new language, but can also translate any sentence back word-for-word to prove whether it matches a real fact or was made up. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: 717427433a29a52c... (claims_allowed: false). -->

---

# Subtopic 3/3: World Foundation Model Data Flywheels, Video Curation & Compute Walls
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why are physical-AI teams shifting from building tiny custom simulators to adapting giant shared video world models?
- **Why It Is Hard:** A shared video base hits a ceiling when the task depends on exact touch forces, rare machine quirks, or action logs that passive video clips never show.
- **Why the Mechanism Works:** Centralizing video curation and broad physical pretraining amortizes the steep compute cost across downstream domains, while smaller specialized transfer models cut inference memory traffic and wall-clock latency during synthetic data generation and policy testing.
- **Fundamental Limit (`waiting_or_movement`):** Video world models face twin bottlenecks of data-curation cost and inference memory movement: uncurated web video wastes training flops on cuts and camera shake, while oversized unpruned models stall real-time simulation loops.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Scaling and systems analyses show that naive scraped web video lacks four ingredients required for physical world modeling—action conditioning, counterfactual coverage, physically informative contact, and verified ground truth—while long-horizon spatiotemporal attention hits quadratic compute and KV-cache memory-movement walls.
  - *Industrial Lab:* NVIDIA's Cosmos platform (Cosmos-Predict1 -> Cosmos-Predict2.5 2B/14B trained on 200M curated video clips with RL post-training and Cosmos-Reason1 grounding, plus Cosmos-Transfer2.5 at 3.5x smaller size) exemplifies the industrial shift toward open-weight World Foundation Models (WFMs) built on massive video curation pipelines and Sim2Real/Real2Real translation.
  - *Industry:* Robotics and AV startups cannot afford to pretrain 14B-parameter video world models on 200M clips from scratch, so the commercial stack is bifurcating into hyperscaler/chip-vendor open-weight WFMs plus domain-specific post-training and compressed transfer models that fit operational latency and GPU budgets.
  - *Gap Diagnosis:* Massive video curation and open-weight WFM platforms lower the barrier to photorealistic simulation, yet raw video volume alone hits a hard ceiling without action-aligned telemetry, 3D geometry, and memory-bounded inference architectures.
- **Disproof Test:** If small domain-specific simulators trained solely on in-house robot or driving logs match the physical generalization and synthetic-data value of 200M-clip pretrained World Foundation Models at lower total compute cost, then general WFM pretraining is not paying off.
- **SHA-256 Source Pin:** `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe` (`frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt`)

<!-- Speaker Notes: Everyday picture for World Foundation Model Data Flywheels, Video Curation & Compute Walls: Picture building a commercial kitchen: instead of every chef smelting their own steel and forging pans from ore, one foundry stamps durable base cookware and each chef seasons it for their own menu so meals leave the stove on time. Emphasize the 3-Lens gap diagnosis and walk through the disproof test before moving on. Provenance pin: a4be98c9b07a80f0... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `world_model_evaluation_and_economics` remain in `draft_awaiting_meaning_review` status until a human reviewer completes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Telemetry:** Every line in this deck is deterministically rendered from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated `answer_changing_condition`; run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt` (`7e12f9cb3e2ff54c...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json` (`717427433a29a52c...`)
  - `frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt` (`a4be98c9b07a80f0...`)
- **Companion Whitepaper:** `docs/whitepapers/world_model_evaluation_and_economics.md`

<!-- Speaker Notes: Close the World-Model Evaluation, Physics Verification & Deployment Economics deck by making the evidence boundaries explicit. None of these slides are human-approved production claims yet (claims_allowed: false). Direct listeners to the listed course anchors and companion whitepaper for primary inspection. -->
