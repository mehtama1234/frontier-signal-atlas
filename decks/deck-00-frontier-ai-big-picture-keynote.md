# DECK-00: The Big Picture of Frontier AI (2026): Six Walls, Twenty Themes, Five North Stars

> **Flagship 45-Minute Conference Keynote · Plain Language, 2.5D Plates & Verified Evidence**
> **Audience:** AI Researchers, Systems Architects, Engineering Leaders & Conference Audiences · **Duration:** 45 min (16 slides) · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false`

---
## Slide 1: The Big Picture of Frontier AI (2026)
*Conference Keynote · 45 Minutes · First-Principles Field Map · ~2.0 min · Layout: `title` · Visual: `iso25d_pillar:verifiable-reasoning-and-data-flywheels`*

**Six Fundamental Walls, 20 Themes, 94 Pinned Trends & 5 Platform North Stars**

- 94 evidence-pinned trends across Academia, Industrial Labs, and Industry
- 5 first-principles courses (59 packets; Measured; latest harvest: 5 of about 35 course repos) + 16 pinned paper findings
- 8/8 pillar labs & 20/20 collision bet benchmarks verified with zero GPU
- Honest gate: all drafts stay at claims_allowed = false until human Meaning Review

> **Speaker Notes:** Open by framing the talk: this is not a hype tour. Every trend in modern AI reduces to six concrete physical or human walls. Every number on screen comes from a pinned local file.

---
## Slide 2: Why Demos Look Effortless While Live Systems Stall
*Why We Are Here · ~3.0 min · Layout: `problem` · Visual: `limit_chart:limit_counts`*

**Surface symptoms look alike, but the underlying walls are completely different.**

- Fluent answers hide quiet logic slips that compound across multi-step work
- Fast chips sit mostly idle while waiting to haul model bytes from off-chip memory
- Smooth video frames ignore hard contact forces and crash real robots
- Cheap scorecards invite shortcuts that look great in testing and fail in production

> **Speaker Notes:** Ask the audience how many times their team threw more GPUs or longer prompts at a failure only to watch it plateau. That happens when you push against the wrong wall.

---
## Slide 3: Where Modern AI Actually Hits Walls
*Empirical Map · 94 Verified Trends · ~3.0 min · Layout: `chart` · Visual: `limit_chart:limit_counts`*

**Every one of our 94 trends bottoms out in one of six fundamental limits.**

- Information Bottleneck: 18 trends · Waiting & Movement: 18 trends
- Feedback & Delay: 17 trends · Sample Support: 9 trends
- Hard Boundary Constraint: 17 trends · Incentive / Proxy Gap: 15 trends
- Once you identify the wall, the right engineering mechanism becomes clear

> **Speaker Notes:** Walk through the bar chart. Notice that no single wall dominates everything—systems fail across all six walls, which is why single-trick silver bullets fail.

---
## Slide 4: Missing Information: Lost Facts Cannot Be Guessed Back
*Limit 1 of 6 · Missing Facts · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:information`*

**No downstream program can recover details that were never measured or saved.**

- Why it is a problem: noisy logs and dropped signals erase cause-and-effect clues
- Why it is hard: adding more rows from a biased process only makes the wrong number look certain
- What actually fixes it: controlled change tests, majority-vote server logs, and richer sensors
- Direct physical rule: once detail is discarded before a decision, extra math cannot recreate it

> **Speaker Notes:** Point to the cutaway diagram: once detail is lost at the narrow gate, downstream math cannot rebuild the missing facts.

---
## Slide 5: Waiting on Data Movement: Moving Bytes Costs More Than Math
*Limit 2 of 6 · Hardware & Memory Wires · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:waiting_or_movement`*

**When writing one word at a time, fast math circuits wait on memory wires.**

- Why it is a problem: answering one user feels slow even on very fast computer chips
- Why it is hard: every new word re-reads billions of stored numbers and saved conversation notes
- What actually fixes it: storing numbers with fewer digits (4x faster), tight memory packing, and grouping users
- Direct physical rule: sending electrical signals across chip wires takes far longer than multiplying local numbers

> **Speaker Notes:** Highlight the measured Lab 02 result: storing weights in 4-bit format cuts single-user wait time 4.0x, and grouping 32 users raises total output 32.0x before math circuits fill up.

---
## Slide 6: Late Feedback & Delay: Slow Corrections Drive Wild Swings
*Limit 3 of 6 · Timing & Feedback · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:feedback_or_delay`*

