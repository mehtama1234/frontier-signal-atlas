# Bend 50 — Attribute tenant publication events

## North Star connection

Reviewable Atlas publication is a human-gated lifecycle. Each saved publisher report must retain the tenant and configured principal that recorded it so operators can audit what happened without treating an unverified report field as identity evidence.

## Gap found

`PublicationDeliveryEventRecord` was already tenant-scoped and digest-checked, but it did not store the principal that submitted a publisher event. Its event JSON is an operator report, so it cannot safely supply the authenticated actor. Historical rows also have no trustworthy actor value.

## Change

- Add nullable `recorded_by` to the existing delivery-event table with an additive migration.
- Populate the value from the mapped principal returned by the capability dependency; never accept actor attribution from request JSON.
- Bind the mapped actor into the canonical event digest and return it in the tenant-filtered event API.
- Reject ORM updates and deletes so corrections append a new report event.
- Preserve historic attribution as unknown (`NULL`) and make baseline stamping accept the column as a migration-added field.
- Document that the mapped principal identifies a configured credential, not necessarily a natural person.

## Acceptance and validation

- New authenticated delivery events expose the mapped principal; input report fields cannot override it.
- Changing actor attribution or event content without recomputing the digest fails closed on read.
- ORM update and delete operations are rejected.
- A pre-migration delivery event survives upgrade with `recorded_by=NULL`; fresh and existing baseline databases upgrade idempotently.
- Focused review-ledger and migration suites pass locally (19 passed).
- Hosted backend/Studio, PostgreSQL recovery, and Playwright validation are pending.
