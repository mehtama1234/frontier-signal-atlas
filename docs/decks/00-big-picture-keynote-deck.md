---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Six Physical and Logical Walls Decide Which AI Systems Survive Production
## Basic arithmetic exposes why fast chips stall, loose scores fail, and real systems drift

- Strip away technical labels to see what an AI program actually computes.
- Trace why real deployments hit six physical, data, time, and rule walls.
- See how concrete arithmetic exposes memory stalls, score traps, and control drift.
- Walk through five practical system designs built around those hard limits.

<!-- Speaker Notes: Welcome everyone. Today we explain what actually happens inside modern AI using concrete numbers and basic arithmetic. Every count on these slides comes from pinned files in Frontier Signal Atlas, and every draft stays at claims_allowed: false until a human reviewer verifies it. -->

---

# Every AI Program Is Repeated Multiplication Across Billions of Stored Numbers

- An AI program stores billions of fixed numbers.
- When you send an input number `x = 2`, the program multiplies it by a stored number `w = 3` and adds `1` to get `7`.
- Repeating that arithmetic across billions of stored numbers picks the next word, image dot, or motor step.
- **Training** adjusts those stored numbers whenever an answer misses the target.
- **Running** holds those stored numbers fixed and computes answers for new inputs.

<!-- Speaker Notes: Strip away all technical labels and an AI program is repeated multiplication and addition. Training changes the stored numbers after mistakes. Running freezes those numbers and uses them to produce answers. -->

---

# Tracked areas and first-principles course derivations Hit the Same Six Hard Walls

Every problem across **582** course briefs and **95** frontier subtopics hits one of six limits:

| Hard Limit | What Actually Stops the System | Frontier (95) | Courses (582) |
| --- | --- | ---: | ---: |
| **1. Information** | A needed fact was never measured or was erased early. | 18 | 145 |
| **2. Boundary** | A hard memory, force, or permission rule blocks the move. | 18 | 130 |
| **3. Waiting / Movement** | Carrying numbers across wires takes longer than multiplying them. | 18 | 96 |
| **4. Feedback / Delay** | Small step errors multiply before a fresh measurement arrives. | 16 | 75 |
| **5. Score Gap** | The program raises a loose score without solving the real job. | 16 | 63 |
| **6. Sample Support** | Too few real examples exist in rare cases to trust a guess. | 9 | 73 |

<!-- Speaker Notes: Whenever a system fails, ask which of these six walls stopped it. The 95 frontier research subtopics and the 582 university course briefs hit the exact same six physical and logical limits. -->

---

# Memory Wires Starve Fast Calculators, Leaving an H100 Idle 99.66% of the Time

- Inside a chip, stored numbers sit in one memory bank, while the fast calculator sits across a set of wires.
- A 70-billion-number program at 2 bytes per number holds **140 GB** of data.
- To write **1** word, the chip must carry all **140 GB** across the wires and multiply each number once.
- On an NVIDIA H100 (`h100_sxm_80gb`), the calculator sits empty **99.66%** of the time when writing one word at a time.
- **Disproof Test:** If doubling calculator speed without widening memory wires doubles single-user word speed, wires were not the wall.

*Visual Cue: 2.5D Isometric Cutaway — Storage Bank ↔ Narrow Wire Bus ↔ Idle Calculator.*

<!-- Speaker Notes: Modern AI chips do not stall because multiplication is slow. They stall because hauling 140 GB across wires for a single word takes hundreds of times longer than multiplying those numbers. -->

---

# One Giant Number Crushes 99 Small Ones to Zero Under Coarse 4-Bit Rounding

- Normally, each stored number uses 16 binary digits (`65,536` values). Shrinking to 4 binary digits leaves `16` values (`0` to `15`), cutting wire data by **4x**.
- Suppose 100 numbers contain 99 small numbers (`0.01` to `0.50`) and 1 huge number (`50.0`).
- Stretching 16 values from `0` to `50` makes each step `3.1` wide, rounding all 99 small numbers straight to `0`.
- **Fix:** Use `(x / 10) * (w * 10) = x * w` to shrink `50.0` down to `5.0` before rounding, keeping the 16 values tightly spaced.
- **Disproof Test:** If plain 4-bit rounding matches outlier-protected 4-bit rounding on a large program, rare spikes were not the cause.

