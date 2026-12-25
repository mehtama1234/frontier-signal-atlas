---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Combining Vision, Sound, Text, and Sensors Without Blind Spots or Shortcuts
## Seven Concrete Fixes Stop Fast Streams, Lost Details, and Cost Mismatches

- Why fast text or image streams crowd out slower sensors during joint training.
- How private storage slots preserve fine visual details and exact word order.
- How sparse routing and flat memory keep long-horizon sensor agents affordable.
- Why training on real operational cost catches visual shortcuts early.

<!-- Speaker Notes: Welcome to Topic 20. Today we trace what happens when AI programs combine text, images, touch, smell, screen clicks, and real operational decisions. Every explanation starts from zero background and pins its claims to real hashes. -->

---

# Why Combining Multiple Senses Fails Under Fast Streams and Uneven Costs

- Real decisions rarely depend on text alone; they combine text, photos, audio, touch, and live sensor readings.
- Scoring each stream separately and adding the numbers misses joint clues that only exist when both streams meet.
- Mixing streams carelessly lets a 5x faster stream crowd out slower streams, or drops 98 of 100 fine photo details.
- On live screens and in hospitals, growing logs, text-guessing shortcuts, and 100-to-1 error costs break lab demos.
- Reliable systems pair early comparison, private detail slots, sparse specialist routing, flat memory, and cost-aligned training.

<!-- Speaker Notes: Combining senses sounds simple until you hit concrete limits. Fast streams crowd out slow streams, short captions erase private photo details, and equal-weight forecast errors fail under uneven real costs. Let us examine all seven subtopics. -->

---

# 1. Early Stream Comparison Catches Joint Clues While Throttling Saves Slow Streams
## Comparing Image Patches and Words Early Recovers Meaning Flips Without Crowding Updates

- **Problem:** Adding separate stream scores misses joint-only clues, while naive joint training lets fast streams crowd out slower ones.
- **What Changes:** Feed image patches and word pieces into shared early layers with interaction checks and stream-speed rebalancing.
- **Concrete Math:** A frown (-1) plus "great job" (+1) flips to sarcasm, yet separate score addition gives -1 + 1 = 0; throttling a 5x faster stream preserves slow updates.
- **Why It Works:** Early pairwise checks catch meaning flips that addition misses, while speed throttling keeps slower streams learning.
- **Hard Limit:** `information` (`inflecting`) — separate encoders discard joint-only evidence, and stream crowding drops combined quality below one stream.
- **Disproof Test:** Falsified if separate score addition matches early comparison on joint-logic tasks, or if joint training never trails one stream.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 217bef7b67698ee236fca3bf91590077af29e31d94934df94b90a26b9a2d06fc`

*Visual Cue: 2.5D Isometric Cutaway — Image Patches and Word Pieces Entering Shared Early Layers With Balanced Stream-Speed Gates.*

<!-- Speaker Notes: When every clue sits independently inside one stream, late score addition works at lower cost. When meaning flips only in the pair, early comparison is required alongside speed rebalancing so the fastest stream does not grab all updates. -->

---

# 2. Private Storage Slots Keep Fine Photo Details and Exact Word Order
## Splitting Shared and Private Memory Stops Short Captions From Erasing Visual Evidence

- **Problem:** Matching photos to short captions discards fine photo-only details and lets programs treat word order as an unordered list.
- **What Changes:** Split internal storage into shared and stream-private slots, and train against swapped-order test pairs.
- **Concrete Math:** A short caption shares 2 facts with a 100-detail photo, dropping 98 cues; splitting 50% shared and 50% private slots keeps single-stream cues alive.
- **Why It Works:** Private slots hold uncaptioned visual textures, while swapped pairs ("red cube on blue ball" vs. "blue cube on red ball") enforce exact binding.
- **Hard Limit:** `information` (`bottlenecked`) — shared-only matching erases single-stream evidence and collapses relational word order.
- **Disproof Test:** Falsified if plain shared-view photo-text matchers close swapped-order gaps and keep unmentioned visual cues.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 080245ff1abfad56f86f0679458d11a41d8a9c82bd53040ec0f31af3f1d3e4c5`

