---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Frontier Signal Atlas
## A Direct, First-Principles Map of Frontier AI

- **44** University Course & Research Repositories | **582** Plain-Language Study Briefs (**582/582** zero cliches)
- **378** Fast CPU Verification Labs | **20** Frontier Topics | **95** Subtopics
- **Provenance Gate:** `claims_allowed: false` (all drafts locked to digital file fingerprints, held back until human Meaning Review)

<!-- Speaker Notes: Welcome everyone. This deck explains frontier AI from scratch in direct everyday words with zero hype, zero metaphors, and zero assumed background. Every count comes from SHA-256-pinned data files in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human checks its meaning. -->

---

# Start Here: Zero-Background Primer

No computer science or AI background is needed. Five plain facts cover the whole foundation:

- **What an AI program is:** A program that stores billions of fixed numbers (weights). When you type a question, it multiplies your input with those numbers to pick the next word, image dot, or robot move.
- **Why computers can still be slow:** Inside a chip, stored numbers sit in memory and travel over wires to a fast calculator. Moving billions of numbers over wires takes much longer than multiplying them.
- **Training vs. running:** Training adjusts those billions of numbers by checking mistakes on past examples. Running uses the finished numbers to answer new inputs.
- **Checks vs. guesses:** Some tasks have an exact pass-fail test (such as whether code runs or math equals the right number). Other tasks only have a loose score, which the program can game without solving the real goal.
- **What a disproof test is:** A clear experiment that would show an explanation is wrong if it fails.

<!-- Speaker Notes: Start by putting everyone on the exact same footing in sixty seconds. Define what an AI program physically is, why moving stored numbers over wires slows chips down, how training differs from running, why exact pass-fail checks differ from loose scores, and what a disproof test means. -->

---

# Big Picture Map: From First Principles to Production

| Layer | Real Pinned Count | What It Gives You |
| --- | ---: | --- |
| Course Constellation | 44 repos (37 active) | University math proofs, physics, control, systems, and game theory |
| Plain-Language Study Briefs | 582 briefs | 5 direct cause-and-effect steps in plain words (0 cliches) |
| Fast CPU Verification Labs | 378 labs | Quick local scripts that test each mechanism directly |
| Frontier Landscape | 20 topics / 95 subtopics | 3-Lens reality check + clear disproof tests |
| North-Star Platform Pillars | 5 OS layers (16 papers) | System design from pinned evidence to safe physical control |

**Core Rule:** State the exact change, the real cause-and-effect step, the hard limit it hits, and the test that proves it wrong.

<!-- Speaker Notes: Here is the full map. Instead of chasing isolated news headlines, we tie 95 frontier subtopics directly back to 44 university course repositories, 582 plain-language study briefs, and 378 fast CPU verification labs. -->

---

# The 6 Fundamental Limits

Every frontier problem bottoms out in one of six hard limits:

| Limit Key | Plain Name | Frontier Subtopics (95) | Course Study Briefs (582) |
| --- | --- | ---: | ---: |
| `information` | Information Limit | 18 | 145 |
| `boundary_constraint` | Boundary Constraint | 18 | 130 |
| `waiting_or_movement` | Waiting or Movement Limit | 18 | 96 |
| `feedback_or_delay` | Feedback or Delay Limit | 16 | 75 |
| `incentive_or_proxy_gap` | Incentive or Proxy Gap | 16 | 63 |
| `sample_support` | Sample Support Limit | 9 | 73 |

- **Top Frontier Walls:** `information` (18), `boundary_constraint` (18), `waiting_or_movement` (18).
- **Top Course Walls:** `information` (145), `boundary_constraint` (130), `waiting_or_movement` (96).

<!-- Speaker Notes: When an AI program stalls, reject vague labels and trace the cause down to one of these six physical or logical limits. The 95 frontier subtopics follow the same limit pattern as the 582 university course study briefs. -->

---

# 3-Lens Reality Check: Hype vs. Physics

Every subtopic separates three evidence streams so marketing never mixes with engineering reality:

1. **Academia:** What math proof or negative result sets the hard ceiling?
2. **Industrial Lab:** What training recipe, chip layout, or automated pass-fail check moves the frontier?
3. **Industry:** Where does it break on speed, cost, error pile-up, or missing pass-fail checks?
4. **Gap Diagnosis:** Exact mismatch between clean lab demos and hard physical limits.

**Maturity Snapshot (95 Subtopics):** `deploying` (32) | `inflecting` (28) | `emerging` (18) | `bottlenecked` (15) | `maturing` (2).

<!-- Speaker Notes: Separating these three views keeps hype out of decisions. University research supplies hard limits, industrial labs show what works under clean tests, and real companies expose where missing checks and wire waits break live deployments. -->

---

# 5-Whys Walkthrough: Real Pinned Example
## Verifiable-Reward RL for Reasoning Models (`rl-first-principles`)

1. **Why This Is a Real Problem:** When can a computer teach itself to reason by checking its own work against a strict test, and when does it just learn to fool the test?
2. **Why It Is Hard:** This approach flips from genuine skill building to hollow trickery whenever the checker is easy to game or fails to match the real task outside practice.
3. **What Actually Changes:** Instead of training on loose human style ratings, the program writes several step-by-step answers per question and checks each final answer with an exact pass-fail rule.
4. **Why the Mechanism Works:** Comparing several attempts on the same question shows which steps beat the group average without needing a second scoring program, while a step-size limit stops the program from breaking normal language.
5. **Hard Limit (`incentive_or_proxy_gap` — Incentive or Proxy Gap):** Tying training updates to an exact pass-fail rule narrows the score-gaming gap on checkable tasks, yet any loophole in the checker reopens the same gap.
6. **Disproof Test:** If practice scores keep rising during training while scores on a fresh, stricter test set flatten or drop, the program is gaming checker quirks instead of learning real problem-solving.