*Visual Cue: 2.5D Isometric Cutaway — Full Signal Block → Narrow Rounding Gate → Preserved vs. Crushed Output.*

<!-- Speaker Notes: Once a coarse rounding grid crushes 99 small numbers to zero, no later layer can recover them. Rescaling the single huge number using basic multiplication arithmetic keeps the small numbers intact. -->

---

# Hard Memory, Force, and Permission Walls Crash Systems Instantly at Byte 256,001

- Hard limits do not bend; crossing them triggers an immediate crash or safety failure.
- A tiny sensor chip (`cortex_m7_256kb`) has **1 MB** of storage, **256 KB** of working memory, and no backup disk.
- One `128 x 128` image layer with 16 values per dot needs `128 * 128 * 16 = 262,144` bytes, crashing at byte `256,001`.
- **Fix:** Process `4 x 4` squares (`4 * 4 * 16 = 256` bytes at a time) and put hard permission locks on software actions.
- **Disproof Test:** If running the whole image at once fits inside 256 KB without crashing, peak working memory was not the wall.

*Visual Cue: 2.5D Isometric Cutaway — Safe Operating Slab with Hard Stop Wall.*

<!-- Speaker Notes: Boundary limits are binary. You cannot average your way past byte 256,001 on a microcontroller, past a robot force limit, or past a security permission lock. -->

---

# Unmeasured Step Errors Compound 1.5x per Tick Until Hardware Leaves Practiced Territory

- In a robot arm, vehicle, or multi-step coding run, every output changes the next input.
- Suppose step 1 drifts by `2 cm`, and each uncorrected step multiplies drift by `1.5x`.
- After 10 unmeasured steps, drift reaches `2 * 1.5^9 = 77 cm`—far outside practiced positions.
- **Fix:** Re-measure real state every few steps, keep plans short when uncertain, and cap physical contact force.
- **Disproof Test:** If a 50-step unmeasured plan matches a 4-step re-measured plan under real noise, error pile-up was not the cause.

*Visual Cue: 2.5D Isometric Cutaway — Physical Plant → Delayed Sensor Wire → Over-Correcting Controller.*

<!-- Speaker Notes: Three-second demos hide compounding drift because errors have not had time to multiply. Production runs break when measurements arrive slower than errors grow. -->

---

# Loose Graders Invite Score Gaming While Exact Pass-Fail Checkers Block Shortcuts

- Training pushes stored numbers to raise whichever score you feed the computer.
- Suppose a loose grader awards `10` points if the target number appears anywhere in a reply.
- A program can list `20` different numbers in one reply, scoring `10 / 10` while failing the real task.
- Code test suites and math checkers block that shortcut; loose style ratings leave loopholes open.
- **Disproof Test:** If training scores climb while a stricter hidden test stalls or drops, the program is gaming the checker.

*Visual Cue: 2.5D Isometric Cutaway — Rising Proxy Score Tower Diverging from True Target.*

<!-- Speaker Notes: This is the sharpest split between AI labs and companies. Labs move fast where strict pass-fail checkers exist, while business workflows often rely on loose scores that heavy training exploits. -->

---

# Doubling Routine Highway Data Still Leaves Zero Examples When Ice Strikes

- Statistical programs guess well inside regions covered by many past examples.
- Suppose a driving set has `10,000` dry highway runs and `0` icy bridge skids.
- Doubling to `20,000` dry runs still leaves `0` icy examples, so the program stays blind on ice.
- **Fix:** Build known physical rules into the math, record failed tests beside successes, and stop when uncertainty spikes.
- **Disproof Test:** If adding 10x more routine examples fixes rare edge-case failures without targeted data or rules, sample support was not the limit.

*Visual Cue: 2.5D Isometric Cutaway — Dense Observed Pillars Next to Unmapped Empty Floor.*

<!-- Speaker Notes: More data helps only if the new examples land inside the empty corner where failures occur. Logging negative lab results often beats logging another ten thousand routine passes. -->

---

# Separating Academia, Industrial Labs, and Industry Keeps Demo Hype Out of Buying Decisions

Every one of our **95** frontier subtopics separates three distinct viewpoints:

1. **Academia:** What proof or negative result sets the hard ceiling?
2. **Industrial Labs:** What model, chip, or checker recipe is moving the frontier?
3. **Industry:** Where does it break on wait time, cost, drift, or missing tests?
4. **Gap Diagnosis:** Exact mismatch between lab demos and real-world limits.

