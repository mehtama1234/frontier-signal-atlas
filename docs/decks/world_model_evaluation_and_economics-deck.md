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

<!-- Speaker Notes: Welcome to the topic deck for World-Model Evaluation, Physics Verification & Deployment Economics. We cover 3 pinned subtopics anchored to 2 course repositories. Every slide stays at claims_allowed: false until human Meaning Review is completed. -->

---

# Plain-Language Big Picture: World-Model Evaluation, Physics Verification & Deployment Economics

### Plain-English Topic Primer (Zero Background Needed)

A video simulator can look sharp to the human eye while still breaking basic laws of motion, solid contact, or cause and effect. This topic studies how to test whether a learned world simulator actually obeys physics instead of just generating pretty frames. It also tracks the real computing cost of collecting video data, filtering bad clips, and running long simulations. Without hard physics checks and clear cost bounds, teams spend huge budgets on simulators that fail the first time a controller relies on them.

**Binding Limits Here:** Information Limit (`information`); Waiting or Movement Limit (`waiting_or_movement`); Incentive or Proxy Gap (`incentive_or_proxy_gap`). For example, **Information Limit**: A system cannot recover a hidden fact that was never measured, or that was lost before the decision.

| # | Subtopic | Maturity | Fundamental Limit |
| ---: | --- | --- | --- |
| 1 | Physics Adherence, Control-Systems Probing & Counterfactual Evaluation | `bottlenecked` | `incentive_or_proxy_gap` |
| 2 | Exact-Likelihood Normalizing Flows as Probabilistic World Models | `emerging` | `information` |
| 3 | World Foundation Model Data Flywheels, Video Curation & Compute Walls | `inflecting` | `waiting_or_movement` |

### 2.5D Isometric Cutaway Specification

- **Base Layer (First Principles):** Course anchors (`frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`) supply formal bounds and fast CPU checks.
- **Middle Layer (Mechanisms):** 3 direct system tracks show each exact change and failure condition.
- **Limit Boundary (Hard Walls):** Cross-section markers labeled `information` (1), `waiting_or_movement` (1), `incentive_or_proxy_gap` (1) mark where simple scaling stops working.
- **Top Layer (Disproof & Gate):** Disproof tests per track sit under the `claims_allowed: false` human Meaning Review gate.

<!-- Speaker Notes: Start by reading the Plain-English Topic Primer for World-Model Evaluation, Physics Verification & Deployment Economics so anyone with zero background understands the real-world problem first. Then use the 2.5D Isometric Cutaway layout to trace from course foundations through each mechanism to its hard limit and disproof test. -->

---

# Words Defined Before You Read
## Plain-English Terms Used in This Deck (3 terms)

| Word or Term | Plain-English Meaning |
| --- | --- |
| `kv-cache` | A saved memory table of past key and value numbers from earlier words so the program does not recompute the whole prompt on every new word. |
| `autoregressive` | Generating an answer one piece at a time, where each new piece depends on every piece already written. |
| `counterfactual` | A structured what-if test that alters one factor while holding the rest of the scenario fixed to measure its causal effect. |

<!-- Speaker Notes: Define only the exact technical words that appear in the World-Model Evaluation, Physics Verification & Deployment Economics slides before diving into the mechanisms. Readers need zero prior background to follow the rest of the deck. -->

---

