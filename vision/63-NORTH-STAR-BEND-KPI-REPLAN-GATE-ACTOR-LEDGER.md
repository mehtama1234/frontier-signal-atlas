# Bend 63 — Mapped actors for KPI replan Fabric gates

## North Star connection

The AtlasOS ↔ FabricOS ↔ AgentOS loop depends on evidence lineage that survives restarts and independent review. Each authorization gate must bind the configured tenant principal directly, so later simulation, measurement, and operator inspection do not treat contract text as authentication evidence.

## Gap found

The reopened KPI path already stored its Fabric Plan Meaning Review, simulation authorization, and local measurement authorization as tenant-scoped append-only `PlatformContractRecord` rows. Their reviewer IDs appeared only in digest-pinned contract JSON. The rows had no mapped actor ledger field, and KPI listings did not distinguish the authenticated principal from the contract label.

## Change

- Add nullable `authenticated_actor_id` to immutable platform contract rows with migration `0035`.
- Persist the authenticated actor for newly created Fabric Meaning Reviews, bounded simulation authorizations, and local measurement authorizations.
- Verify mapped and contract reviewer IDs agree when replaying saved gates. New downstream simulation and measurement require known, consistent mapped actors; unknown history cannot authorize another gate.
- Return the mapped reviewer separately in authorization responses and expose separate reviewer fields in tenant-local KPI Operations data.
- Keep historical contracts and their digests unchanged. Migration leaves historical mapped actors `NULL` rather than inferring identity from reviewer labels.
- Document the operator interpretation in the backend README.

## Acceptance and validation

- Migration from `0034` preserves legacy contract JSON while leaving mapped actor unknown.
- New gate records persist mapped identity; API and KPI listing expose it separately.
- Same-reviewer replay is idempotent only when mapped actor and contract reviewer agree; unknown historical actor state fails closed for downstream authorization.
- Contract rows remain append-only and tenant-scoped; simulation evidence remains simulated and measurements remain local and unattested.
- Focused migration/KPI suites pass (20 passed); the full backend and frozen experiment suite passes (191 passed, 12 skipped).
- Hosted workflow `47580588459` passed Studio/backend and frozen experiment, published-measurement re-grade, frontend production build, PostgreSQL 16 migration/restart recovery, and full-stack Playwright E2E.

## Limits

Mapped principal IDs come from the configured credential map. They identify the configured application principal, not a natural person or an external identity-provider assertion. Hardware, provider, and live KPI evidence remain unverified.

## Hosted validation

Implementation commit `dde73bb` passed hosted workflow `47580588459` on the cumulative draft PR #38. The long-term platform goal remains active; this bend closes only one actor-attribution gap.
