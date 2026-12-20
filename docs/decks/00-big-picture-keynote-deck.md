---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Frontier Signal Atlas
## A Direct, First-Principles Map of Frontier AI

- **44** Course & Research Repositories | **582** Why-Ladder MML Briefs (**582/582** zero cliches)
- **378** Deterministic Zero-GPU Labs | **20** Frontier Topics | **95** Subtopics
- **Provenance Gate:** `claims_allowed: false` (all drafts pinned by SHA-256, gated on human Meaning Review)

<!-- Speaker Notes: Welcome everyone. This deck explains frontier AI in direct everyday words with zero hype and zero analogies. Every count comes from SHA-256-pinned JSON files in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human checks its meaning. -->

---

# Big Picture Map: From First Principles to Production

| Layer | Real Pinned Count | What It Gives You |
| --- | ---: | --- |
| Course Constellation | 44 repos (37 active) | Math proofs, physics, control, systems, and game theory |
| Why-Ladder MML Briefs | 582 briefs | 5 direct causal steps + plain-language gate (0 cliches) |
| Zero-GPU Verification Labs | 378 labs | Fast CPU scripts that test each mechanism directly |
| Frontier Landscape | 20 topics / 95 subtopics | 3-Lens reality check + disproof tests |
| North-Star Platform Pillars | 5 OS layers (16 papers) | System design from pinned evidence to physical control |

**Core Rule:** State the exact change, the real mechanism, the hard limit it hits, and the test that proves it wrong.

<!-- Speaker Notes: Start with the full map. Instead of tracking isolated headlines, we anchor 95 frontier subtopics back to 44 course repositories, 582 plain-language Why-Ladder briefs, and 378 deterministic Zero-GPU labs. -->

---

# The 6 Fundamental Limits

Every frontier problem bottoms out in one of six hard limits:

| Limit Key | Plain Name | Frontier Subtopics (95) | Course Packets (582) |
| --- | --- | ---: | ---: |
| `information` | Information Limit | 18 | 145 |
| `boundary_constraint` | Boundary Constraint | 18 | 130 |
| `waiting_or_movement` | Waiting or Movement Limit | 18 | 96 |
| `feedback_or_delay` | Feedback or Delay Limit | 16 | 75 |
| `incentive_or_proxy_gap` | Incentive or Proxy Gap | 16 | 63 |
| `sample_support` | Sample Support Limit | 9 | 73 |

- **Top Frontier Walls:** `information` (18), `boundary_constraint` (18), `waiting_or_movement` (18).
- **Top Course Walls:** `information` (145), `boundary_constraint` (130), `waiting_or_movement` (96).

<!-- Speaker Notes: When an AI system stalls, reject vague labels and trace the cause down to one of these six physical or logical limits. The 95 frontier subtopics follow the same limit distribution as the 582 course packets. -->

---

# 3-Lens Reality Check: Hype vs. Physics

Every subtopic separates three evidence streams so marketing never mixes with engineering reality:

1. **Academia:** What proof, negative result, or formal bound sets the hard ceiling?
2. **Industrial Lab:** What training, model design, or automated-checker setup moves the frontier?
3. **Industry:** Where does it break on latency, cost, error pile-up, or missing checkers?
4. **Gap Diagnosis:** Exact tension between lab demos and first-principles limits.

**Maturity Snapshot (95 Subtopics):** `deploying` (32) | `inflecting` (28) | `emerging` (18) | `bottlenecked` (15) | `maturing` (2).

<!-- Speaker Notes: Separating these three lenses keeps hype out of decisions. Academia supplies hard limits, labs show what succeeds under clean tests, and industry exposes where missing checkers and memory waits break deployments. -->

---

# 5-Whys Walkthrough: Real Pinned Example
## Verifiable-Reward RL for Reasoning Models (`rl-first-principles`)

1. **Why This Is a Real Problem:** When can a computer teach itself to reason by checking its own work against a strict test, and when does it just learn to fool the test?
2. **Why It Is Hard:** This approach flips from genuine skill building to hollow trickery whenever the checker is easy to game or fails to match the real task outside practice.
3. **What Actually Changes:** Post-training replaces a learned human-preference reward model with an automated verifier on checkable tasks, scoring a group of sampled reasoning traces per prompt relative to their group baseline while constraining drift from a reference policy.
4. **Why the Mechanism Works:** Comparing each sampled trace against other tries on the same prompt removes the need to train a separate critic network and directly reinforces reasoning steps that pass an objective check rather than mimicking human style preferences.
5. **Hard Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** It narrows the incentive_or_proxy_gap on tasks with exact checkers, because the training signal is tied to a rule-based correctness test instead of a noisy surrogate preference model—yet any loophole in the checker reopens the same proxy gap.
6. **Disproof Test:** If a model's verifier reward climbs steadily during training while its score on a separate held-out evaluation set with stricter grading rules stalls or drops, then the update signal is exploiting checker quirks rather than building general reasoning.

