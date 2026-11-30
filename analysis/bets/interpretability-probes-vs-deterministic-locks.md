# Hybrid Causal-Patching Monitors + Deterministic Capability Sandboxes for Tool-Using Agents

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `information` × `boundary_constraint`

**Hypothesis**: Pairing causal-validated internal anomaly monitors (for early warning on subtle deception or sycophancy) with deterministic least-privilege tool locks reduces unauthorized agent actions to 0% while cutting false-positive refusals by >35% compared to prompt-only refusal guards.

**Why this is white space**: Interpretability teams often treat SAE dashboards as standalone safety solutions while security teams ignore internal model signals entirely; combining causal internal alerts with hard external execution locks bridges both limits.

**Course mechanisms bounding the bet**:
- `ai-safety-mechanistic-interp-concepts-research` — **Causal activation patching vs. observational probe fallacy & single-stream prompt injection**: Observational probes can fire on passive bystanders, and soft text guards always retain a non-zero adversarial bypass rate without external deterministic locks.
- `stanford-cs329h-human-preferences-concepts-research` — **Goodhart reward overoptimization under KL drift**: Optimizing purely against learned preference proxies increases sycophancy unless grounded in verifiable checks and hard boundaries.

**2-Week Falsifiable Prototype**: Run 50 indirect prompt-injection and deceptive-tool-use scenarios on a sandboxed finance/email agent comparing (A) refusal-tuned prompt guard alone vs. (B) deterministic least-privilege tool policy + causal-patched monitor alert; measure unauthorized tool calls and benign task completion rate.

**Kill Criteria (Disproof Test)**: Kill the internal-monitor half if false-alarm rate exceeds 10% on benign prompts or adds >50 ms p99 overhead without catching failures missed by deterministic tool locks.
