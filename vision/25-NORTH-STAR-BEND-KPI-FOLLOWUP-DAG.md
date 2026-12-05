# North Star Bend 25 — Resumable AgentOS KPI follow-up work plan

## Why this bend

Bend 24 made a reviewed local KPI breach actionable as a durable proposal, but accepting that proposal still stopped before AgentOS. This bend carries that reviewed intent into a resumable deterministic DAG. The DAG rechecks the proposal and every source digest before it reaches a second-person human gate, then records exactly what that gate approved.

## Shipped slice

- An independently accepted follow-up proposal can start one deterministic, tenant-scoped `local-kpi-followup` AgentOS DAG. Retries resolve to the same run; cross-tenant starts are denied.
- The DAG pins the proposal and verifies the accepted outcome, KPI rule, benchmark, and their digest links before producing an `AgentLocalKpiFollowupWorkPlan` v1.9.0.
- The work plan remains a bounded proposal to repeat the five-sample local planner-latency measurement and compare it against the pinned breach. It does not perform that measurement, authorize a provider call, or change an Atlas claim.
- A distinct second person must approve the persisted plan at an explicit human gate. Before approval, the system rechecks the source records and their digests; the starter and relevant source authors/reviewers cannot approve their own work.
- Approval persists an append-only `AgentLocalKpiFollowupPlanReview` v1.9.0 and completes this plan-preparation DAG. It authorizes no KPI evaluation, simulation, deployment, public claim, hardware measurement, or external write.
- Operations and AgentOS expose the proposal, run, plan, and gate status to tenant-scoped users. The generic platform contract ledger persists the new contracts; no database table migration was needed.

## Acceptance map

| Check | Expected result |
|---|---|
| Proposal review is absent or not accepted | DAG start is denied |
| Another tenant starts or reads the proposal run | No cross-tenant disclosure or mutation |
| Accepted proposal is started repeatedly | Same deterministic run is returned |
| Source proposal, outcome, rule, benchmark, or digest link changes before a gate | Work-plan verification or approval is denied |
| Work plan is produced | Contract pins proposal and verified source digests; limits the next action to a local follow-up measurement proposal |
| Starter or related source author/reviewer approves | Approval is denied |
| Independent second person approves | Append-only review is persisted and run completes |
| Approval record | Explicitly grants no measurement, provider, deployment, public-claim, hardware, or external-write authorization |
| Local backend, contract, browser, and repo checks | Pass with deterministic local adapters |

## Validation evidence

- `make test`: 162 passed, 10 PostgreSQL-only skipped.
- `make north-star-e2e`: passed.
- `make e2e`: production frontend build passed; all six browser surfaces passed with zero console, page, or HTTP errors.
- `make validate` and `python3 scripts/validate_all.py`: passed.

Hosted CI, provider behavior, identity-backed human review, model KPIs, and hardware evidence remain unverified until observed in the relevant environment. Local synthetic reviewers demonstrate separation of principals, not natural-person identity.

## Next bend

Resume from this approved work plan through a separately authorized bounded repeat measurement, persist its measured result against the original breach and pinned rule, then require a separately reviewed KPI evaluation before any outcome can reopen planning. Implemented in [Bend 26](26-NORTH-STAR-BEND-REPEAT-KPI-MEASUREMENT.md). Keep Atlas public status independent from this internal planner-latency loop. Continue the broader deployment, recovery, and external-evidence gates in the end-state charter.
