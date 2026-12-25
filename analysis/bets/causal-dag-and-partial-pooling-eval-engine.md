# Causal-DAG + Hierarchical Partial-Pooling Evaluation Engine for Noisy Small-Slice Benchmarks

> **Review Gate**: `review_status: draft_awaiting_meaning_review` · `claims_allowed: false` · **Colliding Limits**: `sample_support` × `information`

**Hypothesis**: Replacing raw subgroup averages and ad-hoc covariate controls in AI evaluation suites with hierarchical partial pooling plus explicit DAG collider checks cuts false model-release rollbacks by >50% on small high-stakes slices.

**Why this is white space**: MLOps dashboards report raw percentages on 10-example slices and let analysts filter on post-treatment logs (colliders), importing classic statistical fallacies directly into automated CI/CD model promotion.

**Course mechanisms bounding the bet**:
- `statistical-rethinking-2026-concepts-research` — **Collider bias & hierarchical partial pooling MSE reduction**: Conditioning on downstream outcomes invents spurious links, while unpooled small-group estimates suffer extreme variance.
- `david-mackay-information-theory-concepts-research` — **Marginal-evidence Occam's razor**: Judging models by peak in-sample score without integrating parameter uncertainty systematically crowns sample-memorizing models.

**2-Week Falsifiable Prototype**: Replay 12 months of sliced model-eval runs (mix of 5-item rare slices and 1,000-item majority slices) comparing raw slice gating vs. hierarchical partially-pooled credible intervals + DAG collider linting; measure false promotion and false rollback rates.

**Kill Criteria (Disproof Test)**: Kill if hierarchical pooling masks a genuine >15% regression on a truly non-exchangeable outlier subgroup longer than 1 release cycle.
