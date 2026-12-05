# North Star Bend 32 — Independent replan decision for reopened KPI outcomes

## Why this bend

Bend 31 linked a later reviewed breach to a previously resolved KPI outcome and created a fresh follow-up proposal. That accepted breach proposal could proceed directly into AgentOS work-plan preparation. The operator still needed a distinct gate to compare the new evidence with the prior closure and decide whether replanning is justified.

## Shipped slice

- Tenant Operations now supports a separate append-only AgentOS replan decision on a reopened KPI proposal: accept bounded replanning, request more evidence, or reject.
- The reviewer records a comparison between the later breach and prior resolution and must be independent of the evaluator, both outcome reviews, proposal author/reviewer, rule author, and prior resolution reviewer.
- `AgentLocalKpiOutcomeReplanDecision` pins the prior resolution, reopening, later breach and review, accepted follow-up proposal, and comparison. It cannot authorize execution or public claims.
- Reopened proposals cannot start a DAG without an accepted replan decision. The decision and reopening hashes are carried into the AgentOS run event, verified context, work plan, and work-plan review.
- Existing first-time follow-ups keep their established gates. Reopened work requires the additional comparison decision before the separate DAG work-plan review, measurement authorization, and KPI Meaning Review.

## Acceptance map

| Check | Expected result |
|---|---|
| A reopened proposal has only its proposal review | DAG creation is rejected until a separate replan decision is accepted |
| Reviewer accepts bounded replanning | Comparison contract is durable and the later DAG pins it and the reopening |
| Reviewer requests more evidence or rejects | `replan_allowed` remains false and DAG creation stays blocked |
| Replan decision reviewer is reused from an earlier gate | The decision is rejected |
| Decision or reopening pin changes | Replan verification, DAG run, or work-plan review fails closed |
| Normal first-time follow-up | Existing review and work-plan gates remain unchanged |
| Evidence scope | Local measurements stay unattested, execution/deployment remain unauthorized, and public claims remain disabled |

## Validation

| Validation | Result |
|---|---|
| Focused KPI and platform contract tests | 16 passed |
| Full backend and experiment suite | 165 passed, 10 skipped |
| North-star source-to-review-to-proposal flow | 1 passed |
| Production Next.js build | Passed |
| Six-surface Studio browser run | Passed all six surfaces; 0 console, page, or HTTP errors |
| Atlas pipeline and generated site validation | Passed; 103 HTML files and internal links valid |
| Workflow and Docker Compose YAML validation | Passed |
| Hosted draft-PR checks | Pending |

The browser suite exercises the existing bounded local KPI outcome path; the reopened-proposal comparison and reference propagation are covered in the backend integration suite. Provider, external KPI, identity, and hardware evidence remain unverified.

## Next bend

Use the accepted replan to propose a revised, digest-pinned Fabric plan and require independent Plan Meaning Review before any separately authorized local simulation or measurement. Keep local operational metrics out of public Atlas claims until Atlas Meaning Review approves independently supported evidence.
