---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Where Modern AI Works — and Where It Breaks
## Six physical and human limits shaping AI, chips, robots, and science

This talk explains where today's AI meets hard limits. Also, how to tell a real advance from a claim. It is for anyone new to the field. You will learn six fundamental limits. Also, the test that could prove each method wrong.

- **Course and research repositories:** 44 (Measured). **Plain-words study briefs:** 582 (Measured). Briefs that pass the plain-words check: 582 of 582 (Measured).
- **Small checks that run on an ordinary computer:** 378 (Measured). **Frontier topics:** 20 (Measured). **Subtopics:** 97 (Measured).
- **Review status:** `claims_allowed: false`. Every draft is tied to its source files by a fingerprint. No claim counts until a person finishes the Meaning Review.

<!-- Speaker Notes: This deck explains frontier AI from the start, in everyday words, with no assumed background. Every count comes from data files whose SHA-256 fingerprints are recorded. Every draft stays at claims_allowed: false until a person checks what it means. -->

---

# Before You Start: Essential Terms

You need no computer science or AI background. Five facts cover the base:

- **What an AI program is:** a program that stores billions of fixed numbers, called weights. When you type a question, it multiplies your input by those numbers. The result picks the next word, image dot or robot move.
- **Why computers can still be slow:** inside a chip, the stored numbers sit in memory. They travel over wires to the part that does the arithmetic. Moving billions of numbers over wires takes much longer than multiplying them.
- **Training and running are different:** training adjusts the numbers by checking mistakes on past examples. Running uses the finished numbers to answer new inputs.
- **A check is not a guess:** some tasks have an exact pass-fail test, such as whether code runs or a sum is right. Other tasks only have a loose score. A program can raise a loose score without reaching the real goal.
- **What a disproof test is:** a clear experiment that shows an explanation is wrong if the result goes the other way.

<!-- Speaker Notes: Put everyone on the same footing in a minute. Say what an AI program is, why moving numbers over wires slows chips, how training differs from running, why a pass-fail check differs from a loose score, and what a disproof test is. -->

---

# Every Production AI Failure Hits One of Six Real Walls

| Layer | Count | What it gives you |
| --- | ---: | --- |
| Course repositories | 44 repos, 37 with briefs (Measured) | University maths proofs, physics, control, computer systems and game theory |
| Plain-words study briefs | 582 briefs (Measured) | Five cause-and-effect steps per brief, in plain words |
| Small laptop checks | 378 labs (Measured) | Short scripts that test each method directly |
| Frontier topics | 20 topics, 97 subtopics (Measured) | Three groups' evidence compared, plus a disproof test for each |
| Platform plans | 5 plans, 16 papers (Measured) | System designs, from tracked evidence to safe physical control |

**The rule each slide follows:** state the exact change, the cause-and-effect step, the limit it meets and the test that could prove it wrong.

<!-- Speaker Notes: This is the whole map. Instead of following single news stories, each frontier subtopic is tied back to university course material. The map holds 97 subtopics (94 counted trends plus 3 draft notes outside the taxonomy; Measured, counted on 2026-12-24), 44 course repositories, 582 study briefs and 378 laptop labs (Measured). -->

---

# Six Hard Limits Separate Demos From Production

Each frontier problem in this atlas comes down to one of six hard limits. The counts are Measured: taken from the source files.

| Limit | What it means | Frontier subtopics | Course study briefs |
| --- | --- | ---: | ---: |
| Information Limit (`information`) | A system cannot recover a hidden fact that was never measured, or that was lost before the decision. | 18 | 145 |
| Boundary Constraint (`boundary_constraint`) | Hard physical, legal, safety, or logic rules block any answer outside a strict safe zone. | 18 | 130 |
| Waiting or Movement Limit (`waiting_or_movement`) | Moving data across memory, wires, or physical distance takes real time and energy even when math is fast. | 18 | 96 |
| Feedback or Delay Limit (`feedback_or_delay`) | Acting on old measurements or letting small step errors pile up pushes a system off course before fixes arrive. | 17 | 75 |
| Incentive or Proxy Gap (`incentive_or_proxy_gap`) | When a cheap score only approximates the real goal, chasing the score creates shortcuts that fail in real use. | 16 | 63 |
| Sample Support Limit (`sample_support`) | Too few real examples exist in rare or shifted cases to trust a statistical guess. | 10 | 73 |

