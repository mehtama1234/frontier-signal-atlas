# North Star Bend 42 — Tenant-private lab execution history

> **North Star bend:** Keep the shared research lab catalog separate from tenant-owned, actor-attributed simulation outputs.

## Why this bend

The Labs API authenticated mutations through the general `api.mutate` middleware, but execution updated `last_metrics_json` and `last_takeaway` directly on shared catalog rows. Any authenticated tenant could overwrite those values, and every tenant would then see the latest result. The API also returned historical lab metrics without an owner.

## Shipped slice

- Lab definitions and source artifacts remain shared reference catalog data.
- Lab listing requires a mapped reviewer and shows only that tenant's latest persisted execution result.
- Each bounded isolated lab run appends an immutable record with tenant ID, authenticated actor, timestamp, metrics, and takeaway.
- Lab runs no longer mutate shared `LabDefinition` rows. Existing shared latest-result columns are preserved in storage but omitted from API output because their ownership is unknown.
- The deterministic phase-sweep calculation remains stateless and returns no saved tenant data; under V2 policy its POST still requires `api.mutate`.

## Validation

The lab/sweep and migration suites pass (15 tests), including a two-tenant API regression proving tenant B receives no execution result from tenant A and an upgrade test for the new table. The full six-surface Studio browser E2E passes with zero console, page, or HTTP errors. This remains configured-principal tenancy, not proof of natural-person identity. Hosted checks are pending.

## Next acceptance

Continue the cross-platform audit for shared actor attribution and records outside the Atlas, AgentOS, and Labs boundaries.
