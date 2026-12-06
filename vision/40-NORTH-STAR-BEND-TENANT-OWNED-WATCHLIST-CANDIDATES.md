# North Star Bend 40 — Tenant-owned Watchlist candidates

> **North Star bend:** Keep every newly evaluated Atlas Watchlist candidate private to the authenticated tenant, even when the operator has not linked an AgentOS run.

## Why this bend

The Watchlist reader and frozen Git proposal APIs already filter private candidates by tenant. However, the evaluation route assigned a tenant only when the observation also included an AgentOS run link. A normal operator-supplied observation therefore became a shared NULL-tenant row and could appear in another tenant's list or publication proposal. The route also accepted any configured reviewer token rather than requiring the `candidate.author` capability.

## Shipped slice

- New Watchlist evaluations always persist the tenant from the authenticated principal, with or without an AgentOS run link.
- Creating a candidate observation requires the explicit `candidate.author` capability.
- Existing NULL-tenant rows remain readable as legacy shared references. They are preserved for compatibility and are not rewritten as if their owner were known.
- Tenant isolation regressions verify owner reads, cross-tenant list filtering, cross-tenant proposal rejection, and read-only principal write rejection.
- The Studio browser path verifies the tenant owner can see the persisted candidate while another tenant cannot read or export it. The signal's canonical status remains unchanged and the public proposal boundary stays explicit.

## Validation

The Watchlist and hardware-evidence backend suites passed (13 tests), including capability rejection and cross-tenant read/proposal boundaries. The North Star clean-checkout integration passed (1 test). The six-surface Studio browser E2E passed with zero console, page, or HTTP errors; Atlas verified the candidate owner path and other-tenant denial. `scripts/validate_all.py` passed (90/90 trend packets, 111 signals, 23/23 bet memos, and 103 valid site pages), Python compilation and `git diff --check` passed, and the E2E production frontend build passed. This bend verifies configured tenant separation through bearer principals; it does not prove an external identity provider or natural-person identity.

## Next acceptance

Continue the platform-wide tenancy audit where product records are still shared or use legacy actor attribution. Keep shared Atlas catalog records separate from tenant-owned operator submissions, and continue to label provider, identity, live KPI, and hardware evidence according to what was actually observed.