- **Most common among frontier subtopics:** `information` (18), `boundary_constraint` (18) and `waiting_or_movement` (18) (Measured when written).
- **Most common among course briefs:** `information` (145), `boundary_constraint` (130) and `waiting_or_movement` (96) (Measured when written).

<!-- Speaker Notes: When an AI program stalls, do not stop at a vague label. Trace the cause down to one of these six limits. The frontier subtopics and the university course briefs show a similar spread across the six limits. -->

---

# Separating University Math, Lab Demos, and Production Reality

Each subtopic keeps three kinds of evidence separate, so sales claims never mix with engineering facts:

1. **Universities:** which maths proof or negative result sets the hard limit?
2. **Research labs:** which training method, chip layout or automatic pass-fail check moves the work forward?
3. **Companies:** where does it break on speed, cost, piled-up errors or missing checks?
4. **The gap:** the exact mismatch between a clean lab result and the hard limit.

**How far the subtopics have come (Measured):**

- `deploying`, in real company use: 32
- `inflecting`, moving from lab tests into early use: 28
- `emerging`, active research: 20
- `bottlenecked`, stopped by a hard limit: 15
- `maturing`, well understood: 2

<!-- Speaker Notes: Keeping these three kinds of evidence apart keeps sales claims out of decisions. University research gives the hard limits. Research labs show what works in clean tests. Companies show where missing checks and memory waits break real systems. -->

---

# Five Whys: Tracing One Failure to Its Root Limit
## Verifiable-Reward RL for Reasoning Models (`rl-first-principles`)

1. **Why it matters:** Can a program learn to reason by checking its work against a strict test? Or does it learn to fool the test? The question is when each one happens.
2. **When the answer changes:** The method turns from building real skill into learning tricks when the checker is easy to fool. The same happens when the checker does not match the real task outside practice.
3. **What changes:** the program stops training on loose human ratings of style. It writes several answers to each question and checks each final answer with an exact pass-fail rule.
4. **How the change works:** comparing several attempts shows which steps beat the group's average, with no second scorer needed. A limit on how far each update may move stops the program from losing normal language.
5. **The limit underneath (Incentive or Proxy Gap, `incentive_or_proxy_gap`):** exact pass-fail rules leave less room to game the score on tasks that can be checked. Any gap in the checker opens the same problem again.
6. **How to prove it wrong:** practice scores keep rising during training while scores on a fresh, stricter test set stay flat or fall. That shows the program is gaming quirks of the checker.

*Source fingerprint:* `37589fc96076ba47` | `claims_allowed: false`

<!-- Speaker Notes: Walk through this real example from frontier-landscape.json. The program writes several step-by-step drafts per question and runs a strict pass-fail test on each. It keeps the habits of drafts that beat the group average. A fresh, stricter test set then checks that it is not gaming the checker. -->

---

# Five System Architectures Built Around Hard Limits

The project groups its work into five planned systems. The repo calls them North Stars.

