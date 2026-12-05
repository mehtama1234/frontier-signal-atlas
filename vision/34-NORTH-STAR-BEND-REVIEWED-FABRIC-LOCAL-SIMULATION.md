# North Star Bend 34 — Separately authorized local Fabric simulation

## Why this bend

Bend 33 created a digest-pinned Fabric PlanBundle and independent Plan Meaning Review, but an accepted review deliberately did not authorize a run. The plan now needs a distinct, traceable authorization for one candidate and a persisted ExperimentRun that can be independently replayed.

## Shipped slice

- A separate tenant-scoped authorization requires an accepted Plan Meaning Review, selects exactly one candidate from the immutable plan, and records rationale and an independent reviewer.
- The selected scenario is recomputed with the deterministic Fabric planner under the plan's operator-supplied memory ceiling and SLA assumptions.
- A durable `ExperimentRun` records simulated outputs and hashes the authorization, unchanged plan, selected candidate, request, and recomputed scenario.
- Operations shows the selected candidate, authorization reviewer, run status, and simulated observations.
- Replay verification recomputes the selected result and fails closed on changed evidence, output, reviewer links, or contract digest.
- Local simulation does not authorize a physical execution, new benchmark, public KPI, Atlas claim, or deployment.

## Acceptance map

| Check | Expected result |
|---|---|
| No accepted Plan Meaning Review | Simulation is blocked |
| Plan reviewer, plan author, or earlier evidence reviewer requests simulation | Rejected; a separate reviewer is required |
| Authorized candidate is absent or fails memory bound | Rejected without an ExperimentRun |
| Valid independent authorization | One deterministic local scenario is stored as a digest-pinned ExperimentRun |
| Same authorization is retried | Original authorization and run are returned without a second run |
| Plan changes after review | Authorization is rejected because the plan digest no longer matches |
| Experiment output or reviewer pins are tampered with | Tenant Operations read fails closed after replay verification |
| Evidence limits | All observations are simulated; execution, deployment, external calls/writes, and public claims remain disabled |

## Validation

| Validation | Result |
|---|---|
| Focused simulation authorization and contract tests | 17 passed |
| Full backend and experiment suite | 167 passed, 10 skipped |
| North-star source-to-review-to-proposal flow | 1 passed |
| Production Next.js build | Passed |
| Six-surface Studio browser run | Passed all six surfaces; 0 console, page, or HTTP errors |
| Atlas pipeline and generated site validation | Passed; 103 HTML files and internal links valid |
| Workflow and Docker Compose YAML validation | Passed |
| Hosted draft-PR checks | Passed: both PostgreSQL recovery, Studio, and Playwright runs |

The integration suite directly exercises this authorization and the persisted replay. The browser run verifies the Operations surface but does not drive the new conditional simulation form. No provider, natural-person identity service, live KPI, or physical hardware evidence is claimed.

## Next bend

Add a new measured KPI evaluation for the bounded simulated plan only if the measurement has its own explicit review and scope. Preserve the distinction between local Fabric simulation, local planner timing, target-model performance, and public Atlas claims.
