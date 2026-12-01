# Why Hard Tool Locks Beat Reading a Model's Mind for Safety

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** lock, alarm, key, mind, guard

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why is locking a tool permission safer than trying to read an AI model's hidden thoughts?

Reading hidden patterns inside a model is like watching a smoke alarm: useful for spotting weird behavior, yet still prone to false alarms and misses. A hard permission lock acts like a physical key that blocks unauthorized actions every single time. Combining hard locks with calibrated alarms protects real systems without blocking normal work.

## 5-Rung Why-Ladder (Fundamental Limit: `boundary_constraint`)
1. **What changed:** Defense-in-depth agent stacks enforce deterministic least-privilege tool locks at the execution boundary while using causal activation monitors only as secondary alerts.
2. **Why it helps:** Execution locks enforce zero unauthorized tool calls regardless of prompt tricks, while causal monitors flag suspicious internal shifts without sole authority to break permissions.
3. **Why that matters:** It enforces the boundary_constraint limit at the tool interface instead of gambling on probabilistic mind-reading.
4. **Simple picture:** A bank does not replace steel vault doors with a polygraph at the lobby desk; it keeps the steel lock and uses cameras to spot suspicious behavior early.
5. **What would disprove it:** If an activation probe alone blocks 100% of adversarial prompt injections with under 5% benign false refusals across unseen attacks, hard tool locks would be redundant.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Using a dedicated read-only database password for a reporting script instead of asking the script politely not to delete tables.
- **Where the analogy breaks:** Database permissions cannot judge subtle semantic misuse inside allowed read queries, where monitoring probes still add value.
- **Boundary / counterexample:** Least-privilege locks prevent unauthorized actions, but cannot decide which of two conflicting human preferences an allowed answer should favor.
- **Transfer puzzle:** A company gives its support bot admin refund keys and relies on a prompt-injection detector model to stop fraudulent refunds. *Why will attackers eventually steal funds, and what boundary change stops them?*
  - *Strong answer:* Explains that probabilistic detectors have non-zero bypass rates under adversarial inputs, and recommends enforcing hard refund caps and signed approval locks outside the model.
  - *Common misconception:* Assumes a 95% accurate detector is safe enough to guard unlimited financial keys.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Least-Privilege Tool Sandbox** (Giving an agent only the exact key it needs and nothing more.), **Superposition & Sparse Autoencoders (SAEs)** (Untangling overlapping thoughts packed into the same neural wires.), **Causal Patching** (Swapping one internal wire at a time to test whether it truly causes an output.)
- **Source:** `research/deep-surveys/alignment-interpretability-and-tool-safety.md` (SHA-256: `6cde99c799e15f48…`)
- **What proof does not establish:** Our zero-GPU benchmark returned WATCH (11% benign false refusal vs. 10% threshold), showing that probe calibration remains an open engineering gap.
