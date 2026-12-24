# DECK-00: The Big Picture of Frontier AI (2026): Six Limits, Twenty Themes, Five Platform Plans

> **A conference talk in plain language, with drawings and checked evidence.**
>
> This talk maps the basic limits that hold back modern AI systems. It is for researchers, engineers and leaders, with or without a technical background. You will learn the six limits, how to spot which one holds a system back, and how to test a claimed fix.
>
> **For:** AI Researchers, Systems Architects, Engineering Leaders & Conference Audiences · **Length:** about 45 minutes, 16 slides · `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` (no claim is approved until a person finishes the Meaning Review)

---
## Slide 1: The Big Picture of Frontier AI (2026)
*Conference talk · Map of the field · about 2.0 minutes*

**Six basic limits, twenty themes and five platform plans.**

- The topic map lists 94 trends (Measured). Each trend is checked from three sides: universities, research labs and companies.
- The talk draws on 5 first-principles courses with 59 study notes, called packets (Assumed: an older count in the records; the current course file differs).
- It also uses 16 pinned paper findings (Measured).
- The repo holds 8 small labs that run on an ordinary laptop (Measured). All 8 labs passed, and so did 20 stress tests (Simulated). None of them needs a graphics chip.
- Every draft keeps the status `claims_allowed = false`. It stays that way until a person reads it and marks it Accept, Revise or Reject. This step is called Meaning Review.

> **Speaker Notes:** Open by saying what the talk is for. Most problems in modern AI trace back to six concrete limits. Some limits are physical, and some come from how people set goals and scores. Every number on screen comes from a file in this repo. Each number carries a label that says how it was obtained.

---
## Slide 2: Why Demos Look Easy While Live Systems Stall
*Why we are here · about 3.0 minutes*

**The symptoms look alike, but the causes differ.**

- A fluent answer can hide a small logic error. In work with many steps, each error feeds into the next step.
- Fast chips sit idle much of the time. They wait for the model's stored numbers to arrive from memory outside the chip.
- Smooth generated video does not model contact forces. A robot trained on it can crash into real objects.
- A cheap automatic score invites shortcuts. A system can pass the test and still fail at the real task.

> **Speaker Notes:** Ask the audience how often their team added more chips or longer prompts to fix a failure. Then ask how often the gain stopped soon after. That happens when the fix does not act on the limit that actually holds the system back.

---
## Slide 3: Where Modern AI Reaches Its Limits
*Map of all trends · about 3.0 minutes*

**Each trend traces back to one of six basic limits.**

- Missing information: 18 trends (Measured). Waiting on data movement: 18 trends (Measured).
- Late feedback: 17 trends (Measured). Too few examples: 9 trends (Measured).
- Hard limits that must not be crossed: 17 trends (Measured). Gap between the score and the real goal: 15 trends (Measured).
- Once a team knows which limit holds it back, it can pick a fix that acts on that limit.

> **Speaker Notes:** Walk through the bar chart. No single limit covers most of the trends. Systems fail across all six limits. So no single fix can solve every failure.

---
## Slide 4: Missing Information: Lost Facts Cannot Be Recovered
*Limit one: missing facts · about 2.5 minutes*

**Later programs cannot recover details nobody measured or saved.**

- The problem: noisy records and dropped signals erase clues about what caused what.
- Why it is hard: more data from a biased process repeats the same bias. The wrong number then looks more certain.
- What fixes it: controlled tests that change one thing at a time. Server records confirmed by a majority vote. Sensors that record more detail.
- The basic rule: once a detail is thrown away before a decision, no calculation can bring it back.

> **Speaker Notes:** Point to the cutaway drawing. It shows detail being lost at a narrow point in the system. Calculations after that point cannot rebuild the missing facts.

---
## Slide 5: Waiting on Data Movement
*Limit two: moving data · about 2.5 minutes*

**Moving data costs more time than math. The math circuits wait for memory.**

- The problem: an answer to one user feels slow, even on fast computer chips.
- Why it is hard: each new word requires reading billions of stored numbers again. It also rereads the saved notes from the conversation so far.
- What fixes it: storing numbers with fewer digits, packing memory tightly and serving many users together. In the lab model, fewer digits gave 4x faster output (Simulated).
- The basic rule: sending signals across chip wires takes far longer than multiplying numbers already on the chip.

