# Bend 72 — Inspect restored AgentOS recovery history in the operator UI

## North-star connection

Bend 71 proved that a restored PostgreSQL database can resume an expired AgentOS lease and preserve the verified event chain. Operators still needed a tenant-scoped browser view of the durable job state and its attempts, so recovery evidence could be inspected without relying on raw database access or API-only tooling.

## Shipped locally

- AgentOS run detail now presents the persisted job status, scheduler attempt count, execution-context digest, and claim/completion/failure events.
- The event timeline is labeled verified because the tenant-bound detail endpoint verifies the append-only event chain before returning it; a corrupt chain continues to fail closed at the API.
- The existing Studio browser flow deep-links to an authenticated tenant-owned run and checks the displayed status, attempt count against the API record, claim and completion events, and verified-history label.

## Validation and limits

`make e2e` passes, including the frontend production build and all six browser surfaces, with zero console, page, or HTTP errors. Hosted workflow `47593978435` passed Studio/backend, PostgreSQL recovery, and Playwright on `609d750`. The E2E run exercises the locally authenticated SQLite browser fixture; Bend 71 separately exercises actual recovery on restored PostgreSQL. No external identity provider or production restore service is involved.

## Next acceptance

Continue the end-state gap review with locally reproducible failure injection and operator recovery evidence, then close remaining gaps in the complete fresh-checkout lifecycle. This bend does not complete the persistent goal.
