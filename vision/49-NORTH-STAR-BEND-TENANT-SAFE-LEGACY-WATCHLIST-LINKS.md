# Bend 49 — Keep private provenance off shared legacy Watchlist rows

## North Star connection

Shared Atlas references may be visible to every tenant, while their operational evidence belongs to the tenant that created it. A shared row must not become a side door to private AgentOS or hardware records.

## Gap found

Watchlist observation reads intentionally include historical rows with no tenant owner. Their serializer fetched `WatchlistAgentRunLinkRecord` and `HardwareEvidenceCandidateLinkRecord` by observation ID and returned their run IDs, reviewers, and evidence digests without checking the referenced tenant. That allowed a tenant reading a shared legacy observation to see provenance owned by another tenant.

## Change

- Keep shared legacy observation text readable to all authorized Atlas readers.
- Show an AgentOS link only when its referenced run and optional replay run belong to the requesting tenant; fail closed when either run is missing or belongs elsewhere.
- Show a hardware evidence link only when the candidate link, bundle, and review all belong to the requesting tenant; inconsistent or incomplete cross-tenant references fail closed.
- Apply the same filtering to both observation list endpoints and the evaluate response.
- Preserve the existing schema; resolve ownership through the associated run and hardware link tenant columns.

## Acceptance and validation

- Two tenants can read the same legacy shared observation.
- The owning tenant sees its linked AgentOS and hardware provenance; the other tenant receives the shared observation with both links omitted.
- The tenant safety behavior is migration-compatible for legacy shared rows and requires no schema migration.
- Watchlist, North Star, Operations tenant-isolation, and hardware-evidence suites pass locally (17 passed).
- Hosted backend/Studio, PostgreSQL recovery, and Playwright checks remain pending.
