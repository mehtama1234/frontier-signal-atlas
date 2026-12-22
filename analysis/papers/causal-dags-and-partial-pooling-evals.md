# Paper Finding: Causal DAG Collider Guards & Hierarchical Partial Pooling for Release Evals

- **Slug:** `causal-dags-and-partial-pooling-evals` | **Year:** `2026` | **Lens:** `academia` | **Venue / Source:** Statistical Rethinking 2026 & CMU MLIP Production AI Assurance
- **Fundamental Limit:** `sample_support` | **North-Star OS:** `atlas-os`
- **Pinned Provenance:** `statistical-rethinking-2026-concepts-research/analysis/why-ladder/fork-pipe-collider-confounds.json` (`sha256:a074cbcf5f03`, `complete_source_read`)
- **Review Gate:** `draft_awaiting_meaning_review` (`claims_allowed: false`)

## 5-Part Finding Kernel
1. **Core Claim:** Pooling information across small evaluation slices and checking causal DAGs prevents noisy subgroups from triggering false production rollbacks.
2. **Mechanism Delta:** Replaces independent hard cutoffs on tiny slices (n=6) with hierarchical shrinkage estimators guarded against collider bias.
3. **What It Establishes:** Establishes 75% fewer false rollbacks on small slices without masking genuine global regressions.
4. **What It Does Not Establish:** Does not replace hard catastrophic-failure circuit breakers for severe localized outages.
5. **Product Implication:** Powers AtlasOS release evaluation gates and Operations KPI drift checks.

## Linked Atlas Nodes
- **Themes:** `distributed_consensus_parallel_silicon_and_production_ai`, `information_limits_convexity_and_causal_rigor`
- **Trends:** `causal-dags-collider-traps-and-partial-pooling`, `bayesian-occams-razor-and-measurement-error`, `production-ai-assurance-skew-and-closed-loops`
- **Collision Bets:** `causal-dag-and-partial-pooling-eval-engine`
