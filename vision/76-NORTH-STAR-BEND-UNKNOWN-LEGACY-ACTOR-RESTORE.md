# Bend 76 — Preserve unknown legacy actors through restore and inspection

## North-star connection

Bend 75 displayed the persisted creator for new runs and used an explicit unknown label when the actor field was absent. A recovery rehearsal should prove that legacy unknown attribution survives the backup and restore boundary and remains unknown in the tenant-scoped operator view.

## Shipped locally

- The restored SQLite backup fixture now includes a tenant-owned legacy run whose `created_by` value is `NULL`, alongside a mapped-creator run.
- The browser inspects both records after restoring the same database snapshot.
- The legacy run displays `Run created by · unknown legacy actor`; no body label or adjacent actor is inferred as its creator.

## Validation and limits

`python -m py_compile e2e/test_studio_v4_e2e.py` and `make e2e` pass. The production frontend build succeeds, and the full six-surface suite reports zero console, page, and HTTP errors. Hosted workflow `47595199599` passed Studio/backend, PostgreSQL recovery, and Playwright on `fa610a6`. Local principals and restored fixture rows do not attest an external identity provider or production backup service.

## Next acceptance

Continue the end-state review across actor attribution on cancellation, review, KPI, and publication transitions, then keep closing the complete fresh-checkout lifecycle. Unknown legacy identity remains unknown unless new independently attributable evidence is recorded.