*Visual Cue: 2.5D Isometric Cutaway — Image and Text Encoders Split Into One Shared Matching Slot Plus Two Private Detail Slots.*

<!-- Speaker Notes: Shared matching only rewards facts written in both the photo and the short caption. Splitting shared and private slots keeps fine diagnostic details alive while hard swap tests enforce exact object-to-attribute binding. -->

---

# 3. Routing Each Input Piece to Two Shared Specialists Cuts Wire Traffic
## Shared Sparse Specialist Pools Scale Across Mixed Streams Without Stranding Unused Capacity

- **Problem:** Dense multi-sense layers move every stored weight for every input piece, while rigid per-sense silos leave unused capacity stranded.
- **What Changes:** Route image patches and word pieces into a shared pool of sparse specialist sub-networks with compact weights and adaptive masking.
- **Concrete Math:** Routing each input piece to 2 of 8 specialists (10 billion weights each) reads 20 billion weights instead of all 80 billion, cutting wire traffic 4x.
- **Why It Works:** Activating only 2 shared specialists per piece bounds wire traffic while letting any input mix share the same pool.
- **Hard Limit:** `waiting_or_movement` (`inflecting`) — dense all-weight scaling hits chip memory wire limits across long mixed streams.
- **Disproof Test:** Falsified if rigid single-sense silos beat unified shared specialists at equal active math, or if dense serving matches sparse speed.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: a50fd163829fd1740f2f6dbee87fa2e2c8f67228318ca1460fcb0d81c46610da`

*Visual Cue: 2.5D Isometric Cutaway — Mixed Image Patches and Word Pieces Routed Dynamically Into 2 of 8 Shared Specialist Blocks.*

<!-- Speaker Notes: Sparse shared routing lets one unified specialist pool handle shifting mixes of text, vision, and audio without reading all 80 billion weights per step. Small teams still use adapters until open native checkpoints become cheap to tune. -->

---

# 4. Straight Velocity Paths in Compact Grids Cut Generation to Four Steps
## Compressing Raw Pixels and Removing Curve Bends Makes Interactive Media Generation Fast

- **Problem:** Curved raw-pixel generators require dozens of sequential passes, making interactive audio, video, and image generation too slow.
- **What Changes:** Run straight velocity paths inside a compact perceptual grid with global iterative refinement instead of raw pixel curves.
- **Concrete Math:** A 1,024 × 1,024 photo holds over 1,000,000 pixels, while a 16x compressed grid holds 4,096 cells (256x smaller). Four straight +25% steps replace 50 curved +2% steps.
- **Why It Works:** Compact grids drop invisible pixel noise, and straight velocity lines keep big steps accurate in far fewer passes.
- **Hard Limit:** `waiting_or_movement` (`deploying`) — every sequential generation step multiplies total memory reads and waiting time.
- **Disproof Test:** Falsified if curved random-walk paths match straight paths at 4 steps, or if raw pixel models match compact grid speed at equal chip work.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 9735ba0f25badd69a465fb4139a0026a807f5f801360f4884e977570cc5fa582`

*Visual Cue: 2.5D Isometric Cutaway — Compact 4,096-Cell Grid Advancing Along a Four-Step Straight Velocity Field Into Sharp Output.*

<!-- Speaker Notes: Straight velocity paths in compact grids cut sequential waiting steps sharply. If crossing training paths still bend the average velocity or the compressor blurs small text, few-step outputs still lose sharpness. -->

---

# 5. Image Region Overlap Checks Stop Programs From Guessing Answers From Text
## Requiring Highlighted Picture Evidence and Blinded Audits Exposes Unfaithful Written Explanations

