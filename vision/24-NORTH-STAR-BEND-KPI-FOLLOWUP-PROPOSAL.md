# North Star Bend 24 — Human-gated AgentOS KPI follow-up proposal

## Why this bend

Bend 23 made a local planner-latency breach durable and required a separate reviewer to accept the outcome for internal follow-up. The accepted outcome previously stopped at a status label. This bend turns that decision into a concrete, hash-pinned AgentOS proposal and adds another independent review before anyone treats the proposed work as actionable.

## Shipped slice

- Accepting a tenant-local KPI breach creates one deterministic `AgentLocalKpiFollowupProposal` v1.8.0. Its stable ID makes a retried outcome review idempotent, and it pins the outcome, KPI rule, and bounded local benchmark digests.
- The proposal contains a fixed three-step checklist: repeat the five-sample local planning benchmark, compare the median and sample spread to the pinned breach, then return any threshold or workflow change for operator review.
- A different reviewer can accept, request revision, or reject the proposal through an append-only `AgentLocalKpiFollowupReview` v1.8.0. The proposal and review are persisted in the platform contract ledger against the source AgentOS run.
- The Operations page shows the proposal, exact pins, scope, and review controls. Cross-tenant reads and reviews remain denied.
- Both contracts keep provider calls and external writes at zero. Execution, deployment, hardware/model evidence, and public claims remain disabled or unknown. Review acceptance does not execute the checklist.
- The existing generic contract ledger stores these new contract types; no new database table is required.

## Acceptance map

| Check | Expected result |
|---|---|
| KPI outcome is not a breach | Cannot accept it for internal follow-up |
| Breach outcome is pending, rejected, or revision-requested | No AgentOS proposal is created |
| Accepted breach review is retried | Same proposal ID and digest are returned |
| Proposal | Pins accepted outcome, KPI rule, and local benchmark digests |
| Proposal reviewer is its author or outcome evaluator | Rejected |
| Proposal review is retried with the identical decision | Saved review is returned idempotently |
| Same reviewer submits a different second decision | Conflict; review history stays append-only |
| Another tenant lists or reviews the proposal | No proposal is disclosed or changed |
| Contract promotion flags or resource counts are altered | Contract validation rejects the mutation |
| Operations browser flow | Independent review can be recorded and rendered without browser/API errors |

## Evidence limits

The proposal arises from a local measured planner-calculation latency threshold, not model-serving or hardware performance. An accepted proposal authorizes no execution or deployment and does not modify the public Atlas watchlist. Local and hosted tests use named synthetic credentials, not verified natural-person identity.

## Next bend

Route an independently accepted proposal into a resumable, deterministic AgentOS DAG that rechecks the source outcome, rule, and benchmark digests at every gate. Preserve a second-person plan approval and keep execution inside the declared local benchmark scope. Implemented in [Bend 25](25-NORTH-STAR-BEND-KPI-FOLLOWUP-DAG.md).
