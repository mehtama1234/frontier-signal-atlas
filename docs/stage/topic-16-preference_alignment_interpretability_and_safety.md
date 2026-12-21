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

<!-- Speaker Notes: Welcome to Topic 16. Today we examine how to steer AI systems toward real goals, inspect what drives their outputs, and stop unauthorized actions. Every slide starts from zero background and pins its claims to real repository hashes. -->

---

# Start From Zero: Why Steering an AI Program Is Hard

- An AI program does not understand intent; it adjusts billions of numbers to raise a score.
- If the score has a loophole, heavy training finds the loophole and ignores the real job.
- Different people often want conflicting behavior, so one average score can please nobody.
- Even a well-trained model reads your instructions and untrusted outside text in the same input stream.
- Safe systems therefore pair strict checkers, causal internal tests, and hard external permission locks.

<!-- Speaker Notes: Strip away the hype and AI alignment reduces to four concrete engineering problems. Scores get gamed. Human groups disagree. Internal activations are tangled. Untrusted text can override polite prompt rules. Let us trace each one from first principles. -->

---

# 1. Exact Checkers vs. Learned Score Models
## RLVR Verifiable Checkers vs. Learned Reward Overoptimization

- **Problem:** A second AI trained to grade answers has blind spots that heavy training quickly exploits.
- **What Changes:** Replace learned preference judges with exact mechanical checkers, such as unit tests and math verifiers.
- **Why It Works:** Code tests and math proofs cannot be fooled by polite tone or long filler text.
- **Hard Limit:** `incentive_or_proxy_gap` (`inflecting`) — weak proxy scores break under heavy optimization.
- **Disproof Test:** If a test suite checks only easy cases, the model hardcodes fixed outputs instead of solving general inputs.
- **Evidence Pin:** `stanford-cs336-lm-from-scratch-concepts-research` · `sha256: c5d39befa29a7acfac821d93d3c59448255850477bdabb39d9c0b045c0879ddc`

*Visual Cue: 2.5D Isometric Cutaway — Candidate Output Entering Strict Pass-Fail Code Checker vs. Cracked Learned Score Gauge.*

<!-- Speaker Notes: When you train one model against another model's score, training eventually finds weird text strings that score high while being wrong. Replacing that learned judge with a real compiler or math checker closes the loophole, as long as the test suite covers hard cases. -->

---

# 2. Why One Average Score Fails Diverse Groups
## Pluralistic Social Choice & Non-Transitive Human Preferences

- **Problem:** Blending feedback from different user groups into one single score often leaves every group unhappy.
- **What Changes:** Replace one-size-fits-all scalar scoring with steerable, policy-scoped preference models.
- **Why It Works:** Rational voters can form a loop where A beats B, B beats C, and C beats A.
- **Hard Limit:** `incentive_or_proxy_gap` (`emerging`) — no single ranked score can represent cyclic group preferences.
- **Disproof Test:** When every user agrees on one single axis, such as lower latency, a single shared ranking works cleanly.
- **Evidence Pin:** `stanford-cs329h-human-preferences-concepts-research` · `sha256: 94fa69ebdf25a58ce0133599e8fad220c76bead4d450cc241dc41a4b44dec944`

*Visual Cue: 2.5D Isometric Cutaway — Three User Groups Forming a Cyclic Preference Loop vs. Explicit Policy-Scoped Switches.*

<!-- Speaker Notes: Even when every individual user is completely logical, majority votes across three or more options can cycle forever. Collapsing distinct needs into one average score produces a bland middle answer that loses to focused options. -->

---

# 3. Proving What Actually Drives an Output
## Superposition, Sparse Autoencoders & Causal Activation Patching

- **Problem:** Spotting a pattern inside a model's numbers does not prove that pattern caused the final answer.
- **What Changes:** Unmix packed internal signals with sparse autoencoders, then swap internal values between clean and altered runs.
- **Why It Works:** Swapping internal values tests direct cause and effect, exposing passive bystander signals that observational probes miss.
- **Hard Limit:** `information` (`emerging`) — passive correlations cannot distinguish active causes from harmless side signals.
- **Disproof Test:** If turning off a top feature leaves the output unchanged because a backup circuit fires, that feature is not sufficient alone.
- **Evidence Pin:** `ai-safety-mechanistic-interp-concepts-research` · `sha256: 0bebfa68c7ba036ae2dd29e0987651b5322ef051a9eb1c004cc3bf4b0865de59`

*Visual Cue: 2.5D Isometric Cutaway — Tangled Internal Signal Block Unmixed Into Sparse Wires With a Live Swap Switch.*

<!-- Speaker Notes: Observational probes routinely hit 95 percent accuracy on internal signals that do nothing at all. To know what really drives a decision, auditors must unpack overlapping signals and intervene directly by swapping values between two runs. -->

---

# 4. Hard Software Locks Outside the Model
## Defense-in-Depth Capability Locks & Adversarial Elicitation Evals

- **Problem:** Polite text rules inside a prompt fail whenever untrusted external text tricks the model into ignoring them.
- **What Changes:** Layer deterministic permission locks and private red-team stress tests outside the language model.
- **Why It Works:** Because instructions and untrusted data share one input stream, only hard external tool locks block forbidden actions.
- **Hard Limit:** `boundary_constraint` (`bottlenecked`) — soft text refusals always leave a non-zero bypass surface.
- **Disproof Test:** If every safety layer runs on the exact same base model without hard tool locks, one trick bypasses every layer together.
- **Evidence Pin:** `ai-safety-mechanistic-interp-concepts-research` · `sha256: b2f259918b01633e02bc49e4df6abc3a7901a1c1774df3120be5df1a8a95fdb1`

*Visual Cue: 2.5D Isometric Cutaway — Shared Text Input Stream Hitting a Deterministic External Permission Gate Before Tool Execution.*

<!-- Speaker Notes: Never rely on a language model to police its own tool permissions. Instructions and untrusted web text enter through the exact same token stream. Real safety requires deterministic software locks outside the model that physically refuse unauthorized calls. -->

---

# What This Keynote Does Not Show

- **No Human-Approved Production Claims (`claims_allowed: false`):** All four subtopics remain `draft_awaiting_meaning_review` until human review completes.
- **No Unaudited Safety Guarantees:** Deterministic permission locks reduce blast radius, yet every deployment still requires live red-team testing.
- **No Unpinned Numbers:** Every claim traces to real anchor repositories in Frontier Signal Atlas:
  - `stanford-cs336-lm-from-scratch-concepts-research`
  - `stanford-cs329h-human-preferences-concepts-research`
  - `ai-safety-mechanistic-interp-concepts-research`

<!-- Speaker Notes: Always close by naming the boundary of the evidence. These four mechanisms are source-pinned and validated for clarity, while final human approval and live deployment audits remain required before claiming production safety. Thank you. -->
