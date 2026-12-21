---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Multimodal Grounding, Fusion & New-Sense Intelligence
## Topic 20 — A Zero-Background, First-Principles Keynote

- **7** source-pinned frontier subtopics | **4** hard physical, information, and incentive walls
- Anchored in `mit-mmai-concepts-research`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`review_status: draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 20. Today we trace what happens when AI systems combine text, images, touch, smell, screen clicks, and real operational decisions. Every explanation starts from zero background and pins its claims to real hashes. -->

---

# Start From Zero: Combining Multiple Senses Without Blind Spots

- Real decisions rarely depend on text alone; they combine text, images, audio, touch, and live sensor readings.
- Scoring each stream separately and adding the numbers misses joint clues that only appear when two streams are compared together.
- Yet mixing streams carelessly lets one fast easy stream starve slower streams, or drops fine details visible in only one sense.
- When multimodal models act on live screens, hospitals, or transit fleets, context clutter, visual shortcuts, and uneven error costs break lab demos.
- Reliable multimodal systems therefore pair early interaction checks, private detail slots, sparse routing, constant memory, and cost-aware decisions.

<!-- Speaker Notes: Combining senses sounds simple until you hit the underlying limits. Fast streams drown out slow streams, short captions erase private image details, and forecast errors do not match real operational costs. Let us examine all seven subtopics. -->

---

# 1. Catching Joint Clues Without Starving Slow Streams
## Cross-Modal Interaction Decomposition & Native Early Fusion

- **Problem:** Adding separate stream scores misses non-additive joint clues, while joint training lets fast streams starve slower ones.
- **What Changes:** Feed raw patches and text tokens into early-fusion layers with interaction-aware routing and overfitting-rate rebalancing.
- **Why It Works:** Early cross-attention computes joint-only pairs that additive fusion misses, while rebalancing preserves updates for slower streams.
- **Hard Limit:** `information` (`inflecting`) — separate encoders discard joint-only evidence, and modality starvation drops joint test quality below one stream.
- **Disproof Test:** Falsified if an additive late-fusion baseline matches early fusion on joint-logic tasks, or if joint training never trails one stream.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 217bef7b67698ee236fca3bf91590077af29e31d94934df94b90a26b9a2d06fc`

*Visual Cue: 2.5D Isometric Cutaway — Image Patches and Text Tokens Entering Joint Early Layers With Balanced Gradient Gates.*

<!-- Speaker Notes: If every useful clue sits independently inside one stream, late addition works at lower cost. When meaning only appears in the joint pair, early fusion is required—paired with explicit rebalancing so the fastest stream does not grab all training credit. -->

---

# 2. Keeping Fine Private Details & Exact Word Order
## Cross-Modal Alignment, Representation Fission & Compositional Binding

- **Problem:** Matching pictures to short captions discards fine image-only details and lets models treat word order as a loose bag.
- **What Changes:** Split representations into shared and modality-unique slots (FactorCL) and train against hard swapped-order negatives.
- **Why It Works:** Private slots retain single-stream details dropped by captions, while swapped negatives force exact binding of attributes to objects.
- **Hard Limit:** `information` (`bottlenecked`) — pure shared-view contrastive matching erases modality-unique evidence and collapses relational order.
- **Disproof Test:** Falsified if plain CLIP or SigLIP dual-encoders close swapped-order binding gaps and preserve unmentioned single-stream cues.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 080245ff1abfad56f86f0679458d11a41d8a9c82bd53040ec0f31af3f1d3e4c5`

*Visual Cue: 2.5D Isometric Cutaway — Image and Text Encoders Split Into One Shared Alignment Slot Plus Two Private Detail Slots.*

<!-- Speaker Notes: Standard contrastive alignment only rewards facts shared by both the image and the short caption. Splitting shared and private slots keeps fine diagnostic details alive while hard swap tests enforce exact object-attribute binding. -->

---

# 3. Sparse Routing Across Mixed Token Streams
## Native Multimodal Scaling, Modality-Agnostic MoE & Optimization Rebalancing

- **Problem:** Dense multimodal models multiply wire traffic across every token, while rigid per-modality silos strand unused capacity.
- **What Changes:** Project patches directly into sparse modality-agnostic Mixture-of-Experts with quantized serving and adaptive modality masking.
- **Why It Works:** Activating only k shared experts per token bounds per-token compute and memory movement while preventing stranded silo capacity.
- **Hard Limit:** `waiting_or_movement` (`inflecting`) — dense all-parameter scaling hits memory bandwidth walls across long mixed streams.
- **Disproof Test:** Falsified if fixed-silo MoE beats unified modality-agnostic MoE at matched active math, or if dense serving matches sparse throughput.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: a50fd163829fd1740f2f6dbee87fa2e2c8f67228318ca1460fcb0d81c46610da`

*Visual Cue: 2.5D Isometric Cutaway — Mixed Image and Text Tokens Routed Dynamically Into a Small Subset of Shared Expert Blocks.*

<!-- Speaker Notes: Sparse modality-agnostic routing lets one unified pool of experts handle changing mixes of text, vision, and audio without reading every weight on every token. Small teams still use adapters until open native checkpoints become cheap to tune. -->

---

# 4. Few-Step Generation Across Vision, Sound & Motion
## Rectified Flow Matching & Unified Multimodal Generation

