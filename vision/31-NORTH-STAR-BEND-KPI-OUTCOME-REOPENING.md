# North Star Bend 31 — Reopen resolved KPI outcomes from later evidence

## Why this bend

Bend 29 made KPI closure durable, and Bend 30 exposed its verified lineage in Operations. A later breach under the same reviewed rule could create its own follow-up proposal, but it was not linked back to the prior resolved outcome. That left operators without an append-only explanation that the newer evidence had reopened closed work.

## Shipped slice

- When a later local KPI breach under the same tenant-owned rule is independently accepted for internal follow-up, the review transaction links it to the newest earlier resolved outcome that has not already been reopened.
- The new `AgentLocalKpiOutcomeReopening` contract pins the closed outcome and resolution, later breach outcome and independent review, and the resulting AgentOS follow-up proposal.
- Reads revalidate all pins and the accepted breach proposal; recomputing the reopening digest after changing a pin does not bypass lineage verification.
- The previously resolved outcome remains immutable. Operations shows the later reviewed outcome and follow-up proposal that reopened it.
- Reopening does not auto-run the DAG or authorize deployment, external writes, model/hardware claims, or public Atlas changes.

## Acceptance map

| Check | Expected result |
|---|---|
| Same rule later produces a measured breach | Existing closed outcomes are considered in reverse chronology |
| Independent reviewer accepts the new breach | One append-only reopening contract links the prior resolution, new outcome/review, and fresh proposal |
| An unrelated rule or older measurement appears | It cannot reopen the closed outcome |
| Reopening evidence or proposal is tampered | Tenant-scoped listing fails closed |
| Reopening is read by another tenant | It is not visible outside its owner tenant |
| New work is proposed | AgentOS proposal awaits independent review and separately gated DAG approval |
| Evidence scope | Measurement remains local/unattested; public claims remain disabled |

## Validation

Focused KPI and contract checks: 16 passed. Full backend and extraction suite: 165 passed, 10 PostgreSQL-only skipped. North-star integration: 1 passed. Production frontend build passed. Live Playwright E2E passed all six Studio surfaces with zero console, page, or HTTP errors. Atlas validation passed: 90 trend packets, 111 signals, 23 bet memos, and 103 HTML pages/internal links. Workflow and Compose YAML validation passed. Hosted CI is pending this bend's draft PR.

## Next bend

Carry the reopening link into a distinct, independently reviewed AgentOS replan decision that can compare the new breach evidence with the prior closure, while preserving append-only history and separate Meaning Review for any Atlas-facing interpretation.
