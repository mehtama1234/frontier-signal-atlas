# Why Faster Code Generation Stalls Without Hard Checks and Authority Maps

> **Status:** `draft_awaiting_meaning_review` · `claims_allowed: false` · **Everyday words:** draft, gate, map, cage, proof

## Layer 1 — Everyday Puzzle & Plain Answer
**Puzzle:** Why does generating code ten times faster still leave engineering teams stuck waiting to ship safely?

Writing a fast draft is cheap, while proving that the draft does not break hidden rules is hard. Without a clear map of what can change and a locked cage that tests every rule, humans become the bottleneck reading endless diffs. Moving checks into automatic gates restores safe speed.

## 5-Rung Why-Ladder (Fundamental Limit: `boundary_constraint`)
1. **What changed:** Modern coding-agent pipelines add machine-checked authority maps, isolated replay cages, and formal property checks before a human ever inspects a patch.
2. **Why it helps:** Automatic boundary checks reject illegal state transitions and unauthorized edits in seconds, shrinking the diff surface a human must understand.
3. **Why that matters:** It enforces the boundary_constraint limit directly in code instead of relying on tired human reviewers to spot subtle violations by eye.
4. **Simple picture:** A bridge builder does not let inspectors eyeball ten times more blueprints; they run load equations and reject any span that fails the weight rule before review.
5. **What would disprove it:** If adding authority maps and property checks fails to cut escaped defects by at least 20% or takes more time to maintain than it saves in review, the gate design fails.

## Layer 2 — Familiar Example, Break Point & Transfer Check
- **Familiar situation:** Airport baggage scanners automatically flag prohibited items so human officers only open flagged bags instead of hand-searching every suitcase.
- **Where the analogy breaks:** Baggage rules are relatively static, whereas software invariants evolve as product requirements change.
- **Boundary / counterexample:** Automated gates only catch rules that have been specified; unstated product intent still requires human design review.
- **Transfer puzzle:** A legal team uses software to draft 500 supplier contracts per day instead of 20, but senior counsel must still manually verify liability caps on every page. *Where is the true bottleneck, and what boundary tool removes it?*
  - *Strong answer:* Identifies verification of liability caps as the binding boundary bottleneck and recommends structured clause templates with automated rule checks before counsel review.
  - *Common misconception:* Assumes hiring faster drafting tools will clear the contract backlog.

## Layer 3 — Technical Names & Provenance
- **Technical names:** **Authority Map** (A declared permission boundary stating which components a patch may modify.), **Vericoding / Property Oracle** (An automated proof or property check that verifies invariants across many inputs.), **MicroVM Replay Cage** (A disposable isolated sandbox that replays production failures safely.)
- **Source:** `research/deep-surveys/ai-native-software-factories-and-vericoding.md` (SHA-256: `9c05add4f6ce3e65…`)
- **What proof does not establish:** Simulated PR review metrics in local benchmarks do not guarantee identical authoring effort across every legacy language ecosystem.
