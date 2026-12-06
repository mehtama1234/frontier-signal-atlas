# Bend 45 — Immutable tenant and actor attribution for extraction outcomes

## North Star connection

AtlasOS decisions feed the platform's evidence and replanning loop. Outcome observations must retain who recorded them and which tenant owns them for the lifetime of that evidence. The authenticated actor cannot be inferred from an operator-supplied observer label, and an outcome must not be edited after follow-up evidence pins to it.

## Gap found

Extraction outcome rows stored their recorder only inside the JSON evidence payload. The ORM allowed updates and deletion, unlike the follow-up pins and reviews that depend on the observation. The table also relied on its parent decision run for tenant ownership, making attribution less visible and difficult to audit directly.

## Change

- Store `tenant_id` and `recorded_by` in dedicated outcome columns on new observations.
- Set the recorder from the authenticated principal; keep the operator-supplied observer as a separate evidence field.
- Reject ORM updates and deletes to outcome observations. Corrections remain new, separately identified outcome events.
- Backfill ownership from the parent decision run. Keep historical actor attribution unknown (`NULL`) rather than trusting an old evidence label.
- Preserve existing JSON evidence, outcome IDs, reopening links, and follow-up pins.

## Acceptance and validation

- Migration from the pre-tenant outcome schema preserves payloads, binds old rows to their parent's tenant, and leaves unverifiable actors NULL.
- New API outcomes return the mapped actor and persist both actor and tenant in their dedicated columns.
- ORM update and deletion attempts fail as append-only violations.
- The outcome, tenant, and migration suites pass; Studio E2E and hosted backend, frontend, PostgreSQL recovery, and Playwright checks pass.
- Synthetic/local outcomes remain unattested and cannot promote public claims.

## Hosted evidence

All checks pass on `fb0261d`: backend and frozen experiment, PostgreSQL migration/restart recovery, frontend build, and Playwright. Two complete hosted workflow runs passed. The initial Bend 44 hosted run failed because its Alembic revision ID exceeded PostgreSQL's 32-character version column; both current revision IDs fit the limit and the migration chain passes on PostgreSQL 16.
