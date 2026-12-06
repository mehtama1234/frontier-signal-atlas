# Bend 81 — Link KPI outcomes to their verified source run

## North-star connection

Operations showed the reviewed local KPI value and its benchmark digest, but operators had to leave the outcome to find the AgentOS run that generated the source plan and evidence. A reviewable outcome should provide a tenant-safe path back to the run and enough ledger metadata to recognize its current recorded state.

## Shipped locally

- The Operations API verifies the outcome’s benchmark digest and source run ID against the tenant’s verified `LocalBenchmarkRun` contract before creating a source-run link.
- A link is returned only when that exact source run belongs to the requesting tenant. Its event ledger is re-verified before the API projects run status, mapped creator, event count, and latest event type, sequence, and digest.
- Operations now links each resolvable outcome to `/agents?run=…` and displays the compact source-run verification context. Synthetic measurement IDs without a corresponding tenant-owned AgentOS run remain unlinked.
- Outcome regression coverage checks source-run lineage. Browser coverage verifies the source run link in the full AtlasOS → FabricOS → AgentOS → Operations journey.

## Validation and limits

The focused outcome test passes, the production frontend build passes, and `make e2e` passes all six surfaces with zero console, page, or HTTP errors. The source run can show local or simulated evidence; the link and hash chain do not convert those into live KPI, identity-provider, or hardware proof. Hosted validation is pending.

## Next acceptance

Continue closing reviewable outcome lineage across the Fabric replan, independent simulation and measurement reviews, and final resolution. Keep every link tenant-bound and digest-checked, and preserve the distinction between local evidence and external attestations.