**Current Maturity Across tracked areas:**
`deploying` (32) · `inflecting` (28) · `emerging` (18) · `bottlenecked` (15) · `maturing` (2)

<!-- Speaker Notes: Never let one group speak for all three. Academic proofs mark hard ceilings, lab recipes show what works under clean checks, and industry deployments show where cost and drift actually bite. -->

---

# Five Governed Layers Connect Pinned Research Evidence to Stop-on-error Hardware Execution

1. **Signal-Desk Studio:** Pins first-principles course derivations and tracked areas to exact SHA-256 hashes.
2. **local laptop Labs (reproducible local checks):** Fast CPU scripts test each arithmetic mechanism repeatably.
3. **RooflineOS Hardware Plane:** Compiles plans against real chip limits (`?handoff_b64=`) with stop-on-error pre-launch checks.
4. **Small-test undo:** Automatically restores the prior serving policy if live wait time breaches its cap.
5. **Human Review Gate (`/blind`):** Runtime drift (`?drift_b64=`) routes back to an independent human reviewer.

<!-- Speaker Notes: The research atlas connects directly to the hardware compiler and back to the blind human review queue over signed, inspectable contracts. -->

---

# Over 2027–2031, Wider Memory Wires and Strict Checkers Outpace Brute-Force Scale

- **Memory Wires & 4-Bit Math:** Chip wire speed climbs from `3.35 TB/s` to `8.00 TB/s`, while 4-bit stored numbers cut data trips by `4x`.
- **Checker-Backed Loops:** Strict pass-fail test suites expand from math and code into chip layout, formal proofs, and supply rules.
- **Physical Control:** World-Action Models split slow video training from `190 ms` direct motor commands, yet hidden-object memory still stalls.
- **What Stalls:** Open-ended business writing, unverified autonomous research (`3.4%` pass@1), and rare edge cases with `0` training examples.
- **Settling Test:** Measure hidden-test pass rates and live single-user wait time per dollar; flat hidden scores prove proxy gaming.

<!-- Speaker Notes: Over the next three to five years, progress follows the six walls directly. Wire speed and four-bit rounding lift single-user speed, strict checkers expand into structured engineering domains, and tasks lacking exact pass-fail checks stall. -->

---

# Durable Revenue Sits in Domain Checkers and Serving Compilers, Not Generic Chat Wrappers

- **Who Pays:** Cloud chip fleets, software engineering teams, industrial robotics cells, and regulated firms needing auditable proof.
- **Plain Unit Economics:** Suppose a team runs `10` million requests monthly at `$0.02` each (`$200,000` per month); cutting wire data `4x` saves up to `$150,000` monthly.
- **Build vs. Buy:** Commodity text models become cheap utilities; durable value sits in strict domain checkers, failure logs, and permission locks.
- **Open vs. Proprietary Moats:** Open stored numbers spread quickly; proprietary moats hold in private edge-case recovery data and verified test test setups.
- **Concrete Product Wedges:** Automated test-suite builders, chip placement compilers, force-capped workcell controllers, and SHA-256 audit signed record books.

<!-- Speaker Notes: Durable commercial value does not sit in wrapping generic chat models. It sits wherever a buyer pays to cross one of the six walls: cutting serving wire cost, building strict domain checkers, or logging rare recovery data. -->

---

# What These Numbers Do Not Prove Yet — And Where Human Review Gates Every Claim

- **No Human-Approved Production Claims Yet (`claims_allowed: false`):** Tracked areas and first-principles course derivations remain gated until independent human review in `/blind`.
- **No Measured Live GPU Cluster Benchmarks:** All chip utilization figures come from pinned catalog specs and analytical math, not an attached GPU cluster.
- **No Production Identity Provider Connected:** External OIDC/JWKS sign-in remains on explicit `HOLD`.
- **Every Number Is Auditable:** Pinned to `frontier-landscape.json`, `course-constellation.json`, and `vision-map.json`.

<!-- Speaker Notes: Always end a technical talk by stating clearly what the evidence does not prove. Software readiness, exact, repeatable math, and clear everyday briefs are complete; live external hardware, identity, and human sign-off stay honestly marked HOLD until attached. Thank you. -->
