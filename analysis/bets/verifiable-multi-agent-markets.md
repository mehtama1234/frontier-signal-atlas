# Incentive-Compatible Verifier Markets for Multi-Agent Tool & Compute Routing

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `incentive_or_proxy_gap` × `feedback_or_delay`

**Hypothesis**: Pairing verifiable execution receipts with repeated-game reputation and Vickrey-style pricing reduces proxy gaming in multi-agent task markets more effectively than static reward models alone.

**Why this is white space**: RLVR teams treat verifiers as single-agent oracles, while mechanism-design teams assume static bidder utilities; when autonomous agents both bid for compute and generate outputs checked by imperfect verifiers, strategic gaming compounds across rounds.

**Course mechanisms bounding the bet**:
- `mit-game-theory-concepts-research` — **Second-price truthfulness & Folk Theorem patience threshold**: Truthful reporting requires private-value quasi-linear rules; repeated cooperation fails whenever agents can reset identities faster than punishment arrives.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — **Verifier selection gap**: Any proxy score with non-zero false-positive rate degrades under aggressive best-of-N optimization.

**2-Week Falsifiable Prototype**: Simulate 8 heterogeneous solver agents bidding for verification budget on a deterministic code/math benchmark with an imperfect fast checker plus a costly exact audit; compare flat pricing vs. second-price audit-backed scoring over 500 rounds.

**Kill Criteria (Disproof Test)**: Kill the bet if audit-backed pricing fails to lower verifier false-positive selection rates relative to unpriced best-of-N at equal total compute cost.
