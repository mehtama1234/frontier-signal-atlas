# Bend 79 — Inspect expired AgentOS leases from Operations

## North-star connection

AgentOS already recovers expired worker leases automatically, and Operations already counted them. An operator could not identify the affected run or inspect the verified event that preceded the lease expiry. Recovery should remain scheduler-owned, while tenant operators get a clear path to inspect the durable attempt history.

## Shipped locally

- Added a tenant-scoped list of up to 20 oldest expired leases to the Operations summary. Each item reports the run ID and name, mapped creator (or unknown legacy actor), attempts, expired duration, and latest verified event type, sequence, and digest.
- The summary continues to verify every visible run's append-only hash chain and fails closed if any history is corrupt. It does not return raw event payloads or another tenant's queue details.
- Operations now shows an “Expired lease recovery” worklist with a direct link to tenant-scoped AgentOS run inspection and states that recovery is automatic.
- Backend regression coverage checks the last-event digest projection and tenant isolation. Browser coverage checks the worklist display and deep link.

## Validation and limits

The focused Operations tests pass (2 passed), the production frontend build passes, and `make e2e` passes all six surfaces with zero console, page, or HTTP errors. The E2E worklist uses a synthetic summary overlay to exercise the UI branch; backend tests separately verify real tenant-scoped projection from a hash-linked event ledger. The worklist is a snapshot, not a control to requeue work. Live identity-provider and production scheduler behavior remain subject to deployment evidence.

## Next acceptance

Continue strengthening operator-guided recovery and reviewed outcome linkage. Keep retry and execution authority within the explicit Fabric budget, verified AgentOS DAG, and independent review gates. Local adapters do not establish live provider, identity, KPI, or hardware evidence.
