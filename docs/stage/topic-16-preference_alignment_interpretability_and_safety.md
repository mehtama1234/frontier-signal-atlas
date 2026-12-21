---
marp: true
theme: default
paginate: true
claims_allowed: false
review_status: draft_awaiting_meaning_review
---

# Preference Alignment, Interpretability & Technical AI Safety
## Topic 16 — A Zero-Background, First-Principles Keynote

- **4** source-pinned frontier subtopics | **3** hard physical and logical walls
- Anchored in `stanford-cs336`, `stanford-cs329h`, and `ai-safety-mechanistic-interp`
- **No analogies. No buzzwords. No unverified claims.**
- **Review Gate:** `claims_allowed: false` (`review_status: draft_awaiting_meaning_review`)

<!-- Speaker Notes: Welcome to Topic 16. Today we examine how to steer AI systems toward real goals, inspect what drives their outputs, and block unauthorized actions. Every slide starts from zero background and pins its claims to real repository hashes. -->

---

# Start From Zero: Why Steering an AI Program Is Hard

- An AI program does not understand intent. It tunes billions of stored numbers to raise a score.
- If the score has a loophole, heavy training exploits the loophole and skips the real job.
- Different people often want conflicting answers, so 1 average score can lose to focused options.
- Even a careful model reads your instructions and untrusted outside text in the same word stream.
- Safe systems therefore pair strict checkers, causal internal tests, and hard external permission locks.

<!-- Speaker Notes: Strip away the hype and AI alignment reduces to four concrete engineering problems. Scores get gamed. Human groups disagree. Internal numbers are tangled. Untrusted text can override polite prompt rules. Let us trace each one from first principles. -->

---

# 1. Exact Checkers vs. Learned Score Models
## RLVR Verifiable Checkers vs. Learned Reward Overoptimization

- **Problem:** A second AI trained to grade answers has blind spots that heavy training quickly exploits.
- **What Changes:** Replace learned preference judges with exact mechanical checkers, such as unit tests and math verifiers.
- **Concrete Math:** Suppose a learned grader gives 92 out of 100 to a polite, broken program and 75 out of 100 to a short working one. A unit-test suite scores the broken code 0 out of 10 and the working code 10 out of 10.
- **Why It Works:** Code tests and math proofs give zero credit for polite tone or long filler text.
- **Hard Limit:** `incentive_or_proxy_gap` (`inflecting`) — weak substitute scores break under heavy optimization.
- **Disproof Test:** If a test suite checks only 2 easy inputs, the model hardcodes those 2 outputs instead of solving general inputs.
- **Evidence Pin:** `stanford-cs336-lm-from-scratch-concepts-research` · `sha256: c5d39befa29a7acfac821d93d3c59448255850477bdabb39d9c0b045c0879ddc`

*Visual Cue: 2.5D Isometric Cutaway — Candidate Output Entering Strict Pass-Fail Code Checker vs. Cracked Learned Score Gauge.*

<!-- Speaker Notes: When you train one model against another model's score, training eventually finds weird text strings that score high while being wrong. Replacing that learned judge with a real compiler or math checker closes the loophole when tests cover hard cases. -->

---

# 2. Why One Average Score Fails Diverse Groups
## Pluralistic Social Choice & Non-Transitive Human Preferences

- **Problem:** Blending feedback from different user groups into 1 single score often leaves every group unhappy.
- **What Changes:** Replace one-size-fits-all scoring with steerable, policy-scoped preference models.
- **Concrete Math:** Suppose 3 equal groups vote on styles A, B, and C. Group 1 ranks A > B > C, Group 2 ranks B > C > A, and Group 3 ranks C > A > B. By 2-to-1 margins, A beats B, B beats C, and C beats A.
- **Why It Works:** Keeping policies separate lets each user group pick its own rules instead of forcing 1 impossible ranking.
- **Hard Limit:** `incentive_or_proxy_gap` (`emerging`) — no single ranked score can represent cyclic group preferences.
- **Disproof Test:** When every user agrees on 1 single axis, such as faster replies, 1 shared ranking works cleanly.
- **Evidence Pin:** `stanford-cs329h-human-preferences-concepts-research` · `sha256: 94fa69ebdf25a58ce0133599e8fad220c76bead4d450cc241dc41a4b44dec944`

