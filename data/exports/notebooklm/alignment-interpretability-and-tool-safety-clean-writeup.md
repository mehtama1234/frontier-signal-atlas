# Why Hard Tool Locks Beat Reading a Model's Mind for Safety — Clean Companion Writeup

> **Domain:** `frontier-signal-atlas` · **Fundamental Limit:** `boundary_constraint` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** Why is locking a tool permission safer than trying to read an AI model's hidden thoughts?

Reading hidden patterns inside a model is like watching a smoke alarm: useful for spotting weird behavior, yet still prone to false alarms and misses. A hard permission lock acts like a physical key that blocks unauthorized actions every single time. Combining hard locks with calibrated alarms protects real systems without blocking normal work.

## 2. 5-Rung Why-Ladder
1. **What changed:** Defense-in-depth agent stacks enforce deterministic least-privilege tool locks at the execution boundary while using causal activation monitors only as secondary alerts.
2. **Why it helps:** Execution locks enforce zero unauthorized tool calls regardless of prompt tricks, while causal monitors flag suspicious internal shifts without sole authority to break permissions.
3. **Why that matters:** It enforces the boundary_constraint limit at the tool interface instead of gambling on probabilistic mind-reading.
4. **Simple picture:** A bank does not replace steel vault doors with a polygraph at the lobby desk; it keeps the steel lock and uses cameras to spot suspicious behavior early.
5. **What would disprove it:** If an activation probe alone blocks 100% of adversarial prompt injections with under 5% benign false refusals across unseen attacks, hard tool locks would be redundant.

## 3. Analogy & Where It Breaks
- **Familiar example:** Using a dedicated read-only database password for a reporting script instead of asking the script politely not to delete tables.
- **Where it breaks:** Database permissions cannot judge subtle semantic misuse inside allowed read queries, where monitoring probes still add value.

## 4. Active-Recall Transfer Check
- **Scenario:** A company gives its support bot admin refund keys and relies on a prompt-injection detector model to stop fraudulent refunds.
- **Question:** *Why will attackers eventually steal funds, and what boundary change stops them?*
- **Strong answer:** Explains that probabilistic detectors have non-zero bypass rates under adversarial inputs, and recommends enforcing hard refund caps and signed approval locks outside the model.
- **Common misconception:** Assumes a 95% accurate detector is safe enough to guard unlimited financial keys.
