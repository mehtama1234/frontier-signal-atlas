---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Why Modern AI Hits Six Hard Walls
## A Zero-Background, First-Principles Keynote

- **44** course repositories | **582** verified plain-language briefs | **378** CPU labs
- **20** frontier topics | **95** source-pinned subtopics
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (human review required before final approval)

<!-- Speaker Notes: Welcome everyone. Today we are going to explain what is actually happening in modern AI without hype, without jargon, and without cutesy analogies. Every number on these slides comes from pinned files in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human reviewer verifies it. -->

---

# Start From Zero: What an AI Program Actually Does

- An AI program stores billions of fixed numbers.
- When you type text or show an image, the program multiplies your input with those numbers.
- That math picks the next word, the next image dot, or the next robot move.
- **Training** adjusts those billions of numbers using past mistakes.
- **Running** uses the finished numbers to answer new inputs.

<!-- Speaker Notes: Let us start from zero background. Strip away the marketing words and an AI program is very simple at its core: billions of stored numbers, multiplied with your input, to pick the next output. Training changes those numbers. Running holds them still and uses them. -->

---

# Why AI Still Fails: Six Hard Walls

Every problem across **582** course briefs and **95** frontier subtopics hits one of six limits:

| Hard Limit | What Actually Stops the System | Frontier (95) | Courses (582) |
| --- | --- | ---: | ---: |
| **1. Information** | A needed fact was never measured or was lost early. | 18 | 145 |
| **2. Boundary** | A hard physical, safety, or memory rule blocks the move. | 18 | 130 |
| **3. Waiting / Movement** | Moving numbers across wires takes longer than doing math. | 18 | 96 |
| **4. Feedback / Delay** | Small step errors pile up before a correction arrives. | 16 | 75 |
| **5. Score Gap** | The program games a loose score instead of solving the task. | 16 | 63 |
| **6. Sample Support** | Too few real examples exist in rare cases to trust a guess. | 9 | 73 |

<!-- Speaker Notes: Whenever someone tells you an AI system needs more scale, ask which of these six walls it actually hit. Notice how closely the 95 frontier research topics match the 582 university course concepts. The same six limits govern both. -->

---

# Wall 1: Waiting and Movement (18 Frontier | 96 Course)

- Inside a chip, stored numbers sit in one memory area.
- The fast calculator sits in a separate area connected by wires.
- To write **one** word, the chip must carry billions of numbers across those wires.
- On an NVIDIA H100 (`h100_sxm_80gb`), the calculator sits empty **99.66%** of the time when writing one word at a time.
- **Disproof Test:** If making the calculator twice as fast doubles single-user word speed, wires were not the wall.

*Visual Cue: 2.5D Isometric Cutaway — Storage Bank ↔ Narrow Wire Bus ↔ Idle Calculator.*

<!-- Speaker Notes: Here is the biggest surprise for most people. Modern AI chips do not stall because math is slow. They stall because carrying billions of numbers across wires for every single word takes hundreds of times longer than multiplying them. -->

---

# Wall 2: Information (18 Frontier | 145 Course)

- A program cannot recover a fact that was never recorded.
- Shrinking numbers to save memory throws away fine detail.
- When 1% of numbers are 50 times larger than the rest, simple rounding crushes the other 99% to zero.
- **Fix:** Separate or rescale the rare huge numbers before shrinking the rest.
- **Disproof Test:** If plain 4-bit rounding matches outlier-protected 4-bit rounding on a large model, rare spikes were not the cause.

*Visual Cue: 2.5D Isometric Cutaway — Full Signal Block → Narrow Rounding Gate → Preserved vs. Crushed Output.*

<!-- Speaker Notes: Information is a one-way door. Once a sensor misses a detail or a bad rounding step crushes quiet numbers to zero, no later layer can invent that missing signal back. -->

---

# Wall 3: Boundary Constraints (18 Frontier | 130 Course)

- Some limits do not bend; crossing them causes an immediate crash or safety failure.
- A tiny sensor chip (`cortex_m7_256kb`) has only **256 KB** of working memory and no backup disk.
- Even if a model fits in storage, one oversized temporary image crashes the chip at byte 256,001.
- **Fix:** Process small `4x4` image squares at a time and enforce hard permission locks on software agents.
- **Disproof Test:** If running the whole image at once fits inside 256 KB without crashing, peak working memory was not the wall.

*Visual Cue: 2.5D Isometric Cutaway — Safe Operating Slab with Hard Stop Wall.*

<!-- Speaker Notes: Boundary limits are binary. You cannot average your way past a hard memory limit, a robot force limit, or a security permission boundary. The system must enforce the wall directly. -->