*Visual Cue: 2.5D Isometric Cutaway — Three User Groups Forming a Cyclic Preference Loop vs. Explicit Policy-Scoped Switches.*

<!-- Speaker Notes: Even when every individual user is completely logical, majority votes across three or more options can cycle forever. Collapsing distinct needs into one average score produces a bland middle answer that loses to focused options. -->

---

# 3. Proving What Actually Drives an Output
## Superposition, Sparse Autoencoders & Causal Activation Patching

- **Problem:** Spotting a pattern inside a model's numbers does not prove that pattern caused the final answer.
- **What Changes:** Unmix packed internal signals with sparse encoders, then swap internal values between clean and altered runs.
- **Concrete Math:** Suppose a passive probe reads an internal signal with 95% accuracy on a task. When an auditor swaps that signal between runs and the final answer flips only 2% of the time, the signal is a passive bystander.
- **Why It Works:** Swapping internal values tests direct cause and effect, exposing bystander signals that passive probes miss.
- **Hard Limit:** `information` (`emerging`) — passive correlations cannot tell active causes apart from harmless side signals.
- **Disproof Test:** If turning off a top feature leaves the answer unchanged because a backup circuit fires, that feature is not sufficient alone.
- **Evidence Pin:** `ai-safety-mechanistic-interp-concepts-research` · `sha256: 0bebfa68c7ba036ae2dd29e0987651b5322ef051a9eb1c004cc3bf4b0865de59`

*Visual Cue: 2.5D Isometric Cutaway — Tangled Internal Signal Block Unmixed Into Sparse Wires With a Live Swap Switch.*

<!-- Speaker Notes: Passive probes routinely hit ninety-five percent accuracy on internal signals that do nothing at all. To know what really drives a decision, auditors must unpack overlapping signals and intervene directly by swapping values between two runs. -->

---

# 4. Hard Software Locks Outside the Model
## Defense-in-Depth Capability Locks & Adversarial Elicitation Evals

- **Problem:** Polite text rules inside a prompt fail whenever untrusted external text tricks the model into ignoring them.
- **What Changes:** Place deterministic permission locks and private red-team stress tests outside the language model.
- **Concrete Math:** Suppose a prompt rule blocks 99% of attacks, leaving a 1% bypass rate. Across 1,000 untrusted web pages, 10 attacks still succeed. Adding a hard external permission lock drops unauthorized database writes to 0 out of 1,000.
- **Why It Works:** Because instructions and untrusted data share 1 input stream, only hard external tool locks block forbidden actions.
- **Hard Limit:** `boundary_constraint` (`bottlenecked`) — soft text refusals always leave a non-zero bypass surface.
- **Disproof Test:** If every safety layer runs on the exact same base model without hard tool locks, 1 trick bypasses every layer together.
- **Evidence Pin:** `ai-safety-mechanistic-interp-concepts-research` · `sha256: b2f259918b01633e02bc49e4df6abc3a7901a1c1774df3120be5df1a8a95fdb1`

*Visual Cue: 2.5D Isometric Cutaway — Shared Text Input Stream Hitting a Deterministic External Permission Gate Before Tool Execution.*

<!-- Speaker Notes: Never rely on a language model to police its own tool permissions. Instructions and untrusted web text enter through the exact same word stream. Real safety requires deterministic software locks outside the model that physically refuse unauthorized calls. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All 4 subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Unaudited Safety Guarantees:** Deterministic permission locks reduce blast radius, yet every deployment still requires live red-team testing.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `stanford-cs336-lm-from-scratch-concepts-research`
  - `stanford-cs329h-human-preferences-concepts-research`
  - `ai-safety-mechanistic-interp-concepts-research`

<!-- Speaker Notes: Always close by naming the boundary of the evidence. These four mechanisms are source-pinned and validated for clarity, while final human approval and live deployment audits remain required before claiming production safety. Thank you. -->
