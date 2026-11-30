# Zero-False-Positive Vericoding Oracles (Verus/Dafny/Property Checks) for High-Risk Agent Diffs

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `boundary_constraint` × `incentive_or_proxy_gap`

**Hypothesis**: Targeted formal/property-based oracles on critical invariants (auth, billing, state machines) eliminate the 82–86% false-positive alert fatigue of LLM security reviewers while giving coding agents an un-gameable RLVR/retry signal.

**Why this is white space**: Most teams treat formal verification as all-or-nothing whole-program proofs and default to noisy LLM PR reviewers; partial invariant proofs on 5% of critical modules capture most production blast radius at practical spec cost.

**Course mechanisms bounding the bet**:
- `stanford-cs146s-modern-software-dev-concepts-research` — **Semgrep 82–86% AI false-positive floor & Vericoding 82% Dafny / 44% Verus synthesis rates**: LLM reviewers saturate human attention with false alarms, whereas auto-active SMT verifiers reject invalid proofs with zero false positives.
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — **Verifier selection gap under noisy proxies**: Repeated sampling only scales monotonically when the verifier's false-positive rate approaches zero.

**2-Week Falsifiable Prototype**: Take Switchyard's webhook retry/idempotency state machine, encode 4 core invariants in Dafny or property-based tests (Hypothesis/Verus), and compare agent repair convergence and reviewer time against a baseline LLM PR reviewer.

**Kill Criteria (Disproof Test)**: Kill the bet if authoring and maintaining the 4 formal invariants takes longer than 3 engineer-days per module or if off-the-shelf agents cannot discharge >60% of proof obligations automatically.
