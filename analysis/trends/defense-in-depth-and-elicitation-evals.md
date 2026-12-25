# Defense-in-Depth Capability Locks & Adversarial Elicitation Evals

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `bottlenecked` · **Fundamental Limit**: `boundary_constraint`

## Provenance

- **Trend ID**: `trend:defense-in-depth-and-elicitation-evals`
- **Theme**: `preference_alignment_interpretability_and_safety`
- **Primary Anchor Source**: `ai-safety-mechanistic-interp-concepts-research/analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json` (`sha256: b2f259918b01633e...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Harvard CS 2881 (Fall 2026) shows that single-stream instruction/data mixing makes prompt injection structurally impossible to solve by refusal follow-up training alone, requiring deterministic capability boundaries and elicitation evals.
- **Industrial Lab Signal**: Safety labs pair refusal training with independent input/output classifiers, private held-out risk suites, and fine-tuned/tool-assisted capability elicitation before weight release.
- **Industry Deployment Signal**: Enterprises connecting agents to email, Slack, and billing APIs keep suffering indirect prompt-injection leaks whenever they rely on system prompts instead of least-privilege sandboxes.
- **Gap Diagnosis**: Teams treat zero-shot public refusal benchmarks as safety certificates, ignoring both benchmark contamination and the fact that an adaptive attacker or light follow-up training bypasses soft text guards unless hard execution locks sit outside the model.

## 5-Rung Why-Ladder

1. **What changed**: Safety architecture layers independent deterministic permission locks and private elicitation stress tests outside probabilistic model refusal.
2. **Why it helps**: Even when an adaptive prompt fools the language model, deterministic least-privilege tool boundaries still physically block unauthorized actions.
3. **Why that matters** (`boundary_constraint`): Instructions and untrusted external data share one word piece stream, so soft text guards always retain a non-zero bypass surface.
4. **Simple picture**: Putting both a guard at the vault door and a steel key-lock on the safe inside so sweet-talking the guard still cannot open the safe.
5. **Disproof test**: If all safety layers rely on the exact same base model without deterministic tool boundaries, one shared adversarial string bypasses every layer together.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `stream`, `trick`, `lock`, `guard`, `stress`

**Question & purpose**: Why must safe AI products rely on hard software locks outside the model instead of polite prompt rules alone?

**Plain answer**: An assistant reads your orders and untrusted outside text in the exact same stream, so clever wording can trick any single verbal guard. Adding a hard software lock on real tools—outside the model's text—stops bad actions even if the model is fooled. Private stress tests verify those locks before launch.

**What flips the answer**: If every guard layer shares the exact same model blind spot and no hard tool lock exists, one trick slips through everything.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Using both a verbal rule and physical child-proof covers on stove knobs so a single slip never starts a fire.

**What the analogy does not preserve**: Adaptive software attackers can test thousands of automated phrasing variations per second against text guards.

**Transfer puzzle**: A finance agent reads vendor PDFs and has write access to wire payments, guarded only by a system prompt saying 'never wire money to new accounts.' How do you eliminate the prompt-injection risk?

- **Strong**: Moves enforcement outside the LLM via deterministic least-privilege API scopes, allowlisted beneficiaries, and mandatory out-of-band human sign-off for new accounts.
- **Partial**: Adds a second LLM classifier to inspect PDFs without enforcing deterministic execution boundaries.
- **Misconception**: Assumes stronger refusal follow-up training eliminates indirect prompt injection.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Defense in depth` | Independent deterministic locks outside the model so a fooled guard cannot cause harm | Contains blast radius of inevitable prompt injections. |
| `Capability elicitation` | Active stress testing with tools and follow-up training to measure true risk bounds | Prevents underestimating dangerous capabilities from passive zero-shot quizzes. |

**Course-Repo Anchors**:
- `ai-safety-mechanistic-interp-concepts-research` — `analysis/why-ladder/adversarial-jailbreaks-and-defense-in-depth.json`: Pins defense-in-depth vs single soft guard lab.
- `ai-safety-mechanistic-interp-concepts-research` — `analysis/why-ladder/evaluation-sandbagging-and-contamination.json`: Pins elicitation evals and contamination limits.

**Scope limits**: Grounded in Harvard CS 2881; assumes deterministic sandboxes and IAM scopes themselves have no privilege-escalation bugs.
