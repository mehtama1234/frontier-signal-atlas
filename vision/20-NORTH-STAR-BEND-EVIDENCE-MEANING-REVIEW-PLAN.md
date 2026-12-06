# North Star Bend 20 — Review pinned evidence and plan the next simulation

## Why this bend

Bend 19 made follow-up evidence durable, tenant-owned, and digest-only. That pin was still only a submitter attestation. This bend adds a distinct human Meaning Review and uses an accepted pin to prepare a revised Fabric simulation plan. It closes the planning handoff between AtlasOS evidence and FabricOS planning while keeping AgentOS approval explicit.

## Shipped slice

- `OutcomeEvidenceReview` is a versioned platform contract. The review records the exact pin, signed decision, unresolved opening, and origin digests, the reviewer, rationale, and a planning-only decision. Claims and execution stay disabled.
- The API requires `evidence.review`, an unresolved opening, current matching hashes, an exact nonempty recorded requirement, an explicit reviewer comparison of the pinned source against that requirement, and a reviewer different from the evidence submitter. The comparison and requirement digest are carried into the revised Fabric EvidenceBundle under OutcomeEvidenceReview v1.5.0. Reviews are append-only and idempotent for an identical retry. Tenant boundaries are checked at each read and write.
- Only `accept_for_planning` unlocks the revised Fabric plan endpoint. The operator supplies the serving workload and memory ceiling. The deterministic Fabric physics kernel emits diverse candidates whose simulated KV footprint fits that ceiling.
- MissionSpec, EvidenceBundle, and PlanBundle enter the existing local `roofline-plan-review` AgentOS workflow. Metrics are all `simulated`; candidates remain unselected; no deployment, claim, hardware measurement, or execution is authorized.
- Decision Outcomes UI supports reviewing a pin and starting the revised plan review from the same unresolved opening.

## Acceptance map

| Check | Expected result |
|---|---|
| Same reviewer attempts review | Rejected; a separate reviewer is required |
| Pin, decision, origin, or opening hash is stale | Review or planning is rejected |
| Review says request more evidence or reject | No Fabric plan can start |
| Accepted review | One append-only review contract is stored and can be retried idempotently |
| Revised Fabric plan | At least two simulated, memory-filtered candidates; all metrics simulated; no selection or deployment |
| AgentOS handoff | Existing local plan review starts; human decision remains required; no provider or external write is introduced |
| Tenant and public-claim boundaries | Tenant filtering remains enforced; review does not publish claims or authorize execution |

## Evidence limits

The excerpt content is discarded after digesting. A reviewer judges relevance for planning; this does not prove the source, the KPI, or the opening claim. The operator-supplied memory ceiling is not physical device evidence. Synthetic browser and API records demonstrate workflow behavior only. External provider performance, human identity assurance, live KPIs, and hardware remain unverified.

## Next bend

Bend 21 added an independent, append-only plan decision and bounded deterministic local simulation. Later Bends 32–37 extended independent replan, plan meaning, simulation, measurement, KPI resolution, and reopening gates; those local planner results remain simulated or unattested rather than model/hardware measurements. The remaining program follows the current execution order in [Persistent Platform End State](14-PERSISTENT-PLATFORM-END-STATE.md).
