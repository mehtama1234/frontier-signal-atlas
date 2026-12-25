# Repeated Sampling & Test-Time Search Scaling

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `deploying` · **Fundamental Limit**: `sample_support`

## Provenance

- **Trend ID**: `trend:test-time-search-coverage`
- **Theme**: `test_time_compute_and_self_improvement`
- **Primary Anchor Source**: `stanford-cs329a-self-improving-ai-agents-concepts-research/analysis/deep/repeated_sampling_coverage.json` (`sha256: 3f9ca36123d64c86...`, `complete_source_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Academic test-time scaling studies separate coverage (pass@k, whether any of k independent samples solves the task) from selection accuracy (self-consistency voting or best-of-N), showing that repeated sampling can beat single greedy decoding without changing model weights.
- **Industrial Lab Signal**: AI labs allocate inference budgets across parallel sampled reasoning paths and majority voting or verifier-guided search, trading extra test-time word pieces for higher reach on hard math and coding problems.
- **Industry Deployment Signal**: Applied product teams deploy small or mid-sized models with multi-sample voting or pass@k retries in coding and math workflows, balancing latency and word piece cost against diminishing returns as the sampling curve flattens.
- **Gap Diagnosis**: Practitioners often treat extra test-time samples as an open-ended boost, but empirical runs (such as Qwen3-0.6B on 14 GSM8K problems jumping from 43% greedy to 57% at 6-8 votes and then flattening) show that voting hits a hard ceiling whenever coverage is zero or mistakes cluster on the same wrong answer.

## 5-Rung Why-Ladder

1. **What changed**: Instead of taking one greedy temperature-0 answer from a fixed model, the system draws multiple independent sampled reasoning chains at nonzero temperature and aggregates their final answers by majority vote or a selector.
2. **Why it helps**: A single greedy trace commits early to one reasoning path and cannot recover from an early slip, whereas independent noisy samples explore distinct chains so that scattered wrong answers cancel out while the recurring right answer wins the tally.
3. **Why that matters** (`sample_support`): It directly probes the sample_support limit of a fixed model: repeated tries surface correct answers that already sit in the model's reachable output space, but cannot manufacture solutions that have zero support across sampled paths.
4. **Simple picture**: Imagine asking eight students in separate rooms to solve a tricky word problem; each person might slip on a different arithmetic step, yet the correct final number repeats across rooms while the random slips scatter in different directions.
5. **Disproof test**: If majority-vote accuracy plateaus or drops as the sample count grows because the model consistently repeats the same systematic mistake across paths, then adding more samples without an external checker or model change will fail.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `attempts`, `vote`, `scatter`, `cluster`, `ceiling`

**Question & purpose**: Why can eight slightly messy attempts from the same model beat its single most careful try, and when do extra tries stop helping?

**Plain answer**: One careful try locks into a single chain of steps. If that chain slips early, the whole answer fails. Taking many independent attempts lets the model explore different paths. Wrong answers often scatter in many directions, while the right answer tends to cluster and repeat. A simple vote picks the most common result without retraining anything. Still, voting hits a hard ceiling whenever the right answer never shows up in the pile.

**What flips the answer**: Voting flips from helpful to harmful whenever the model makes the same confident mistake on most attempts, because extra tries only make the wrong answer win by a wider margin.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: A trivia team splits up so eight teammates each estimate a tricky date independently and compare notes; random memory slips cancel out while the true date shows up repeatedly.

**What the analogy does not preserve**: Human teammates draw from different life experiences and independent memories, whereas repeated samples from one language model share the exact same weights and blind spots, so shared misconceptions repeat together.

**Transfer puzzle**: An engineering team runs a small model 16 times on a tricky legacy-code refactor and picks the most common output patch. On simple syntax cleanups the vote helps, but on subtle concurrency bugs all 16 patches fail in the exact same way. Diagnose why more samples stopped helping.

- **Strong**: Distinguishes coverage from voting: on concurrency bugs the model either has zero coverage (never generates a safe patch) or clusters on one shared misconception, so voting amplifies the popular mistake rather than finding truth; recommends an external verifier or a stronger generator.
- **Partial**: Notes that the model is making the same mistake repeatedly on concurrency bugs, but does not separate reachable coverage from popularity-based selection.
- **Misconception**: Suggests raising the sample count from 16 to 128 or lowering temperature back to zero so the model is more careful.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `pass@k (coverage)` | Whether the right answer appears at least once in k attempts | Measures the upper-bound reach of a generator across k independent samples, independent of whether a selector can pick it. |
| `Self-consistency (majority voting)` | Counting candidate answers and keeping the most popular cluster | Training-free aggregation rule that selects the modal final answer across high-temperature reasoning traces. |
| `Best-of-N` | Picking the top-scored attempt from N tries | Test-time scaling pattern that pairs repeated sampling with an explicit scoring function or verifier. |

**Course-Repo Anchors**:
- `stanford-cs329a-self-improving-ai-agents-concepts-research` — `analysis/deep/repeated_sampling_coverage.json`: Documents the Qwen3-0.6B 14-problem GSM8K run (greedy 6/14 = 43%, single random sample avg 39%, majority vote of 8 = 8/14 = 57%, plateauing from 6 to 8 paths) and separates pass@k coverage from voting selection.

**Scope limits**: Empirical figures (43% greedy, 39% single sample, 57% majority-of-8 plateauing after 6 paths) are specific to the 14-problem GSM8K run on Qwen3-0.6B at temperature 0.9 documented in the anchor file and are not universal scaling constants.
