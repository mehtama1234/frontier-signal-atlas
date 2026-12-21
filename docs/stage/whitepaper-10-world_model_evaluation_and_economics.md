# World-Model Evaluation, Physics Verification & Deployment Economics
## A Zero-Background, First-Principles Executive Whitepaper (Stage Edition)

> **Review Gate:** `claims_allowed: false` | `review_status: draft_awaiting_meaning_review`
> **Audience:** Executive buyers, robotics engineers, and researchers with zero prior background in world-model evaluation.
> **Writing Standard:** Direct everyday words, short sentences, zero analogies, zero buzzwords, zero unverified claims.
> **Pinned Sources:** `frontier-landscape.json` (Topic 10, 3 subtopics), `frontier-signal-atlas`, `upenn-cis6280-world-models-concepts-research`.

---

## 1. Start From Zero

A video world model can generate razor-sharp scenes that fool human eyes while breaking basic physics. Objects can shrink mid-motion, rooms can disappear when a camera turns away, and steering commands can lag or drift. Judging simulators by visual polish alone leads teams to deploy broken planners.

Turning world models into reliable engineering tools requires solving three linked problems. First, teams must measure physical conservation, command responsiveness, and object persistence directly instead of using aesthetic video scores. Second, safe planners need to score how believable a predicted future is rather than merely drawing one sample. Third, teams must balance the massive compute cost of curating video datasets against the memory cost of running giant models in real time.

Each challenge bottoms out in a hard limit: misleading score proxies, missing uncertainty information, and heavy data-movement walls.

---

## 2. Deep First-Principles Analysis

### 2.1 Physics Adherence, Control-Systems Probing & Counterfactual Evaluation

**Why It Is a Problem:** Ranking world models by visual sharpness or single collapsed trajectory errors hides critical physical failures. A generator can top photorealism charts while shrinking solid objects, responding sluggishly to commands, or forgetting obstacles behind the camera.

**What Physically Changes & Why It Works:** Modern evaluation suites map heterogeneous models into a shared action vocabulary (WorldMark). They test physical conservation, per-axis command latency, direction purity, and world memory against real recordings (Physics-IQ Verified, WorldModelBench, WorldScore). Separating physics adherence from visual polish isolates exact control failures.

**Hard Limit (`incentive_or_proxy_gap`):** Optimizing models against visual-realism proxies rewards eye-pleasing pixels that violate physical laws needed for control. Even strict physics suites lose value if models overfit fixed public test clips instead of facing fresh unseen setups.

**What Proves It Wrong:** Compare top-ranked models on visual-realism leaderboards against controlled real-world physics tests, per-axis command purity, and closed-loop robot success. If visual winners consistently win physics and robot tests too, the visual-proxy gap is overstated.

- **Anchor Repo:** `frontier-signal-atlas` (`data/sources/world-models/worldmark-2604.21686.txt`)
- **Pinned SHA-256:** `7e12f9cb3e2ff54c89c610a42d4875c00246b7727d904579c9baac324bca8803`

### 2.2 Exact-Likelihood Normalizing Flows as Probabilistic World Models

**Why It Is a Problem:** Diffusion and adversarial world models draw realistic future frames, yet they cannot compute the exact probability density of a candidate next state. Without an exact believability score, a planner cannot easily tell supported physical branches apart from unsupported hallucinations.

**What Physically Changes & Why It Works:** Transformer normalizing-flow world models stack invertible autoregressive blocks with triangular Jacobians and inverse-dynamics geometry shaping. Every continuous state maps reversibly to a simple base noise distribution. In one forward pass, the model both samples distinct future branches and computes exact state likelihoods without averaging modes together.

**Hard Limit (`information`):** Safe planning under uncertainty requires knowing how much data information supports a predicted branch. Exact scoring stops helping if invertible layers are too rigid to represent sharp physical contact jumps or too slow for real-time control loops.

**What Proves It Wrong:** Test an exact-likelihood normalizing-flow world model against an equal-size diffusion world model on out-of-distribution rollout failure detection and multimodal branch scoring. If exact densities do not improve detection or scoring, likelihood tractability adds no planning advantage.

- **Anchor Repo:** `upenn-cis6280-world-models-concepts-research` (`analysis/why-ladder/st-normalizing-flows-world-models.json`)
- **Pinned SHA-256:** `717427433a29a52c9f9d3fee139045672a1dcf1dc00bbe980cf4ffd3d196f145`

### 2.3 World Foundation Model Data Flywheels, Video Curation & Compute Walls

**Why It Is a Problem:** Training a visual simulator from scratch on tiny in-house robot or driving logs produces brittle models that fail on new scenes. Conversely, feeding raw uncurated web video wastes massive compute on scene cuts and camera shake, while giant unpruned models stall live simulation loops.

**What Physically Changes & Why It Works:** World Foundation Model platforms curate hundreds of millions of filtered video clips into a shared 2B–14B flow-based backbone. They pair that backbone with 3.5x smaller Sim2Real transfer models and reinforcement learning post-training. Shared pretraining amortizes curation compute, while compressed transfer models cut inference memory traffic during policy testing.

**Hard Limit (`waiting_or_movement`):** Video world models face twin bottlenecks of dataset curation compute and inference memory movement. A shared video base hits a ceiling when tasks depend on exact touch forces, machine quirks, or action logs absent from passive video.

**What Proves It Wrong:** Train small domain-specific simulators solely on in-house robot or driving logs. If they match the physical generalization and synthetic-data value of 200M-clip pretrained World Foundation Models at lower total compute cost, general pretraining is not paying off.

- **Anchor Repo:** `frontier-signal-atlas` (`data/sources/world-models/nvidia-cosmos-predict25-2511.00062.txt`)
- **Pinned SHA-256:** `a4be98c9b07a80f09ae2ff11d9677755d6321a4613292b9b798ab96609eeabfe`

---

## 3. What This Whitepaper Does Not Show

1. **No Human-Approved Claims Yet (`claims_allowed: false`):** All 3 subtopics remain in `draft_awaiting_meaning_review` status until an independent human reviewer completes review.
2. **No Universal Deployment Cost Curve:** Total compute savings depend on whether passive video pretraining transfers to contact-rich tasks without heavy real-world fine-tuning.
3. **Pinned Course Anchors:** All 3 subtopics above are anchored to `frontier-signal-atlas` and `upenn-cis6280-world-models-concepts-research`.
