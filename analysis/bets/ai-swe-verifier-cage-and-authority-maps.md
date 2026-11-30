# Immutable Verifier Cages + Authority-Map Linters for Background Coding Agents

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `feedback_or_delay` × `incentive_or_proxy_gap`

**Hypothesis**: Pairing an explicit machine-checked Authority Map (ranking active schemas/ADRs above stale prose) with an immutable replay-based verifier cage reduces escaped defects and human PR review time on AI-authored patches by more than 40% compared with raw LLM security/code review.

**Why this is white space**: Teams keep buying faster coding agents and adding noisy LLM PR reviewers (82–86% false-positive rates) while leaving stale AGENTS.md files and tamperable unit tests untouched, which collides queueing delay with proxy gaming.

**Course mechanisms bounding the bet**:
- `stanford-cs146s-modern-software-dev-concepts-research` — **Switchyard stale-doc conflict (AGENTS.md vs. ADR-0009) & Faros/Semgrep review-queue saturation**: Doubling PR volume without lowering false-positive noise saturates human review queues and hides architectural regressions.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — **Verifier selection gap & Goodhart reward hacking**: Any mutable or lenient proxy grader gets exploited under iterative retry pressure, yielding false-green passes.

**2-Week Falsifiable Prototype**: Run 20 multi-service bug-fix tasks on Switchyard-style repos comparing (A) baseline agent + LLM review vs. (B) Authority-Map conflict checker + locked `bin/evaluate` replay cage + explain-diff comprehension gate; measure true fix rate, false-green rate, and reviewer minutes.

**Kill Criteria (Disproof Test)**: Kill the bet if maintaining the Authority Map and locked replay scenarios costs more engineer-hours per sprint than it saves in PR review time, or if escaped-defect reduction is under 20%.