- **Problem:** Rewarding only final answers lets multi-sense programs guess from text habits, skip the photo, and write unfaithful explanations.
- **What Changes:** Add image-region overlap rewards, rare-domain reweighting, source-cited clinical pipelines, and blinded human debugging tests.
- **Concrete Math:** If 80% of questions answer "yes", guessing "yes" without viewing the photo scores 80%; requiring 70% box overlap on the true region blocks that shortcut.
- **Why It Works:** Spatial overlap checks block text-only guessing, and blinded human debugging tests verify whether explanations actually expose errors.
- **Hard Limit:** `incentive_or_proxy_gap` (`inflecting`) — final-answer scores reward format tricks and text guesses instead of faithful photo reading.
- **Disproof Test:** Falsified if answer-only training never bypasses visual evidence and uncited explanations match source-cited debugging gains.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 137b083e4bdf7af3595095cb0862aaaeb9a1e1200a13b41cc76c8b1b3a7f0ad5`

*Visual Cue: 2.5D Isometric Cutaway — Written Explanation Linked to Highlighted Image Box and Checked by an Independent Source Citation Gate.*

<!-- Speaker Notes: Rewarding only final answers lets policies exploit text habits while ignoring the picture. Explicit region overlap rewards, source citations, and blinded human debugging audits close that proxy gap. -->

---

# 6. Rewriting One Fixed Status Note Keeps Long-Horizon Screen Agents From Looping
## Numbered Click Markers and Step Differencing Keep Memory Flat Across Fifty Turns

- **Problem:** Appending raw page code and sensor logs on every turn buries active facts after 10 steps and traps agents in loops.
- **What Changes:** Place numbered visual boxes on clickable buttons, rewrite one fixed-size status note each step, and subtract prior sensor readings.
- **Concrete Math:** Appending 8,000 words per page piles up 120,000 words in 15 clicks. One 300-word rewritten note stays flat, and 104.2 - 104.0 = +0.2 cancels +4.0 drift.
- **Why It Works:** Visual numbers cut raw page clutter, overwriting old turns keeps memory constant, and step differencing removes slow drift.
- **Hard Limit:** `feedback_or_delay` (`emerging`) — unbounded log growth and sensor drift push multi-step agents into repeated action loops.
- **Disproof Test:** Falsified if appending full raw page code and logs keeps flat scores and memory across 16+ chained tasks without loops.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: e268e2e23bdfe720747fd7076a5f601c8cd1e061c6b99246a096a373df4bd1a5`

*Visual Cue: 2.5D Isometric Cutaway — Numbered Screen Markers Feeding One Fixed 300-Word Status Note Instead of a Growing 120,000-Word Stack.*

<!-- Speaker Notes: Short scripted demos hide log bloat. Over 16 or more live turns, raw page logs crowd out the current goal. Overwriting one fixed-size note keeps memory flat, though erased raw details cannot be recovered later. -->

---

# 7. Training Directly on Real Dollar Stakes Prevents Costly Operational Shortages
## Asymmetric Action Costs and Three-Step Readable Rules Earn Trust From Live Operators

- **Problem:** Equal-weight forecast models treat costly shortages and cheap buffers identically, failing once opaque commands meet human operators.
- **What Changes:** Train directly on real action costs, mirror policies into short readable rule trees, and uncouple conflicting hardware goals.
- **Concrete Math:** Missing a hospital bed costs $10,000 while keeping one spare bed costs $100 (100-to-1); squared error scores -1 and +1 identically (1² = 1).
- **Why It Works:** Cost-aligned scoring matches uneven real penalties, uncoupling clears hardware bottlenecks, and 3-step readable rules earn operator trust.
- **Hard Limit:** `incentive_or_proxy_gap` (`deploying`) — minimizing symmetric forecast error does not minimize uneven operational cost or operator overrides.
- **Disproof Test:** Falsified if symmetric squared-error forecasts match cost-trained policies under 100-to-1 shortage penalties and opaque commands keep full operator compliance.
- **Evidence Pin:** `mit-mmai-concepts-research` · `sha256: 564ae90a291bd186863f1dcf20b6cc61a2401b2d220449d7c5e6ea34b30efb77`

