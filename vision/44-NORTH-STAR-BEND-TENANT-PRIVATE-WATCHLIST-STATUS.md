# North Star Bend 44 — Tenant-private Watchlist status

> **North Star bend:** Keep operator-selected Watchlist status separate for each tenant while preserving the shared signal catalog.

## Why this bend

The Watchlist catalog is shared reference data, but its manual status endpoint changed `WatchlistSignal.status` globally. Any authenticated reviewer could affect what every tenant saw. The append-only status history also had no tenant field, so it could not distinguish private operator intent from the seeded shared status.

## Shipped slice

- `GET /atlas/watchlist` requires `candidate.read` and overlays only the caller tenant's latest status transition.
- `PATCH /atlas/watchlist/{id}` requires the explicit `candidate.status.review` capability and appends a tenant-owned status transition.
- Status updates do not modify shared `WatchlistSignal` rows. Other tenants continue to see the shared baseline or their own override.
- The status-review ledger is append-only. Its tenant column is nullable only for existing historical events; old events remain unknown/shared history and do not become tenant overrides.
- The UI keeps the existing status controls and uses the tenant-overlaid API response.

## Validation

The focused Watchlist, migration, and reviewer-auth suites pass (28 tests), including an authorization regression and two-tenant status-isolation check. The six-surface Studio browser E2E also passes with zero console, page, or HTTP errors; the Atlas browser scenario writes a private override and verifies the other tenant still sees the shared baseline. Hosted backend, PostgreSQL recovery, and Playwright validations pass on `fb0261d`. The initial hosted run exposed an Alembic revision longer than PostgreSQL's 32-character version column; it was shortened before hosted rerun. This remains configured-principal tenancy over a shared research catalog.

## Next acceptance

Continue the audit for mutable sign-off state and unscoped actor attribution; preserve canonical research data separately from tenant-authored operator decisions. The next candidate is extraction run review state embedded in `DecisionRun.review`.