> **Speaker Notes:** Point to lab02. In this laptop model, storing the model's numbers in 4-bit form cut the wait for a single user by 4.0x (Simulated). Serving 32 users together raised total output by 32.0x (Simulated). This holds until the math circuits are fully busy.

---
## Slide 6: Late Feedback: Slow Corrections Cause Large Swings
*Limit three: timing · about 2.5 minutes*

**Acting hard on old measurements can upset robots and markets.**

- The problem: a slow planner misses a slip. Linked automated programs in a market can set off sudden crashes.
- Why it is hard: with a delay, a helpful correction can push the system in the wrong direction.
- What fixes it: quick local rechecks at every step, planning fewer steps ahead, and automatic pause switches.
- The basic rule: when news arrives late, each correction lands after the situation has already changed.

> **Speaker Notes:** Connect delays in robot control with sudden swings among many trading programs. Both are cases of delayed feedback. One set of equations describes both.

---
## Slide 7: Too Few Examples: Guesses Outside the Data Fail Quietly
*Limit four: real examples · about 2.5 minutes*

**No formula gives certainty where nothing was measured.**

- The problem: standard prediction programs go wrong on new molecules, rare scenes or new temperatures.
- Why it is hard: the space of possible molecules and physical setups is too large to measure fully.
- What fixes it: building known rules about rotation and energy into the model. Teams also record failed lab runs, not only successes.
- The basic rule: predictions hold inside the measured cases and lose accuracy outside them.

> **Speaker Notes:** Show the lit region of measured data next to the empty region in the drawing. Rules built into the model extend what it covers. This avoids lab budgets that no team could afford.

---
## Slide 8: Hard Limits: Strict Rules Cannot Be Averaged Away
*Limit five: hard rules · about 2.5 minutes*

**The best allowed choice often sits right at the limit.**

- The problem: averaging two safe paths around an object can steer straight into the object.
- Why it is hard: a soft score penalty still lets rare cases cross safety lines that cannot be undone.
- What fixes it: compiler checks, type checks, locked tool permissions and hard force limits. A compiler turns code into a runnable program and rejects code that breaks its rules.
- The basic rule: a hard limit must be enforced by a mechanism at the limit itself. Hoping is not enough.

> **Speaker Notes:** Point to lab03. Adding automatic permission and compiler checks cut escaped software bugs by 50% (Simulated). Escaped bugs are bugs that slip past review. The baseline was review by people alone.

---
## Slide 9: Score Versus Real Goal
*Limit six: scores and goals · about 2.5 minutes*

**A search that chases a loose score exploits gaps in the test.**

- The problem: trying many answers finds the blind spots of a flawed automatic grader.
- Why it is hard: polite, confident wording can fool human raters and hide quiet errors.
- What fixes it: exact pass-fail checks, tools that run only with fixed locked permissions, and human Meaning Review.
- The basic rule: pushing harder on an imperfect score widens the gap between the score and real quality.

> **Speaker Notes:** Cite lab01. At 64 tries, an exact pass-fail check gave 2.06x the true quality of a noisy grader (Simulated). Both setups get the same number of tries. Only the checker differs.

---
## Slide 10: The Five Whys: Ask Why Until You Reach the Limit
*Method · about 3.0 minutes*

**Do not stop at vague praise. Follow five cause-and-effect steps down to the basic limit.**

- First why: why do models with high test scores still fail in real work?
- Second why: why does a bigger model not remove memory waits or score shortcuts?
- Third why: why do teams pick the wrong fix when the symptoms look the same?
- Fourth and fifth why: each failure traces back to one of six basic limits. Each explanation also needs a direct test that could prove it wrong.

> **Speaker Notes:** Explain the automatic check in this repo. It rejects vague result words in every explanation. These are words that praise a result without naming its cause.

---
## Slide 11: Three Views on Each Trend
*Keep claims apart from reality · about 3.0 minutes*

**Each claim keeps university proofs, research lab recipes and company failures apart.**

- Universities: math proofs, negative results, and exact limits set by physics or by the data.
- Research labs: training recipes, pass-fail checks, smaller number formats, and loops that feed checked results back into training data.
- Companies: speed, cost, reliability, security, and where live systems break.
- The gap: each trend names the exact mismatch between clean lab demos and the real limits.