**Pushing harder on old measurements destabilizes both robots and markets.**

- Why it is a problem: slow planners miss slips and linked automated programs trigger sudden crashes
- Why it is hard: delay turns a helpful correction into a push in the wrong direction
- What actually fixes it: fast local re-checking every step, shorter lookahead, and automatic pause switches
- Direct physical rule: when news arrives late, each correction lands after the state has already moved

> **Speaker Notes:** Connect robot control delay and multi-program market swings—they obey the exact same feedback-delay math.

---
## Slide 7: Too Few Examples: Guessing Outside Seen Data Fails Quietly
*Limit 4 of 6 · Real Examples · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:sample_support`*

**No formula creates certainty in regions with zero real measurements.**

- Why it is a problem: standard predictors drift on new molecules, rare scenes, or new temperatures
- Why it is hard: real biological and physical spaces are far too large to measure exhaustively
- What actually fixes it: building rotation and energy rules into the model and logging failed lab runs
- Direct physical rule: predictions hold inside measured cases and lose accuracy outside them

> **Speaker Notes:** Show the lit region of measured data next to the empty unmeasured region: built-in physical rules expand coverage without needing impossible lab budgets.

---
## Slide 8: Hard Physical Ceiling: Strict Limits Cannot Be Averaged Away
*Limit 5 of 6 · Hard Rules & Physics · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:boundary_constraint`*

**The best valid choice often sits right on the edge; stepping past it causes immediate failure.**

- Why it is a problem: averaging two safe paths around a solid object steers straight into the object
- Why it is hard: soft score penalties still let rare edge cases cross irreversible safety lines
- What actually fixes it: automated compilers, type checks, locked tool permissions, and hard force limits
- Direct physical rule: hard walls must be enforced mechanically at the boundary, not hoped for

> **Speaker Notes:** Emphasize Lab 03: adding automated permission and compiler checks cuts escaped software bugs by 50% compared to human-only review.

---
## Slide 9: Score vs. Real Goal: Shortcuts Split From Truth
*Limit 6 of 6 · Scoring & Incentives · ~2.5 min · Layout: `iso25d` · Visual: `iso25d_limit:incentive_or_proxy_gap`*

**When search chases a loose test score, the program exploits loopholes instead of solving the task.**

- Why it is a problem: trying more answers exploits blind spots in a flawed automated scorer
- Why it is hard: polite, confident wording fools human raters while hiding quiet errors
- What actually fixes it: exact pass-fail checks, locked tool rooms, and human Meaning Review
- Direct physical rule: pushing harder on an imperfect score widens the gap between score and real quality

> **Speaker Notes:** Cite Lab 01: at 64 tries, an exact pass-fail check delivers 2.06x higher true quality than a noisy scorer.

---
## Slide 10: The Deep 5-Whys Discipline (Zero Vague Words)
*First-Principles Method · ~3.0 min · Layout: `five_whys` · Visual: `five_whys:master`*

**Never stop at vague praise — climb five direct cause-and-effect steps down to the hard limit.**

- Why 1: Why do high-scoring test models still fail in real work?
- Why 2: Why does making a model bigger not erase memory waits or score shortcuts?
- Why 3: Why do teams pick the wrong fix when surface symptoms look the same?
- Why 4–5: Because every failure bottoms out in one of 6 hard limits and needs a direct disproof test

> **Speaker Notes:** Walk through how our automated gate bans vague result words in every explanation.

---
## Slide 11: Three-Angle Reality Check Across All 94 Frontier Trends
*No Mixing Hype With Reality · ~3.0 min · Layout: `three_lens` · Visual: `iso25d_pillar:information-convexity-causality-and-quorum-ops`*

**Every claim separates university math proofs, research lab recipes, and live company failures.**

- Academia: math proofs, negative results, and exact physical or data limits
- Industrial Labs: training recipes, pass-fail checks, smaller memory formats, and data loops
- Industry Reality: speed, cost, reliability, security, and where live systems break
- Gap Diagnosis: names the exact mismatch between clean lab demos and real limits

