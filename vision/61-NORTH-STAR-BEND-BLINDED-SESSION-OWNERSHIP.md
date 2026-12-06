# Bend 61 — Immutable ownership for blinded review sessions

## North Star connection

Blinded human review is an operational part of the extraction evidence loop. A persisted session must stay with the tenant and authenticated reviewer that started it, even while its answer cursor advances.

## Gap found

`BlindSession` retained a `reviewer` string and a parent run ID, but no direct tenant binding or mapped authenticated actor. API access checked the reviewer label and the parent run tenant, yet the session row could not independently prove its configured owner and ORM updates could reassign its reviewer or run.

## Change

- Add a required tenant binding and a nullable mapped authenticated reviewer field.
- New HTTP sessions derive both values from the authenticated principal; request body reviewer labels remain ignored.
- Session ID, run, tenant, reviewer label, and mapped reviewer attribution are immutable through ORM operations. The answer cursor and judgments continue to advance through the guarded API path.
- API reads and writes verify that the session tenant matches the parent DecisionRun and that the authenticated actor matches the mapped reviewer.
- The completed session receipt returns the mapped tenant and reviewer as explicit audit fields; unknown historical reviewer identity stays `null`.
- Migration `0033` copies tenant ownership from each parent run and leaves historical authenticated actor identity `NULL`; it does not infer identity from old reviewer labels.
- The deterministic factorial receipt verifier recreates the session with the receipt's tenant and mapped reviewer, while old receipts retain `legacy` ownership and unknown actor identity.

## Acceptance and validation

- Two-tenant access cannot read or advance another tenant's session.
- New sessions persist the configured principal and owning tenant independently of body labels.
- Direct ORM attempts to reassign session ownership or actor fail.
- A migration regression preserves a historical session, binds it to the parent run tenant, and leaves the mapped actor unknown.
- Blind review, migration, and combined backend/experiment suites pass; hosted PostgreSQL, Studio, frontend, and Playwright validation pass before the bend is marked hosted-green.

## Limits

The configured principal ID is an operator-managed identity label, not proof of a natural person's identity. Migrated sessions remain actor-unknown and cannot be resumed through authenticated HTTP routes.

## Validation

The combined backend and frozen experiment suite passes (189 passed, 12
skipped). Hosted workflow `47578236620` passed Studio/backend, frontend build,
PostgreSQL migration/recovery, and Playwright E2E.
