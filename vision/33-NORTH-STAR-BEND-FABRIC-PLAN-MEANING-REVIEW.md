# North Star Bend 33 — Fabric plan and independent meaning review

## Why this bend

Bend 32 lets an independent reviewer decide whether new local KPI evidence justifies replanning. That decision still stopped at AgentOS: it did not produce a FabricOS PlanBundle tied to the comparison, nor require a separate review of the plan's meaning and assumptions.

## Shipped slice

- An accepted reopened-KPI replan can create a tenant-private `MissionSpec`, `EvidenceBundle`, and unselected `PlanBundle` using Fabric's deterministic scenario planner.
- The plan pins the proposal, accepted replan decision, reopening, and local benchmark digests. Candidate values are explicitly simulated, and the memory ceiling is operator-supplied.
- A second, independent reviewer can accept, request revision, or reject the plan meaning. The decision pins the exact PlanBundle hash and remains separate from authorization to simulate or measure.
- Operations exposes the revised assumptions, candidate estimates, plan digest, and review controls.
- Local planner timing remains unattested operational evidence. It is not model or hardware evidence and cannot inform public Atlas claims.

## Acceptance map

| Check | Expected result |
|---|---|
| No accepted replan decision | Fabric plan creation is blocked |
| Accepted replan decision | Versioned Fabric contracts are created with decision, reopening, and source benchmark hashes |
| Changed plan input after creation | A conflicting second plan is rejected; the stored plan is immutable |
| Candidate contract | Multiple unselected scenarios remain explicitly simulated and bounded by operator assumptions |
| Replan reviewer or plan author reviews plan meaning | Review is rejected; a distinct reviewer is required |
| Accepted Plan Meaning Review | The exact PlanBundle digest is pinned; local simulation remains unauthorized |
| Tampered plan or review linkage | Tenant Operations read fails closed |
| Evidence limits | Provider calls, external writes, execution, deployment, and public claims remain disabled |

## Validation

| Validation | Result |
|---|---|
| Focused replan and platform contract tests | 16 passed |
| Full backend and experiment suite | 166 passed, 10 skipped |
| North-star source-to-review-to-proposal flow | 1 passed |
| Production Next.js build | Passed |
| Six-surface Studio browser run | Passed all six surfaces; 0 console, page, or HTTP errors |
| Atlas pipeline and generated site validation | Passed; 103 HTML files and internal links valid |
| Workflow and Docker Compose YAML validation | Passed |
| Hosted draft-PR checks | Passed: both PostgreSQL recovery, Studio, and Playwright runs |

The new Fabric plan/review slice is directly exercised in the tenant-local KPI integration test, including self-review rejection and tamper detection. Browser validation covers the Operations surface and existing KPI review path; it does not yet drive this new conditional replan form. No external provider, identity, live KPI, or hardware evidence is claimed.

## Next bend

Add a distinct local simulation authorization that references an accepted Plan Meaning Review, selects one candidate without changing the reviewed plan, and stores a replayable ExperimentRun. Keep measurement authorization and Atlas claims behind their own later evidence and review gates.
