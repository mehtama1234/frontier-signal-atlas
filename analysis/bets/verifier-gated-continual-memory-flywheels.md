# Settlement-Gated Episodic Memory & Synthetic Data Flywheel for Production Agents

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `sample_support` × `incentive_or_proxy_gap`

**Hypothesis**: Applying a Settlement-style independent validation gate before promoting any agent-generated memory or synthetic trace into shared repo/training stores prevents multi-generation collapse and memory poisoning while sustaining >15% task-accuracy gains.

**Why this is white space**: Current agent memory frameworks auto-append unverified summaries after every session, repeating the exact self-generated feedback collapse proved in KAUST's Oct 2026 TTT study (arXiv:2610.05076).

**Course mechanisms bounding the bet**:
- `frontier-signal-atlas` — **KAUST arXiv:2610.05076 Settlement rule (3.01 -> <=0.07 nats) & Shumailov Nature 2024 model collapse**: Retaining self-generated updates without independent real-data validation systematically degrades held-out accuracy.
- `stanford-cs146s-modern-software-dev-concepts-research` — **Switchyard stale AGENTS.md conflict**: Unpruned stale rules in shared agent memory actively sabotage future sessions.

**2-Week Falsifiable Prototype**: Run a 50-task coding agent benchmark across 5 sequential epochs comparing (A) unconstrained auto-memory append vs. (B) Settlement-gated memory promotion tested against a held-out 10-task regression suite; track accuracy drift and stale-rule count.

**Kill Criteria (Disproof Test)**: Kill the bet if running the held-out Settlement check costs more compute than the accuracy gain it preserves or fails to beat a static human-authored AGENTS.md.