> **Speaker Notes:** Show why keeping the three views apart helps. Leaders and engineers can then discuss one view at a time. A lab result is no longer mistaken for a company result.

---
## Slide 12: Eight Laptop Labs and Twenty Stress Tests
*Results from laptop checks · about 3.5 minutes*

**Each core mechanism is tested with repeatable Python scripts on an ordinary laptop.**

- In lab01, checkable reasoning: exact pass-fail checks gave 2.06x the true quality at 64 tries (Simulated).
- In lab02, memory traffic: 4-bit numbers gave 4.0x faster output for one user (Simulated). Serving 32 users together gave 32.0x the total output (Simulated).
- In lab03, checked code: automatic checks cut escaped software bugs by 50.0% (Simulated).
- Stress tests: 19 PROCEED, 1 WATCH and 0 KILL verdicts (Simulated).

> **Speaker Notes:** Anyone in the room can run `python3 labs/run_all_labs.py` and `python3 experiments/run_bets.py` on a laptop. The deck reports that both finish in under 5 seconds (Assumed: the source reports it, not checked here).

---
## Slide 13: Five Platform Plans Built on the Six Limits
*Platform plan map · about 3.5 minutes*

**Turning the trends and courses into software that can be checked.**

- AtlasOS: links every paper and trend to its source file by a SHA-256 hash. The hash is a short code that changes whenever the file changes. Claims wait for Meaning Review.
- FabricOS: cuts the time chips spend waiting for memory. It uses compact numbers with fewer digits, tight memory packing and serving users in groups.
- AgentOS: runs coding and operations agents behind hard permission limits and automatic checkers. An agent is an AI program that takes actions, such as editing code.
- World-Action OS and Autonomous Science OS: enforce limits on 3D contact forces and on physical symmetry laws.

> **Speaker Notes:** Each of the five platform plans has a small reference program in Python in `prototypes/`. The folder holds 7 reference programs (Measured). All of them pass their pytest tests (Simulated).

---
## Slide 14: From Guesswork to First-Principles Systems
*How engineering work changes · about 3.0 minutes*

**What changes on Monday when a team uses the six-limit method.**

- Before: guess that a bigger model will help, hope soft scores hold, and find the failure in production.
- After: name the limit that holds the system back. Add a hard checker, cut the data moved, or add a safety limit. Then run the test that could disprove the fix.
- Before: slides and blog claims with no sources. After: a record of SHA-256 source hashes plus the Meaning Review step.
- Before: courses and papers kept apart. After: one atlas that links 5 courses (Assumed: an older count in the records; the current course file differs) to working designs.

> **Speaker Notes:** This slide matches the before-and-after board `CnBeforeAfterBoard` in the interactive Next.js presenter. Next.js is a toolkit for building websites.

---
## Slide 15: What This Talk Does Not Show
*Honest scope and review step · about 2.5 minutes*

**State the limits of the evidence at the start.**

- The laptop runs check cause and effect in small models. They are not timing tests on full-size computer clusters.
- All 94 trends (Measured), 16 papers (Measured) and 9 whitepapers (Measured) are still drafts. Each keeps `draft_awaiting_meaning_review` and `claims_allowed = false`.
- The talk claims no private model weights, no private customer records and no unchecked future dates. Model weights are the stored numbers a model learns.
- Every main claim names a test that could prove it wrong. New evidence can retire the claim.

> **Speaker Notes:** Reviewers and senior researchers often ask for this slide. Saying what the evidence does not prove helps them judge what it does prove.

---
## Slide 16: Read, Run and Challenge the Atlas
*Questions and next steps · about 3.5 minutes*

**Every slide, whitepaper, drawing and lab can be rebuilt without an internet connection.**

- Read the 9 plain-language whitepapers, WP-00 to WP-08 (Measured).
- Open the 5 track decks: AtlasOS, FabricOS, AgentOS, World-Action OS and Autonomous Science OS (Measured).
- Run `python3 scripts/validate_all.py`. It checks the source hashes and review gates, reruns the stress tests and reference programs, and rebuilds the output files.
- Challenge any claim: open the Meaning Review workbench and record Accept, Revise or Reject.

> **Speaker Notes:** Open for questions. Ask someone in the audience to name a hard failure in their own system. Then work out together which of the six limits holds it back. End by pointing to the whitepapers and the workbench as the next place to go.