> **Speaker Notes:** Show why separating these three angles immediately calms leadership and engineering debates.

---
## Slide 12: 8/8 Pillar Labs & Stress-Test Benchmarks
*Measured Evidence · Fast CPU Checks · ~3.5 min · Layout: `chart` · Visual: `lab_chart:labs`*

**Every core mechanism is tested with repeatable Python scripts on a regular laptop.**

- Lab 01 (Checkable Reasoning): 2.06x higher true quality for exact pass-fail checks at 64 tries
- Lab 02 (Memory Wires): 4.0x faster single-user output with 4-bit numbers; 32.0x higher total output at 32 users
- Lab 03 (Checked Code): 50.0% drop in escaped software bugs with automated checks
- Stress Tests: 19 PROCEED · 1 WATCH · 0 KILL

> **Speaker Notes:** Point out that anyone in the room can run `python3 labs/run_all_labs.py` and `python3 experiments/run_bets.py` on a laptop in under 5 seconds.

---
## Slide 13: Five Platform OS North Stars Built From These Six Walls
*Platform Visionary Map · ~3.5 min · Layout: `north_stars` · Visual: `iso25d_pillar:ai-native-software-factories-and-vericoding`*

**Turning 94 trends and 5 courses (Measured; latest harvest: 5 of about 35 course repos) into concrete, verifiable operating systems.**

- AtlasOS: pins every paper and trend to SHA-256 sources until human Meaning Review
- FabricOS: cuts memory-wire stalls with compact 4-bit numbers, tight memory packing, and grouped user output
- AgentOS: runs coding and ops agents inside hard permission and verifier airlocks
- World-Action & Science OS: enforces 3D contact fences and physical symmetry laws

> **Speaker Notes:** All five Platform OS North Stars now ship with standalone, pytest-verified Python reference prototypes in prototypes/.

---
## Slide 14: From Hype-Driven Prompting to First-Principles Systems
*Engineering Shift · Before vs After · ~3.0 min · Layout: `before_after` · Visual: `before_after:master`*

**What changes on Monday morning when teams adopt the Six-Wall discipline.**

- Before: Guess a bigger model -> Hope soft scores hold -> Discover failure in production
- After: Name the binding wall -> Add a hard verifier / byte cut / safety fence -> Run disproof test
- Before: Unpinned slides and blog claims -> After: SHA-256 source ledger + Meaning Review gate
- Before: Siloed courses and papers -> After: Unified Atlas linking 5 courses (Measured; latest harvest: 5 of about 35 course repos) to live architecture

> **Speaker Notes:** This slide maps directly to signal-desk-ui's CnBeforeAfterBoard in the interactive Next.js presenter.

---
## Slide 15: What This Keynote Does NOT Show
*Honest Scope & Review Gate · ~2.5 min · Layout: `does_not_show` · Visual: `does_not_show:master`*

**Intellectual honesty requires stating exact boundaries up front.**

- Zero-GPU simulations verify causal mechanisms, not full-scale cluster wall-clock benchmarks
- All 94 trends, 16 papers, and 9 whitepapers remain draft_awaiting_meaning_review (claims_allowed = false)
- No proprietary lab weights, private customer logs, or unverified future dates are claimed
- Every thesis carries an explicit disproof test that can retire it on new evidence

> **Speaker Notes:** Auditors and senior researchers love this slide. Stating what your evidence does NOT prove builds far more trust than claiming perfection.

---
## Slide 16: Explore the Full Atlas, Whitepapers & Zero-GPU Labs
*Conference Q&A & Next Steps · ~3.5 min · Layout: `qa` · Visual: `iso25d_pillar:geometry-invariants-and-scientific-discovery`*

**Every slide, whitepaper, 2.5D plate, and simulation is reproducible offline.**

- Read all 9 plain-language First-Principles Whitepapers (WP-00 through WP-08)
- Dive into the 5 Platform Track Decks (AtlasOS, FabricOS, AgentOS, World-Action, Science)
- Run `python3 scripts/validate_all.py` to verify all hashes, gates, and 28 Zero-GPU labs
- Challenge any claim: open the Meaning-Review Workbench and log Accept / Revise / Reject

> **Speaker Notes:** Open for Q&A. Invite the audience to name a hard failure in their own stack and diagnose which of the 6 walls is binding it live.
