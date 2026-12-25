# Production AI Assurance: Feature Parity, Sliced Evals & Exploration Loops

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `feedback_or_delay`

## Provenance

- **Trend ID**: `trend:production-ai-assurance-skew-and-closed-loops`
- **Theme**: `distributed_consensus_parallel_silicon_and_production_ai`
- **Primary Anchor Source**: `cmu-mlip-ai-engineering-concepts-research/analysis/why-ladder/training-serving-skew.json` (`sha256: a5030de55604d54d...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: CMU MLiP (Spring 2026) demonstrates that silent training-serving skew, majority-masked subgroup failures, and closed feedback loops break deployed models with zero software crashes—requiring system-level deterministic guardrails and bounded exploration.
- **Industrial Lab Signal**: AI-engineering and eval-ops teams pair unified feature pipelines with sliced canary gates, shadow replay parity checks, and cascaded model routing (fast cheap model + heavy fallback).
- **Industry Deployment Signal**: Organizations launching ML and LLM features still over-invest in offline leaderboard tuning while under-investing in logged-feature parity, p99 latency budgets, and post-launch drift telemetry.
- **Gap Diagnosis**: Offline test sets are frozen snapshots with zero software-pipeline skew and zero closed-loop censoring; production systems fail silently whenever feature code diverges or the model stops exploring rejected options.

## 5-Rung Why-Ladder

1. **What changed**: Production AI engineering enforces shared training/serving transforms, sliced subgroup release gates, deterministic output guardrails, and bounded randomized exploration holdouts.
2. **Why it helps**: Shared transforms eliminate silent unit/null skew, sliced evals expose minority-group failures hidden by global averages, and 5% exploration breaks closed-loop blindness.
3. **Why that matters** (`feedback_or_delay`): Probabilistic models never throw a syntax error when fed skewed units or drifted traffic; they emit confident wrong answers until system assurance catches them.
4. **Simple picture**: Checking that the cockpit altimeter and simulator altimeter both use feet, inspecting every bridge cable instead of average bolts, and keeping a small test window open to spot shifting currents.
5. **Disproof test**: Replaying live logged inputs through the offline training pipeline immediately catches feature skew if any transformed column disagrees.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `path`, `silent`, `slice`, `loop`, `guard`

**Question & purpose**: Why do models that score 95% in offline testing fail silently in live production without crashing once?

**Plain answer**: Separate offline and live data paths introduce silent unit mismatches that never trigger a crash. Global averages hide failing rare slices, and retraining only on past approvals creates a blind loop. Sharing one transform path, checking every critical slice, keeping a small exploration window, and wrapping outputs in hard guards keep live systems dependable.

**What flips the answer**: In a static offline batch job with one shared script and external ground-truth labels on every item, skew and closed-loop blindness do not arise.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A grocery chain stops stocking fresh fish after one rainy Monday and later concludes zero shoppers ever want fish, while its warehouse switches from kilograms to pounds without telling store managers.

**What the analogy does not preserve**: In regulated domains like healthcare or lending, randomized exploration holdouts carry real human impact and must be tightly bounded and audited.

**Transfer puzzle**: A deployed credit model has 96% offline accuracy, zero HTTP errors, and gets retrained monthly on approved loans. Six months later, defaults spike in one regional branch. Name three MLiP assurance checks that would have caught or prevented this.

- **Strong**: Names (1) logged-feature parity replay against training code for skew, (2) sliced regional/subgroup evaluation & drift telemetry, and (3) bounded exploration / external audits to break closed-loop censoring on rejected applicants.
- **Partial**: Suggests retraining more often or monitoring global default rate without sliced evals, parity checks, or censored-feedback fixes.
- **Misconception**: Assumes zero server errors and monthly retraining automatically maintain production accuracy.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Training-serving skew` | Silent feature mismatch between offline training scripts and live serving pipelines | Cuts live accuracy with zero runtime exceptions. |
| `Sliced evaluation & censored loops` | Checking rare subgroups separately and keeping a small exploration slice open | Prevents majority-masked failures and self-reinforcing blind spots. |

**Course-Repo Anchors**:
- `cmu-mlip-ai-engineering-concepts-research` — `analysis/why-ladder/training-serving-skew.json`: Pins CMU MLiP silent unit-skew lab (100% -> 50.5% accuracy with 0 crashes).
- `cmu-mlip-ai-engineering-concepts-research` — `analysis/why-ladder/sliced-evaluation-and-fairness.json`: Pins 95.5% global vs 30% minority-slice lab.

**Scope limits**: Grounded in CMU MLiP Spring 2026; exploration rates in high-stakes domains must balance learning value against safety/ethical bounds.
