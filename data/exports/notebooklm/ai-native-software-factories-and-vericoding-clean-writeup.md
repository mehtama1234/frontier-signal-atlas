# Why Faster Code Generation Stalls Without Hard Checks and Authority Maps — Clean Companion Writeup

> **Domain:** `frontier-signal-atlas` · **Fundamental Limit:** `boundary_constraint` · **Status:** `draft_awaiting_meaning_review`

## 1. Plain-Language Takeaway
**Puzzle:** Why does generating code ten times faster still leave engineering teams stuck waiting to ship safely?

Writing a fast draft is cheap, while proving that the draft does not break hidden rules is hard. Without a clear map of what can change and a locked cage that tests every rule, humans become the bottleneck reading endless diffs. Moving checks into automatic gates restores safe speed.

## 2. 5-Rung Why-Ladder
1. **What changed:** Modern coding-agent pipelines add machine-checked authority maps, isolated replay cages, and formal property checks before a human ever inspects a patch.
2. **Why it helps:** Automatic boundary checks reject illegal state transitions and unauthorized edits in seconds, shrinking the diff surface a human must understand.
3. **Why that matters:** It enforces the boundary_constraint limit directly in code instead of relying on tired human reviewers to spot subtle violations by eye.
4. **Simple picture:** A bridge builder does not let inspectors eyeball ten times more blueprints; they run load equations and reject any span that fails the weight rule before review.
5. **What would disprove it:** If adding authority maps and property checks fails to cut escaped defects by at least 20% or takes more time to maintain than it saves in review, the gate design fails.

## 3. Analogy & Where It Breaks
- **Familiar example:** Airport baggage scanners automatically flag prohibited items so human officers only open flagged bags instead of hand-searching every suitcase.
- **Where it breaks:** Baggage rules are relatively static, whereas software invariants evolve as product requirements change.

## 4. Active-Recall Transfer Check
- **Scenario:** A legal team uses software to draft 500 supplier contracts per day instead of 20, but senior counsel must still manually verify liability caps on every page.
- **Question:** *Where is the true bottleneck, and what boundary tool removes it?*
- **Strong answer:** Identifies verification of liability caps as the binding boundary bottleneck and recommends structured clause templates with automated rule checks before counsel review.
- **Common misconception:** Assumes hiring faster drafting tools will clear the contract backlog.