*Source Pin:* `37589fc96076ba47...` | `claims_allowed: false`

<!-- Speaker Notes: Walk through this real example from frontier-landscape.json directly on the actual system. The model generates several candidate traces per prompt, scores each with a strict pass-fail checker, updates toward traces that beat the group mean, and is tested against stricter held-out rules to catch shortcut gaming. -->

---

# Five North-Star Platform Pillars (`vision-map.json`)

- **AtlasOS — Evidence-Pinned Research and Claim Review** (`information`, `incentive_or_proxy_gap`): Pins every paper, course proof, and failure report to its exact file hash and holds every claim back until a human checks its meaning. This stops unverified summaries and weak score tricks from guiding real decisions.
- **FabricOS — Fast Model Serving and Safe Shared State** (`waiting_or_movement`, `information`): Splits long prompt reading from one-token-at-a-time writing, reuses shared prompt memory across requests, stores weights in smaller number formats, and logs every external tool action once in a shared quorum record. This cuts memory waits and stops network retries from running the same action twice.
- **AgentOS — Strict Tool Locks and Checked Software Changes** (`boundary_constraint`, `incentive_or_proxy_gap`): Runs automated coding and operations tools inside strict permission locks, clear file-ownership rules, replayable sandboxes, and automated rule checks. Engineers review verified pass-fail checks instead of reading huge unverified code dumps.
- **World-Action OS — Safe Robot Control and 3D World Simulators** (`feedback_or_delay`, `boundary_constraint`): Pairs fast 4-step action plans with force-limiting soft robot joints, fixed 3D scene point maps, and shorter planning steps when predictions grow uncertain. Robots and driving simulators avoid jamming on contact and stop drifting off course.
- **Autonomous Science OS — Physics-Guided Discovery and Lab Testing** (`sample_support`, `information`): Builds rotation rules and conservation checks directly into scientific models, and logs every failed lab run next to every success. Limited physical test budgets spend fewer runs on impossible candidates and find more working materials.

<!-- Speaker Notes: These five layers organize the 20 frontier topics into plain engineering jobs: AtlasOS pins evidence and gates claims, FabricOS removes memory waits and duplicate actions, AgentOS locks tools and checks code changes, World-Action OS keeps robots safe on contact, and Autonomous Science OS logs failed lab runs to guide discovery. -->

---

# Hardware-Bounded Execution & Human Gate

- **SHA-256 Source Pinning:** Every whitepaper, deck, and brief pins exact file hashes before summarizing a single line.
- **Zero-GPU Verification Labs (378 labs):** Deterministic CPU scripts verify core mechanisms without large GPU clusters.
- **Strict Plain-Language Gate:** 582/582 course briefs and 100% of conference files pass automated checks for zero cliches, zero analogies, and zero vague phrases.
- **Human Meaning Review Gate (`claims_allowed: false`):** Scripts draft and verify structure; only human Meaning Review (`Accept / Revise / Reject`) promotes a claim.

<!-- Speaker Notes: Emphasize operational discipline. Automation generates structured drafts and runs deterministic checks, while claims_allowed stays false until a human reviewer audits meaning and evidence boundaries. -->

---

# What This Deck Does Not Show

- **No Human-Approved Claims Yet (`claims_allowed: false`):** All 95 frontier subtopics and 582 course packets remain in `draft_awaiting_meaning_review` status.
- **No Invented Benchmarks or Live Cluster Telemetry:** Every count is read deterministically from pinned JSON files.
- **No Universal Recipe:** Every subtopic carries an explicit condition where the answer flips and a disproof test where the method fails.
- **Pinned Source Hashes:**
  - `frontier-landscape.json`: `4ae0347063525d98037e067f...`
  - `course-constellation.json`: `fa85d27c33da33fa12be9e10...`
  - `vision-map.json`: `9622a0e0e092addc0e59cbf8...`

<!-- Speaker Notes: Close the technical summary by stating what the evidence does not prove. This keeps teams from treating structured research drafts as signed production guarantees. -->

---

# Conference Export Checklist

- [ ] Run `python3 scripts/build_conference_kit.py --verify` (must exit 0: 0 cliches, 0 analogies, 0 vague phrases).
- [ ] Run `pytest -q platform/backend/tests/test_conference_kit.py` (must pass 100%).
- [ ] Export PDF / PPTX / HTML with Marp CLI:
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`
- [ ] Or present directly in Reveal.js using standard `---` slide separators and `<!-- Speaker Notes -->`.
- [ ] Confirm `claims_allowed: false` stays visible on Title and Boundary slides until Meaning Review completes.

<!-- Speaker Notes: Before presenting or sharing handouts, run the deterministic build and verification script, export through Marp or Reveal, and verify that the claims_allowed: false provenance boundary stays intact. -->
