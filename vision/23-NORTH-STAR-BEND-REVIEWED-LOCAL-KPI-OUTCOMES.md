# North Star Bend 23 — Review local KPI rules and outcomes

## Why this bend

Bend 22 records measured latency for the local Fabric planner. That metric cannot substantiate a model or hardware claim, but it can support a private platform-operations KPI. This bend makes the metric-to-threshold mapping explicit, reviewable, tenant-scoped, and durable.

## Shipped slice

- An operator authors a `LocalKpiRule` v1.7.0 with a target median latency and breach threshold. The allowed metric and scope are fixed to Fabric candidate-enumeration latency in milliseconds.
- A different reviewer accepts or rejects the rule. Accepted rules cannot be edited; replacement requires a new rule and review.
- Evaluation verifies the tenant-local `LocalBenchmarkRun` contract digest, its five samples and summary statistics, and its link to an independently approved candidate. It rejects missing, mismatched, or tampered benchmark records.
- The median is classified as `on_track`, `watch`, or `breach`. An idempotent request key and unique tenant constraint prevent duplicate outcomes or request-key reuse for another rule/benchmark.
- `LocalKpiEvaluation` v1.7.0 pins the exact rule, independent rule review, benchmark digest, plan, candidate, metric, value, threshold, and result. It explicitly keeps model KPI and hardware evidence unknown and forbids execution, deployment, and claims.
- A different reviewer records whether the result is accepted for internal follow-up, needs revision, or is rejected. The Operations UI exposes rule authoring, review, evaluation, and outcome review.

## Acceptance map

| Check | Expected result |
|---|---|
| Rule uses an unrelated metric or reversed thresholds | Rejected at schema/input validation |
| Rule author reviews their own rule | Rejected |
| Rule is pending or rejected | Cannot evaluate a benchmark |
| Benchmark is unknown, cross-tenant, tampered, or linked to another candidate | Rejected before evaluation |
| Rule author performs evaluation | Rejected |
| Threshold evaluation is repeated with the same request key | Saved result is returned idempotently |
| Same request key targets another mapping or benchmark | Conflict |
| Outcome evaluator reviews their own result | Rejected |
| Other tenant lists or reviews private KPI records | Records remain hidden |
| Outcome contract | Versioned, digest-pinned, non-promoting, with model/hardware evidence unknown |

## Evidence limits

These private rules monitor local planner calculation latency only. Their outcomes are not entries in the public Atlas research watchlist and cannot change its status. The saved second-person review records a credential label; the local test environment does not prove real-world identity. Breaches await a human follow-up decision and do not automatically start execution or replan work.

## Next bend

Route an independently accepted follow-up proposal into a resumable, deterministic AgentOS DAG that rechecks its source outcome, rule, and benchmark digests at each gate. Any proposed planning change still requires a separate second-person plan approval.

## Outcome

Bend 24 implements the next step in [Human-gated AgentOS KPI follow-up proposal](24-NORTH-STAR-BEND-KPI-FOLLOWUP-PROPOSAL.md). Accepting a breach now creates one durable proposal; another reviewer can accept, revise, or reject it. No execution starts.
