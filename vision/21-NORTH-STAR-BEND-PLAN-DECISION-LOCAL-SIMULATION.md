# North Star Bend 21 — Record plan decisions and run one local simulation

## Why this bend

Bend 20 produced a verified, unselected Fabric PlanBundle and stopped at a human decision. This bend makes that decision a first-class tenant-scoped audit record and gives an independent approver one bounded action: recompute one candidate with the deterministic local physics kernel.

## Shipped slice

- AgentOS records who started a plan review. A reviewer with `agent.approve` must be a different principal from the initiator.
- `AgentPlanReviewDecision` pins the exact verified PlanBundle digest, selected candidate, reviewer, rationale, and decision. The contract permits only deterministic local simulation; it explicitly denies deployment, claims, and execution authorization.
- An accepted decision reruns the selected candidate from the frozen simulation request and rechecks its operator-supplied memory ceiling. It persists an `ExperimentRun` with all observations marked `simulated`, zero provider calls, and no external writes.
- The AgentOS run detail view now shows the candidate choices, independent plan-decision form, saved decision, and simulation results.
- The append-only decision row and platform-contract records are tenant-bound. Identical retries return the saved result; conflicting decisions fail.

## Acceptance map

| Check | Expected result |
|---|---|
| Plan starter attempts approval | Rejected; another principal is required |
| Incomplete or stale plan snapshot | Rejected; only a completed verifier-passed PlanBundle is eligible |
| Request revision or reject | Decision is persisted without running the adapter |
| Accept local simulation | Exactly one candidate from the frozen PlanBundle is recomputed, with the memory cap checked again |
| Result record | ExperimentRun has deterministic-simulation environment and `simulated` metrics; hardware and live KPI remain unknown |
| Claim/deployment/execution boundary | Claims, deployment, and execution authorization stay false |
| Retry and tenant boundary | Same review decision is idempotent; other tenants cannot read or decide the run |

## Evidence limits

The adapter recomputes a physics-kernel simulation. It does not time a model, measure an accelerator, verify the submitted source, or establish a live KPI. The ExperimentRun is a local deterministic simulation artifact, not measured performance evidence. Hardware evidence remains `unknown` unless the separately reviewed hardware-evidence intake has real artifacts.

## Next bend

Connect an actual bounded local benchmark adapter to the accepted plan-decision contract while preserving the harness’s fail-closed host classification. Then route any resulting evidence through tenant-scoped hardware and Meaning Review before it can create a KPI candidate or resolve an outcome.
