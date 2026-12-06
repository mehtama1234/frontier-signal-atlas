# Bend 75 — Show run creator in durable operator history

## North-star connection

The operator panel can now inspect the restored job state and verified attempt timeline. The API also returns the immutable mapped creator for new AgentOS runs, but the UI omitted that attribution. Recovery inspection should answer both what happened and which authenticated principal initiated the run.

## Shipped locally

- The AgentOS run response type includes the persisted `created_by` actor.
- Durable job history shows `Run created by` alongside job status, attempt count, execution-context digest, and verified events.
- Legacy records without a mapped creator display `unknown legacy actor` rather than inferring identity.
- The restored SQLite browser fixture asserts that its mapped creator is displayed in tenant-scoped detail.

## Validation and limits

The frontend production build and full `make e2e` pass. The restored-run browser assertions confirm both the creator label and the tenant boundary; the suite reports zero console, page, and HTTP errors. `make north-star-e2e` passed (1 passed) immediately before this UI-only change. Hosted workflow `47595199599` passed Studio/backend, PostgreSQL recovery, and Playwright on `fa610a6`. Previous commits cover the backend attribution contract. External identity-provider behavior is not attested here.

## Next acceptance

Continue the restored-run audit across cancellation requester, recovery attempt history, tenant-scoped Operations summaries, and the complete fresh-checkout lifecycle. Do not infer actors for historical rows whose mapped identity is unknown.
