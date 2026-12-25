# Inference-Aware Overtraining & Test-Time Scaling Laws (Beyond Chinchilla / T2)

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Maturity**: `inflecting` · **Fundamental Limit**: `boundary_constraint`

## Provenance

- **Trend ID**: `trend:inference-aware-and-test-time-scaling-laws`
- **Theme**: `test_time_compute_and_self_improvement`
- **Primary Anchor Source**: `berkeley-ee290-scalable-ai-concepts-research/raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md` (`sha256: 146c76d0fdd8d5ba...`, `selected_sections_read`)

## Three-Lens Triangulation (Academia · Industrial Lab · Industry)

- **Academia Signal**: Berkeley EE290 (L1, L8, L18) and Sardana et al. (arXiv:2401.00448) show Chinchilla's 20-word pieces-per-parameter rule tunes training loss alone, whereas 47 validation runs confirm quality keeps climbing up to 10,000 word pieces per parameter.
- **Industrial Lab Signal**: T2 Scaling Laws (arXiv:2604.01411v1, Apr 2026) jointly tune model size N, word pieces D, and repeated test-time samples k across >100 models, finding smaller overtrained models beat Chinchilla-optimal models across all 8 tested tasks.
- **Industry Deployment Signal**: Serving teams running ~1B+ inference requests or multi-sample coding/reasoning loops pay serving math operations thousands of times per weight, making smaller overtrained models far cheaper over the full deployment lifecycle.
- **Gap Diagnosis**: Labs still quote training-only Chinchilla ratios when sizing new model families, causing teams to ship oversized models whose test-time sampling cost blows past serving budgets.

## 5-Rung Why-Ladder

1. **What changed**: Scaling-law optimization moved from minimizing pretraining loss at fixed training math operations (D = 20N) to jointly minimizing total lifecycle error across model size N, pretraining word pieces D, and repeated test-time samples k.
2. **Why it helps**: Packing more training experience into a smaller model shrinks the per-word piece cost of every future inference pass and allows more test-time tries within the same fixed serving compute budget.
3. **Why that matters** (`boundary_constraint`): Every real deployment faces a hard combined compute budget across training and serving, so over-sizing weights starves repeated test-time search.
4. **Simple picture**: Hiring a compact, deeply practiced sprinter who can run ten fast heats on race day instead of a giant heavy runner who burns the entire travel budget getting to the stadium.
5. **Disproof test**: If total inference demand is tiny (fewer than a few million word pieces served) or repeated sampling k=1 is fixed with zero search, Chinchilla's 20N training-optimal sizing remains cheaper than heavy overtraining.

## MML 3-Layer Plain-Language Brief

### Layer 1 — Everyday Words First

**Everyday words**: `budget`, `study`, `size`, `tries`, `cost`

**Question & purpose**: Why does a smaller model trained much longer beat a bigger model when you pay to run it millions of times?

**Plain answer**: Training once is only half the bill. Every time a model answers a user or takes extra tries to check its work, you pay its running cost again. Keeping the size smaller and giving it far more study time cuts the cost per answer so your total budget buys more tries.

**What flips the answer**: If you only run a model a handful of times after training, a bigger size trained briefly still wins.

### Layer 2 — Familiar Analogy & Transfer

**Familiar situation**: Printing a pocket field guide versus a ten-volume encyclopedia: spending extra months editing the pocket guide costs more upfront, but carrying and consulting it on a thousand hikes saves weight and time every single trip.

**What the analogy does not preserve**: A printed pocket guide hits a fixed page cap, whereas neural models also face diminishing returns when naive low-word piece scaling laws are extrapolated past 10,000 word pieces per parameter.

**Transfer puzzle**: A team has a fixed combined budget for training and serving 2 billion agent reasoning traces. Should they train a 70B model at 20 word pieces per parameter or an 8B model trained on 15 trillion word pieces with k=16 test-time tries?

- **Strong**: Chooses the overtrained 8B model because 2B serving traces dominate lifecycle FLOPs and smaller weights allow k=16 test-time search within the fixed budget.
- **Partial**: Picks the 8B model for cheaper serving without linking smaller per-sample cost to higher pass@k test-time coverage.
- **Misconception**: Picks the 70B Chinchilla-optimal model assuming lowest pretraining validation loss guarantees lowest total system cost.

### Layer 3 — Precise Terms, Course Anchors & Scope Limits

| Term | Plain Anchor | Technical Role |
| --- | --- | --- |
| `Chinchilla Compute-Optimal Ratio (D = 20N)` | balancing model size and study word pieces only for a single training run | Baseline training-only optimum that ignores post-training serving FLOPs. |
| `T2 Joint Scaling (N, D, k)` | picking size, study length, and test-time tries together under one total budget | Extends inference-aware overtraining to test-time pass@k search. |

**Course-Repo Anchors**:
- `berkeley-ee290-scalable-ai-concepts-research` — `raw-material/frontier-sources/03-beyond-chinchilla-t2-scaling.md`: Pins Sardana et al. 10,000 word pieces/param validation runs and T2 Scaling (arXiv:2604.01411v1).

**Scope limits**: Grounded in Berkeley EE290 Frontier Source 03 (selected_sections_read); extreme overtraining (>10,000 word pieces/param) saturates faster than naive power-law extrapolation predicts.