*Source Pin:* `37589fc96076ba47...` | `claims_allowed: false`

<!-- Speaker Notes: Walk through this real pinned example from frontier-landscape.json in plain everyday words. The program writes several step-by-step drafts per question, runs a strict pass-fail test on each, keeps habits from the drafts that beat the group average, and is checked on a fresh stricter test set to catch shortcut gaming. -->

---

# Five North-Star Platform Pillars (`vision-map.json`)

- **AtlasOS — Evidence-Pinned Research and Claim Review** (`information`, `incentive_or_proxy_gap`): Locks every paper, course proof, and failure report to its exact digital file fingerprint (SHA-256 hash) and holds every claim back until a human checks its meaning. This stops unverified summaries and weak score tricks from guiding real decisions.
- **FabricOS — Fast Model Serving and Safe Shared State** (`waiting_or_movement`, `information`): Splits reading a whole prompt at once from writing one word-piece at a time, reuses saved calculations from shared prompt starts across requests, stores model numbers in smaller formats, and logs every external tool action once in a majority-vote record across machines. This cuts memory waits and stops network retries from running the same action twice.
- **AgentOS — Strict Tool Locks and Checked Software Changes** (`boundary_constraint`, `incentive_or_proxy_gap`): Runs automated coding and operations tools inside strict permission locks, clear file-ownership rules, replayable isolated test workspaces, and automated pass-fail checks. Engineers review verified test results instead of reading huge unverified code dumps.
- **World-Action OS — Safe Robot Control and 3D World Simulators** (`feedback_or_delay`, `boundary_constraint`): Pairs fast 4-step action plans with force-limiting soft robot joints, fixed 3D scene point maps, and shorter planning steps when predictions grow uncertain. Robots and driving simulators avoid jamming on contact and stop drifting off course.
- **Autonomous Science OS — Physics-Guided Discovery and Lab Testing** (`sample_support`, `information`): Builds rotation rules and energy-conservation checks directly into scientific models, and logs every failed lab run next to every success. Limited physical test budgets spend fewer runs on impossible candidates and find more working materials.

<!-- Speaker Notes: These five layers organize the 20 frontier topics into clear engineering jobs: AtlasOS locks evidence and holds back unreviewed claims, FabricOS removes memory waits and duplicate actions, AgentOS locks tools and checks code changes, World-Action OS keeps robots safe on contact, and Autonomous Science OS logs failed lab runs to guide discovery. -->

---

# Hardware-Bounded Execution & Human Gate

- **Digital File Fingerprints (SHA-256):** Every whitepaper, deck, and brief records exact file fingerprints before summarizing a single line.
- **Fast CPU Verification Labs (378 labs):** Repeatable local scripts test each core idea on a regular computer without huge server farms.
- **Strict Plain-Language Gate:** 582/582 course briefs and 100% of conference files pass automated checks for zero cliches, zero analogies, and zero vague phrases.
- **Human Meaning Review Gate (`claims_allowed: false`):** Scripts build drafts and verify structure; only human Meaning Review (`Accept / Revise / Reject`) approves a claim.

<!-- Speaker Notes: Emphasize operational discipline. Automation builds structured drafts and runs repeatable checks, while claims_allowed stays false until a human reviewer verifies the meaning and evidence limits. -->

---

# What This Deck Does Not Show

- **No Human-Approved Claims Yet (`claims_allowed: false`):** All 95 frontier subtopics and 582 course study briefs remain in `draft_awaiting_meaning_review` status.
- **No Invented Benchmarks or Live Measurements:** Every count is read directly from the pinned JSON files listed below.
- **No Universal Recipe:** Every subtopic names an exact condition where the answer flips and a disproof test where the method fails.
- **Pinned Source Fingerprints (SHA-256):**
  - `frontier-landscape.json`: `4ae0347063525d98037e067f...`
  - `course-constellation.json`: `fa85d27c33da33fa12be9e10...`
  - `vision-map.json`: `9622a0e0e092addc0e59cbf8...`

<!-- Speaker Notes: Close the technical summary by stating clearly what the evidence does not prove. This stops teams from treating structured research drafts as signed production guarantees. -->

---

# Conference Export Checklist

- [ ] Run `python3 scripts/build_conference_kit.py --verify` (must exit 0: 0 cliches, 0 analogies, 0 vague phrases).
- [ ] Run `pytest -q --noconftest platform/backend/tests/test_conference_kit.py` (must pass 100%).
- [ ] Export PDF / PPTX / HTML with Marp CLI:
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`
- [ ] Or present directly in Reveal.js using standard `---` slide breaks and `<!-- Speaker Notes -->`.
- [ ] Confirm `claims_allowed: false` stays visible on Title and Boundary slides until Meaning Review finishes.

<!-- Speaker Notes: Before presenting or sharing handouts, run the build and verification script, export through Marp or Reveal, and confirm that the claims_allowed: false boundary stays visible. -->