# Subtopic 1/3: Physics Adherence, Control-Systems Probing & Counterfactual Evaluation
**Maturity:** `bottlenecked` | **Fundamental Limit:** `incentive_or_proxy_gap` (Incentive or Proxy Gap) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why can a video simulator win every beauty contest yet still fail simple real-world physics tests?
- **When This Answer Flips:** Even strict physics tests stop telling the full story if every model cheats on fixed public test clips instead of facing fresh unseen physical setups.
- **What Actually Changes:** Instead of ranking world models by visual sharpness or single collapsed path errors. New evaluation suites map heterogeneous models into a shared action vocabulary (WorldMark) and test physical conservation, per-axis command response latency, direction purity. In addition, world memory against controlled real-world recordings (Physics-IQ Verified, WorldModelBench, WorldScore).
- **Why the Mechanism Works:** Separating action responsiveness, object persistence, and physical conservation from visual polish reveals exact failure modes. Such as shrinking objects, sluggish command switches, or forgotten rooms—that aesthetic video scores hide.
- **Fundamental Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Optimizing models against visual-quality proxies creates a classic proxy gap where generators look photorealistic to human eyes. At the same time, violating basic physical laws required for planning and control.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* New 2025–2026 evaluation suites expose a sharp split between visual realism and physical understanding. WorldModelBench (67K human labels across 14 models) flags mass-conservation violations missed by video-quality scores. WorldScore (3,000 test cases) unifies 3D/4D/video controllability, Physics-IQ Verified (refining 57.6% of samples) shifts model rankings (Kendall's tau = 0.46). In addition, WorldMark (500 standardized cases across 10 models) probes interactive response latency, direction purity, and world memory through a control-systems lens.
  - *Industrial Lab:* Labs still market video world models primarily with cherry-picked visual demos and aesthetic leaderboards. Yet internal safety and robotics teams increasingly rely on closed-loop downstream task success and bespoke controlled physical-experiment recordings to choose backbones.
  - *Industry:* Autonomous-driving and robotics engineering teams cannot deploy a simulator into safety sign-off or policy training based on visual polish alone. This happens because a single unphysical teleporting object or delayed response to a command switch invalidates closed-loop testing.
  - *Gap Diagnosis:* Visual fidelity scores act as a weak and easily gamed proxy for world-model competence. At the same time, building standardized, action-adapted, human-verified physical benchmarks remains expensive and slow to keep pace with heterogeneous model interfaces.
- **Disproof Test:** If models ranked highest on visual-realism leaderboards consistently rank highest on controlled real-world physics tests, per-axis command purity. In addition, closed-loop robot success without bespoke physics benchmarks, then the visual-proxy gap is overstated.
- **SHA-256 Source Pin:** `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803` (`frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt`)

<!-- Speaker Notes: Direct system explanation for Physics Adherence, Control-Systems Probing & Counterfactual Evaluation: Most video tests grade how pretty and smooth a clip looks, not whether objects obey real physical rules. A model can earn a top pretty score while a rolling ball quietly shrinks or a hidden chair vanishes when the camera turns back. New world-model tests replace beauty grades with hands-on checks. They send the same steering command to every model, time how fast the scene reacts, check whether shapes keep their size, and test memory when you revisit a room. Highlight the Incentive or Proxy Gap (incentive_or_proxy_gap) and the exact disproof test before moving to the next slide. Provenance pin: 7e12f9cb3e2ff54c... (claims_allowed: false). -->

---

# Subtopic 2/3: Exact-Likelihood Normalizing Flows as Probabilistic World Models
**Maturity:** `emerging` | **Fundamental Limit:** `information` (Information Limit) | **Anchor:** `upenn-cis6280-world-models-concepts-research` | `claims_allowed: false`

- **Why It Is a Problem:** Why does being able to score how believable a predicted future is—not just draw one—matter for safe planning?
- **When This Answer Flips:** Exact scoring stops helping if the reversible layers are too rigid to represent sharp contact jumps. Or too slow to run inside a tight real-time control loop.
- **What Actually Changes:** Instead of approximating log-likelihood with variational bounds (VAEs) or giving up exact densities altogether (diffusion/GANs). Transformer normalizing-flow world models stack invertible autoregressive blocks with triangular Jacobians and inverse-dynamics geometry shaping. As a result, every continuous state maps reversibly to a simple base noise space with an exact probability density.
- **Why the Mechanism Works:** Exact invertibility lets the world model both sample sharp multimodal future branches and compute the exact likelihood of any candidate next state in one pass. Flagging out-of-distribution hallucinations and preserving distinct physical branches without mode averaging.
- **Fundamental Limit (`information` — Information Limit):** Planning under uncertainty requires knowing how much information supports a predicted branch versus whether a planner has wandered into an unsupported hallucination.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Recent autoregressive Transformer normalizing flows (TARFlow, STARFlow, STARFlow-V, STARFlow2) revive exact continuous log-likelihood modeling via triangular Jacobians and noise-augmented Tweedie denoising. At the same time, Normalizing Flow World Models (NFWM) show. That inverse-dynamics geometry shaping lifts Push-T success from 34% to 86% and enables exact 6-step collision readout (0.97 vs. 0.05–0.07) on multimodal branching tasks.
  - *Industrial Lab:* While most frontier labs default to latent diffusion or flow matching for video generation, specialized research groups are testing scalable Transformer flows. This happens because invertible mappings provide exact density evaluation, zero-cost out-of-distribution scoring, and exact multimodal branching likelihoods. Details: STARFlow FID 2.40, STARFlow-V VBench 78.67/79.70.
  - *Industry:* Production robotics and safety-critical planning teams need calibrated uncertainty—knowing when an imagined state is impossible or out-of-distribution. Yet normalizing flows still face adoption hurdles around invertible-block compute overhead and mature tooling compared to diffusion DiTs.
  - *Gap Diagnosis:* Diffusion and flow-matching world models generate crisp samples but cannot cheaply evaluate exact state likelihoods for uncertainty-aware planning. In contrast, Transformer normalizing flows restore exact likelihoods at competitive visual fidelity yet remain early in large-scale 3D and robotics deployment.
- **Disproof Test:** If an exact-likelihood normalizing-flow world model cannot beat a diffusion world model of equal parameter count at detecting out-of-distribution rollout failures or scoring multimodal branching outcomes. Then exact density tractability does not translate into a planning advantage.
- **SHA-256 Source Pin:** `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145` (`upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json`)

<!-- Speaker Notes: Direct system explanation for Exact-Likelihood Normalizing Flows as Probabilistic World Models: Most video models can draw a crisp next frame, but they cannot easily score how believable a given future state really is. That blind spot lets a planner chase fake dream states that look neat yet could never happen. A reversible flow model solves this by linking every scene and simple random noise through a clean two-way map. Because every step can run in reverse, the model can both draw distinct branch futures and compute an exact belief score to check whether a planned state stays real. Highlight the Information Limit (information) and the exact disproof test before moving to the next slide. Provenance pin: 717427433a29a52c... (claims_allowed: false). -->

---

# Subtopic 3/3: World Foundation Model Data Flywheels, Video Curation & Compute Walls
**Maturity:** `inflecting` | **Fundamental Limit:** `waiting_or_movement` (Waiting or Movement Limit) | **Anchor:** `frontier-signal-atlas` | `claims_allowed: false`

- **Why It Is a Problem:** Why are physical-AI teams shifting from building tiny custom simulators to adapting giant shared video world models?
- **When This Answer Flips:** A shared video base hits a ceiling when the task depends on exact touch forces. Rare machine quirks, or action logs that passive video clips never show.
- **What Actually Changes:** Instead of every robotics or driving team training a brittle visual simulator from scratch on tiny in-house logs. World Foundation Model platforms curate hundreds of millions of filtered video clips into a shared flow-based pretrained backbone (2B–14B). It also pair it with compressed Sim2Real transfer models (3.5x smaller) and RL post-training.
- **Why the Mechanism Works:** Centralizing video curation and broad physical pretraining amortizes the steep compute cost across downstream domains. At the same time, smaller specialized transfer models cut inference memory traffic and wall-clock latency during synthetic data generation and policy testing.
- **Fundamental Limit (`waiting_or_movement` — Waiting or Movement Limit):** Video world models face twin bottlenecks of data-curation cost and inference memory movement. Uncurated web video wastes training flops on cuts and camera shake, while oversized unpruned models stall real-time simulation loops.
- **Academia vs. Lab vs. Industry Gap:**
  - *Academia:* Scaling and systems analyses show that naive scraped web video lacks four ingredients required for physical world modeling. Action conditioning, counterfactual coverage, physically informative contact, and verified ground truth—while long-horizon spatiotemporal attention hits quadratic compute and KV-cache memory-movement walls.
  - *Industrial Lab:* NVIDIA's Cosmos platform exemplifies the industrial shift toward open-weight World Foundation Models (WFMs) built on massive video curation pipelines and Sim2Real/Real2Real translation. Details: Cosmos-Predict1 -> Cosmos-Predict2.5 2B/14B trained on 200M curated video clips with RL post-training and Cosmos-Reason1 grounding, plus Cosmos-Transfer2.5 at 3.5x smaller size.
  - *Industry:* Robotics and AV startups cannot afford to pretrain 14B-parameter video world models on 200M clips from scratch. As a result, the commercial stack is bifurcating into hyperscaler/chip-vendor open-weight WFMs plus domain-specific post-training and compressed transfer models that fit operational latency and GPU budgets.
  - *Gap Diagnosis:* Massive video curation and open-weight WFM platforms lower the barrier to photorealistic simulation. Yet raw video volume alone hits a hard ceiling without action-aligned telemetry, 3D geometry, and memory-bounded inference architectures.
- **Disproof Test:** If small domain-specific simulators trained solely on in-house robot or driving logs match the physical generalization. It also synthetic-data value of 200M-clip pretrained World Foundation Models at lower total compute cost. Then general WFM pretraining is not paying off.
- **SHA-256 Source Pin:** `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe` (`frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt`)

<!-- Speaker Notes: Direct system explanation for World Foundation Model Data Flywheels, Video Curation & Compute Walls: Training a strong video simulator from scratch takes huge compute cost and hundreds of millions of carefully filtered clips. Raw internet video is full of quick scene cuts and shaky zooms that teach bad physics, so a strict filter has to clean it first. Few robotics teams can pay that bill alone. Instead, labs release one shared base world model and smaller fast transfer tools so each team can adapt the base to its own robots while keeping live speed high. Highlight the Waiting or Movement Limit (waiting_or_movement) and the exact disproof test before moving to the next slide. Provenance pin: a4be98c9b07a80f0... (claims_allowed: false). -->

---

# What This Deck Does Not Show

- **Human Review Gate (`claims_allowed: false`):** All 3 subtopics in `world_model_evaluation_and_economics` stay in `draft_awaiting_meaning_review` status until a human finishes Meaning Review (`Accept / Revise / Reject`).
- **No Invented Benchmarks or Live Measurements:** Every line in this deck is rendered deterministically from `frontier-landscape.json` (`4ae0347063525d98037e067f...`).
- **No Universal Deployment Guarantee:** Every mechanism breaks outside its stated condition. Run each slide's disproof test on local data first.
- **Course Anchors for Primary Source Verification:**
  - `frontier-signal-atlas` -> `data/sources/world-models/worldmark-2604.21686.txt` (`7e12f9cb3e2ff54c...`)
  - `upenn-cis6280-world-models-concepts-research` -> `analysis/why-ladder/st-normalizing-flows-world-models.json` (`717427433a29a52c...`)
  - `frontier-signal-atlas` -> `data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt` (`a4be98c9b07a80f0...`)
- **Companion Whitepaper:** `docs/whitepapers/world_model_evaluation_and_economics.md`

<!-- Speaker Notes: Close the World-Model Evaluation, Physics Verification & Deployment Economics deck by stating its evidence boundaries clearly. None of these slides are human-approved production claims yet (claims_allowed: false). Point listeners to the listed course anchors and companion whitepaper for primary inspection. -->