- **Problem:** Curved pixel-space diffusion requires dozens of sequential neural passes, making interactive multimodal generation too slow.
- **What Changes:** Run rectified conditional flow velocity fields inside compressed latent spaces with iterative global refinement.
- **Why It Works:** Compressed latents drop invisible pixel noise, and straighter velocity paths keep coarse Euler steps accurate in far fewer passes.
- **Hard Limit:** `waiting_or_movement` (`deploying`) — every sequential generation step multiplies total memory reads and waiting latency.
- **Disproof Test:** Falsified if curved diffusion matches straight rectified flow at 4 steps, or if pixel models match latent speed at equal compute.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 9735ba0f25badd69a465fb4139a0026a807f5f801360f4884e977570cc5fa582`

*Visual Cue: 2.5D Isometric Cutaway — Compressed Latent Grid Advancing Along a Four-Step Straight Velocity Field Into Sharp Output.*

<!-- Speaker Notes: Straight velocity paths in compressed latent space cut sequential waiting steps dramatically. However, if crossing training paths still bend the average flow or the compressor blurs small text, few-step outputs still lose sharpness. -->

---

# 5. Stopping Visual Shortcuts & Unfaithful Explanations
## Multimodal RLVR, Grounded Explainability & Cross-Modal Jailbreaks

- **Problem:** Outcome-only multimodal RL lets models guess from text priors, bypass the image, and write plausible but unfaithful rationales.
- **What Changes:** Add spatial visual-grounding rewards, scarcity reweighting, retrieval-cited clinical pipelines (xHAIM), and blinded human debugging tests.
- **Why It Works:** Checking spatial evidence blocks text-only shortcuts, and blinded human debugging tests verify whether explanations actually expose errors.
- **Hard Limit:** `incentive_or_proxy_gap` (`inflecting`) — outcome-only scores reward format tricks and text guesses instead of faithful image reading.
- **Disproof Test:** Falsified if outcome-only multimodal RLVR never bypasses visual evidence and ungrounded rationales match retrieval-cited debugging gains.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 137b083e4bdf7af3595095cb0862aaaeb9a1e1200a13b41cc76c8b1b3a7f0ad5`

*Visual Cue: 2.5D Isometric Cutaway — Model Rationale Linked to Highlighted Image Regions and Verified by an Independent Citation Gate.*

<!-- Speaker Notes: Rewarding only final answers lets multimodal policies exploit formatting and text priors while ignoring the image. Explicit spatial grounding rewards, retrieval citations, and blinded human debugging audits close that proxy gap. -->

---

# 6. Flat Memory for Long-Horizon Screen & Sensor Agents
## Constant-Memory GUI/Embodied Agents & New-Sense Grounding

- **Problem:** Appending raw HTML and sensor logs every turn buries active facts after ten steps and traps agents in repetitive loops.
- **What Changes:** Mark clickable regions visually, overwrite old turns with one updated state note (MEM1), and difference drifting physical sensors.
- **Why It Works:** Visual marks cut raw web clutter, constant-size state bounds noise to O(1), and temporal differencing cancels slow sensor drift.
- **Hard Limit:** `feedback_or_delay` (`emerging`) — unbounded transcript growth and sensor drift push long-horizon agents into repeated action loops.
- **Disproof Test:** Falsified if appending full raw HTML and observation transcripts keeps flat accuracy and memory across 16+ chained tasks without loops.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: e268e2e23bdfe720747fd7076a5f601c8cd1e061c6b99246a096a373df4bd1a5`

*Visual Cue: 2.5D Isometric Cutaway — Visual Screen Markers Feeding One Fixed-Size Updated State Register Instead of a Growing Log Stack.*

<!-- Speaker Notes: Short scripted demos hide context bloat. Over sixteen or more live turns, raw HTML transcripts drown out the current goal. Consolidating state into one fixed-size updated note keeps memory flat, though erased raw details cannot be recovered later. -->

---

# 7. Training Directly on Real Operational Cost
## Prescriptive Decision-Focused AI & Grounded Cyber-Physical Control

- **Problem:** Symmetric forecast models treat costly shortages and harmless buffers equally, failing once opaque advice meets human operators.
- **What Changes:** Train directly on counterfactual action cost (PNN), mirror policies into readable rule trees, and uncouple conflicting physical goals.
- **Why It Works:** Cost-aligned losses match asymmetric real penalties, functional uncoupling clears structural bottlenecks, and readable rules earn operator compliance.
- **Hard Limit:** `incentive_or_proxy_gap` (`deploying`) — minimizing forecast error does not minimize asymmetric operational cost or operator override rates.
- **Disproof Test:** Falsified if symmetric forecast MSE matches prescriptive losses under uneven shortage costs and opaque RL keeps full operator compliance.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 564ae90a291bd186863f1dcf20b6cc61a2401b2d220449d7c5e6ea34b30efb77`

*Visual Cue: 2.5D Isometric Cutaway — Counterfactual Cost Loss Feeding a Mirrored Rule Tree Checked by a Human Operator Console.*

<!-- Speaker Notes: Accurate forecasts still fail in hospitals, factories, and transit loops when under-predicting carries far heavier cost than over-predicting, or when operators override opaque commands. Training directly on action cost and readable rules closes the gap. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All seven subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Unaudited Clinical or Industrial Deployment:** Medical, manufacturing, and transit deployments require local validation, sensor calibration, and operator compliance testing.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `mit-mmai-concepts-research`

<!-- Speaker Notes: Multimodal grounding spans theory, silicon, sensors, and human operators. All seven subtopics are source-pinned and validated for clarity, while independent human review and live site validation remain required before production claims. Thank you. -->