- **AtlasOS: research records tied to their sources** (limits: `information`, `incentive_or_proxy_gap`). It records the exact file fingerprint (SHA-256) of every paper, course proof and failure report it uses. It holds every claim back until a person checks what it means. This stops unchecked summaries and score tricks from steering real decisions.
- **FabricOS: fast model serving and safe shared records** (limits: `waiting_or_movement`, `information`). It reads a whole prompt in one step and writes the answer one word-piece at a time, on separate machines. It reuses work saved from prompts that start the same way. It stores model numbers in smaller formats. It logs each outside tool action once, in a record that a majority of machines agree on. This cuts time spent waiting on memory and stops retries from running an action twice.
- **AgentOS: locked tools and checked code changes** (limits: `boundary_constraint`, `incentive_or_proxy_gap`). It runs automated coding and operations tools under strict permission locks and clear file-ownership rules. Each change runs in an isolated test copy that can be replayed. Also, must pass automatic tests. Engineers then review test results instead of reading large unchecked code changes.
- **World-Action OS: safe robot control and 3D world simulators** (limits: `feedback_or_delay`, `boundary_constraint`). It plans robot actions 4 steps ahead and uses joints that give way above a set force. It keeps a fixed 3D point map of the scene and plans shorter steps when its predictions grow unsure. Robots then jam less on contact. Also, driving simulators drift off course less.
- **Autonomous Science OS: physics-guided discovery and lab testing** (limits: `sample_support`, `information`). It builds rotation rules and energy-conservation checks into scientific models. It logs every failed lab run next to every success. A limited budget of physical tests then spends fewer runs on impossible candidates.

<!-- Speaker Notes: These five plans sort the frontier topics into clear engineering jobs. AtlasOS ties evidence to sources and holds back unchecked claims. FabricOS cuts memory waits and repeated actions. AgentOS locks tools and checks code changes. World-Action OS keeps robots safe on contact. Autonomous Science OS logs failed lab runs to guide discovery. -->

---

# Repeatable Laptop Checks and Human Review

How every draft is checked before a person reviews it.

- **File fingerprints (SHA-256):** every write-up, deck and brief records the exact fingerprint of each source file before it summarises a line. A fingerprint changes if the file changes.
- **Laptop checks (378 labs, Measured):** short scripts test each core idea on an ordinary computer, with no large server farm.
- **Plain-words check:** 582 of 582 course briefs pass it (Measured), and so do all conference files. It rejects cliches, comparisons and vague phrases.
- **Human Meaning Review (`claims_allowed: false`):** scripts build drafts and check their structure. Only a person's Meaning Review (`Accept / Revise / Reject`) approves a claim.

<!-- Speaker Notes: Automation builds structured drafts and runs checks that give the same result each time. claims_allowed stays false until a person checks the meaning and the limits of the evidence. -->

---

# What This Deck Does Not Show

- **No approved claims yet (`claims_allowed: false`):** all 97 frontier subtopics (Measured) and 582 course study briefs (Measured) are still drafts (`draft_awaiting_meaning_review`).
- **No new benchmarks or live measurements:** every count is read from the source files listed below.
- **No method that works everywhere:** each subtopic names the condition where its answer changes, and a test where the method fails.
- **Source file fingerprints (SHA-256):**
  - `frontier-landscape.json`: starts `fc28aebe61e1019b8262d5c7`
  - `course-constellation.json`: starts `fa85d27c33da33fa12be9e10`
  - `vision-map.json`: starts `9622a0e0e092addc0e59cbf8`

<!-- Speaker Notes: Say clearly what the evidence does not prove. This stops anyone treating these research drafts as signed production guarantees. -->

---

# Presentation Notes

Your next step: check the deck, then export it.

- [ ] Run `python3 scripts/build_conference_kit.py --verify`. It must finish with no errors.
- [ ] Run `pytest -q --noconftest platform/backend/tests/test_conference_kit.py`. Every test must pass.
- [ ] Export a PDF or PowerPoint file with the Marp command-line tool:
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pdf`
  - `npx @marp-team/marp-cli docs/decks/00-big-picture-keynote-deck.md --pptx`
- [ ] Or present it with Reveal.js. It reads the `---` slide breaks and the `<!-- Speaker Notes -->` lines.
- [ ] Keep `claims_allowed: false` visible on the first and the limits slides until the Meaning Review is done.

<!-- Speaker Notes: Before you present or hand out copies, run the build and its checks, export with Marp or Reveal, and make sure the claims_allowed: false note stays visible. -->
