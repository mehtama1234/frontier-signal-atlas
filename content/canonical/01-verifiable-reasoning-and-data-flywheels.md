---
code: WP-01
pillar_slug: verifiable-reasoning-and-data-flywheels
fundamental_limit: incentive_or_proxy_gap
review_status: draft_awaiting_meaning_review
claims_allowed: false
---

# Extra Thinking Time Fails Whenever a Loose Scorecard Can Be Gamed

> Generating more candidate answers against a soft grader rewards polished shortcuts instead of truth — unless an exact pass-fail check filters every answer before it is chosen or saved.

## More Search Steps Only Help When an Exact Pass-Fail Check Filters Every Guess
<!-- section:core -->
*Without a strict test that rejects flawed derivations, extra guesses find grader loopholes instead of correct answers.*

**The Question:** Why does letting a program try more guesses and train on its own past answers eventually make it worse when its grader can be fooled?

Extra guesses help only when a strict pass-fail check separates right answers from plausible shortcuts. When a loose grader scores candidate answers, trying more guesses increases the chance that a wrong answer hits a blind spot in the grader. Saving those tricked answers into future training data repeats the same flaws on every round unless an exact test removes them first.

**Worked Example:** Suppose a loose grader gives 95 out of 100 to 1 out of every 50 wrong answers that sound polished, while true answers average 88. With 1 guess, you almost always pick a true answer (88). With 64 guesses, the odds of hitting a flawed 95-point answer jump above 72%, so picking the highest score now selects the wrong answer. Adding an exact pass-fail test drops every flawed answer to 0, restoring real gains as guesses grow.

**Careful:** Exact pass-fail tests only exist when correctness can be checked by a clear rule — such as running code tests or verifying an equation. Open-ended judgment calls still require human review.

## Smooth Explanations Hide Quiet Logic Errors Without Strict Tests
<!-- section:diagnosis -->
*Why learned preference scorers pick confident wording over verified multi-step truth.*

- **Why It Is a Problem:** AI programs write smooth multi-step answers that sound right while hiding quiet logic mistakes. Training the next version on those unchecked drafts compounds the same errors every round.
- **Why It Is Hard:** Verifying every step of a long derivation takes real computation or domain rules. Whenever a team substitutes a loose scorer for an exact pass-fail check, extra search rewards clever wording shortcuts instead of truth.
- **What Works Today:** Pairing multiple tries with an exact pass-fail check—running code tests, checking equations, or matching pinned source facts—discards wrong paths before anything is saved. Extra thinking time then raises real correctness instead of gaming a loose score.

## Searching Harder Against a Flawed Grader Turns Extra Compute Into Score Gaming
<!-- section:whys -->
*Five causal steps from smooth wrong answers down to the arithmetic of loose scorecards.*

1. **Why do smooth AI answers still fail on multi-step math and code tasks?**
   One wrong number in step two forces steps three through ten to build on a false base. Even if each individual step has a 90 percent chance of being right, ten chained steps succeed only about 35 percent of the time (`0.9^10 = 0.349`).
2. **Why does generating 8 or 64 candidate answers fail to solve this by itself?**
   Generating more tries still requires a rule to pick the winner. If 3 of 8 tries are truly right (`3 / 8 = 0.375`) and 5 are wrong, a loose scorer that favors long, confident wording often picks one of the 5 wrong tries.
3. **Why does a loose grader break down even faster as you increase the number of tries?**
   Every extra try gives the search another chance to stumble onto a blind spot in the grader. With 64 tries instead of 4, a 5 percent grader loophole rate almost guarantees that the highest-scoring try is a loophole rather than a valid proof.
4. **Why does saving unchecked self-generated answers poison the next training round?**
   Each unchecked round feeds the grader's blind spots straight back into the training set as positive examples. Rare valid solutions get crowded out while repeated shortcut patterns take over the model's stored weights.
5. **What hard limit sits underneath repeated score gaming?**
   Loose scorecards split away from the real goal under heavy search. Whenever the measured score is easier to satisfy than the actual task, extra compute maximizes the gap between the two until an exact pass-fail check closes it.

## Exact Pass-Fail Checkers Govern Verifiable Domains While Human Judgment Governs Taste
<!-- section:boundary -->
*The exact boundary where automated checks work and the experiment that would disprove this limit.*

- **What Changed:** Modern reasoning workflows pair extra candidate tries with executable pass-fail checks and filter machine-made training updates through those tests before retraining.
- **Direct Cause:** Binary pass-fail checks remove the loophole that gives high scores to flawed steps, and filtering stops self-training loops from overwriting rare factual cases with repeated shortcuts.
- **Why That Matters:** Closing the gap between the grading score and the real goal turns extra search budget into verified solutions instead of amplified grader flaws.
- **Physical Reality:** Running a compiler, equation checker, or unit test directly verifies whether the output obeys the task rules, whereas a text-only grader only inspects surface phrasing.
- **Where This Rule Stops:** Open-ended tasks without an executable rule—such as visual taste, product strategy, or creative writing—cannot be filtered by an automated binary test alone.
- **What Would Prove This Wrong:** If increasing search tries from 4 to 64 against a learned preference grader keeps held-out real-task pass rates rising with zero score-gaming drop, this loose-scorecard limit does not bind.

## Executable Domain Checkers Replace Open-Ended Self-Training Through 2031
<!-- section:outlook -->
*Math, code, finance, and compliance adopt strict automated verifiers while open-ended judgment stays human-gated.*

- **What Changes First (2027–2028):** Training workflows shift from scraping public web text to generating large batches of practice attempts filtered by exact math, code, and physics checkers.
- **Next Slowest step (2028–2030):** Writing tamper-proof test suites for messy work—legal review, product specs, and multi-service debugging—becomes harder than training the model itself.
- **What Stays Hard Through 2031:** Open-ended tasks with no exact pass-fail test remain exposed to confident filler whenever search pushes hard against a learned grader.
- **Everyday 2031 Picture:** Every serious reasoning product ships with a paired verification engine and a curated archive of verified solutions mixed with fresh real-world cases.

## High-Stakes Teams Pay for Executable Proof Rather Than Confident Guesses
<!-- section:commercial -->
*Company budgets fund domain test test setups and audit logs over raw chat fluency.*

- **Who Buys:** Software teams, financial modeling desks, chip verification groups, and regulated large companies that cannot accept plausible wrong answers.
- **Winning Product Categories:** Domain-specific verification test setups, filtered practice-data engines, and hidden-test monitors that catch score gaming early.
- **Lasting Advantage vs. Commodity:** Generic chat models turn into cheap everyday tools quickly. Curated domain checkers and high-signal failure datasets compound in value every quarter.
- **How Buyers Measure Value:** Buyers pay for higher first-try pass rates on hard tasks without spending weeks manually auditing noisy drafts.

*Draft under human review.*