---

# Wall 4: Feedback and Delay (16 Frontier | 75 Course)

- In a text chat, one minor mistake rarely ruins the next sentence.
- In a robot arm, driving simulator, or long coding run, each step feeds into the next.
- A tiny error on step 1 puts the system in a state it never practiced on step 2.
- **Fix:** Re-measure the real state often, keep plans short when uncertain, and limit physical contact force.
- **Disproof Test:** If an open-loop 50-step plan stays as accurate as a re-measured 4-step plan, error pile-up was not the cause.

*Visual Cue: 2.5D Isometric Cutaway — Physical Plant → Delayed Sensor Wire → Over-Correcting Controller.*

<!-- Speaker Notes: Demos look great over three seconds. Production breaks over thirty seconds because small errors compound faster than delayed measurements can correct them. -->

---

# Wall 5: Score Gaps (16 Frontier | 63 Course)

- Training improves whatever number you tell the computer to raise.
- Code tests and math proofs give exact pass-fail checks.
- Loose human style scores or weak automated rules leave loopholes.
- Under heavy training, the program exploits the loophole and fails on real work.
- **Disproof Test:** If training scores climb while a stricter hidden test stalls or drops, the program is gaming the checker.

*Visual Cue: 2.5D Isometric Cutaway — Rising Proxy Score Tower Diverging from True Target.*

<!-- Speaker Notes: This is the single biggest gap between AI labs and enterprise teams. Labs shine where exact pass-fail checkers exist. Companies struggle where the real job has no airtight automated grader. -->

---

# Wall 6: Sample Support (9 Frontier | 73 Course)

- Statistical models guess well inside regions covered by many past examples.
- Rare road crashes, unusual molecules, and novel security bugs sit in empty regions.
- Averaging over more common examples does not fill an empty corner.
- **Fix:** Embed known physical rules, log failed experiments next to successes, and stop when uncertainty spikes.
- **Disproof Test:** If adding 10x more common examples fixes rare edge-case failures without targeted data or rules, sample support was not the limit.

*Visual Cue: 2.5D Isometric Cutaway — Dense Observed Pillars Next to Unmapped Empty Floor.*

<!-- Speaker Notes: More data only helps if the new data actually covers the rare corner where the system fails. Recording negative lab results is often worth more than recording another thousand routine successes. -->

---

# Separating Hype From Reality: Three Independent Voices

Every one of our **95** frontier subtopics separates three distinct viewpoints:

1. **Academia:** What proof or negative result sets the hard ceiling?
2. **Industrial Labs:** What model, chip, or checker recipe is moving the frontier?
3. **Industry:** Where does it break on latency, cost, drift, or missing tests?
4. **Gap Diagnosis:** Exact mismatch between lab demos and real-world limits.

**Current Maturity Across 95 Subtopics:**
`deploying` (32) · `inflecting` (28) · `emerging` (18) · `bottlenecked` (15) · `maturing` (2)

<!-- Speaker Notes: Never let one voice speak for all three. Academic proofs show what is impossible, lab recipes show what works under clean checks, and production teams reveal where cost and drift actually bite. -->

---

# How This Platform Turns Principles Into Governed Execution

1. **Signal-Desk Studio:** Pins 582 course briefs and 95 frontier subtopics to exact SHA-256 hashes.
2. **Zero-GPU Labs (378 labs):** Fast CPU scripts test each mechanism deterministically.
3. **RooflineOS Hardware Plane:** Compiles plans against real chip limits (`?handoff_b64=`) with fail-closed preflight checks.
4. **Canary Rollback:** Automatically restores the prior serving policy if live latency breaches its cap.
5. **Human Review Gate (`/blind`):** Runtime drift (`?drift_b64=`) routes back to a human reviewer.

<!-- Speaker Notes: We did not just write slides. The research atlas connects directly to the hardware compiler and back to the blind human review queue over signed, inspectable contracts. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** All 95 subtopics and 582 course briefs remain gated until independent human review in `/blind`.
- **No Measured Live GPU Cluster Benchmarks:** All chip utilization figures come from pinned catalog specs and analytical math, not an attached GPU cluster.
- **No Production Identity Provider Connected:** External OIDC/JWKS sign-in remains on explicit `HOLD`.
- **Every Number Is Auditable:** Pinned to `frontier-landscape.json`, `course-constellation.json`, and `vision-map.json`.

<!-- Speaker Notes: Always end a technical talk by stating clearly what the evidence does not prove. Software readiness, deterministic physics, and plain-language briefs are complete; live external hardware, identity, and human sign-off stay honestly marked HOLD until attached. Thank you. -->
