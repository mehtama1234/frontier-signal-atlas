# Saved-Context-Aware Prefix-Sharing Tree Search Under Inference Memory Walls

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `waiting_or_movement` × `sample_support`

**Hypothesis**: Allocating test-time search branches to maximize shared saved-context prefixes and pruning correlated branches early yields higher problem coverage per byte moved from HBM than independent parallel rollouts.

**Why this is white space**: Test-time scaling papers measure compute in total word pieces generated, ignoring that long-context inference is memory-bandwidth bound; independent rollouts duplicate KV traffic while naive shared-prefix trees collapse diversity.

**Course mechanisms bounding the bet**:
- `stanford-course-concepts-research` — **Attention quadratic memory & saved-context movement wall**: Decode latency scales with bytes moved from high-bandwidth memory per step, not raw FLOPs.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — **Repeated sampling coverage vs. correlated errors**: Coverage grows only when branches explore distinct solution paths rather than repeating the same early mistake.

**2-Week Falsifiable Prototype**: Build a roofline + diversity simulator modeling HBM bytes moved vs. independent-branch pass@N and prefix-shared tree search across varying prompt lengths (4k to 64k word pieces) and branch-correlation levels.

**Kill Criteria (Disproof Test)**: Kill the bet if shared-prefix branching reduces branch diversity enough that coverage per gigabyte moved is no better than independent shorter rollouts.