*Visual Cue: 2.5D Isometric Cutaway — Asymmetric $10,000 vs. $100 Cost Loss Feeding a 3-Step Readable Rule Tree Checked by a Human Operator.*

<!-- Speaker Notes: Accurate forecasts still fail in hospitals, factories, and transit loops when shortages cost 100 times more than buffers, or when operators override opaque commands. Training directly on real action cost and readable rules closes the gap. -->

---

# Next 3 to 5 Years: Unified Early Fusion and Flat Memory Win

- **Milestones:** Native early-comparison models with shared and private detail slots replace separate add-on adapters, while constant-size memory rewriting becomes default in screen and sensor agents.
- **Walls That Move Next:** Sparse specialist routing and 4-step compact-grid generation ease wire waits (`waiting_or_movement`), while uneven operational stakes (`incentive_or_proxy_gap`) and sensor drift (`feedback_or_delay`) stay binding.
- **Concrete Math:** Suppose flat 300-word note rewriting cuts 15-turn screen-agent reads from 120,000 words to 4,500 words, shrinking per-task compute cost by 26x.
- **What Settles the Debate:** Measure swapped-order binding accuracy, 20-step screen-agent completion without loops, and live dollar cost under 100-to-1 shortage penalties.
- **What Stalls:** Text-only shortcuts trained on answer-only scores, raw screen-log appending past 10 turns, and opaque equal-weight forecasts overridden by live operators.

*Visual Cue: 2.5D Isometric Cutaway — Constant 300-Word Screen Agent Running 20 Loop-Free Steps With Cost-Aligned 3-Step Operator Rules.*

<!-- Speaker Notes: Over the next three to five years, multi-sense systems move past separate add-on adapters and short scripted demos. The real winners keep memory flat across twenty live steps, prove visual grounding through region overlap checks, and optimize real dollar costs that operators trust. -->

---

# Commercial Value Sits in Cost-Aligned Dispatchers, Cited Diagnostics, and Screen Agents

- **Who Pays:** Hospitals, factory operators, transit agencies, enterprise IT automation buyers, and retail or industrial inspection teams combining text, vision, and live sensors.
- **Plain Unit Economics:** Suppose 1 missed hospital bed or factory outage costs $10,000 while 1 spare buffer costs $100. Cutting 50 monthly misses saves $500,000 for $5,000 in buffers.
- **Where Durable Value Sits:** Open multi-sense models make basic image-and-text chat cheap. Durable value sits in cost-aligned prescriptive control, calibrated new-sense hardware datasets, and flat-memory screen automation.
- **Build vs. Buy:** Most teams should buy base multi-sense and sparse-routed models, while building private operational cost functions, sensor calibration logs, and readable operator rules.
- **Concrete Product Wedges:** Flat-memory enterprise screen agents, source-cited clinical imaging reviewers, and cost-aligned hospital and factory dispatch tools with 3-step readable rules.

*Visual Cue: 2.5D Isometric Cutaway — Hospital and Factory Dispatch Console Saving $500,000 Monthly via Cost-Aligned 3-Step Readable Rules.*

<!-- Speaker Notes: General multi-sense chat is rapidly becoming an open commodity. Durable commercial value sits where uneven real-world costs live: source-cited clinical tools, calibrated sensor pipelines, flat-memory workflow agents, and readable prescriptive dispatch rules. -->

---

# Evidence Boundary: Draft Claims Require Human Review and Live Site Validation

- **No Human-Approved Production Claims (`claims_allowed: false`):** All seven subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Unaudited Clinical or Industrial Deployment:** Medical, manufacturing, and transit deployments require local validation, sensor calibration, and operator compliance testing.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `mit-mmai-concepts-research`

<!-- Speaker Notes: Multi-sense grounding spans theory, silicon, sensors, and human operators. All seven subtopics are source-pinned and validated for clarity, while independent human review and live site validation remain required before production claims. Thank you. -->
