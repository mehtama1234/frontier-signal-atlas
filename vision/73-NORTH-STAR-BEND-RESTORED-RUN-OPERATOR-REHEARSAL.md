# Bend 73 — Inspect a restored AgentOS run in the tenant operator UI

## North-star connection

Bend 71 validated PostgreSQL backup, restore, lease recovery, and event-chain verification. Bend 72 put verified job history into the tenant-scoped AgentOS detail view. Those proofs used different fixtures. The end-to-end acceptance is stronger when a run survives a real local backup and restore, then is inspected through the authenticated operator surface.

## Shipped locally

- The six-surface E2E harness seeds a tenant-owned completed AgentOS DAG run, its durable job record, bounded execution-context digest, work nodes, and hash-linked claim/completion events.
- It creates a SQLite online backup and restores it to a new database file before the application server starts. The server uses the restored artifact for the full browser journey.
- The authenticated AgentOS browser deep-link inspects the restored run and checks its completed status, persisted attempt count, claim/completion timeline, and verified-history label.
- The same restored database continues through the existing Atlas, Fabric, AgentOS, and Operations browser scenarios, including the persisted reopened-KPI lifecycle.

## Validation and limits

`python -m py_compile e2e/test_studio_v4_e2e.py` and `make e2e` pass. The production frontend build succeeds; all six browser surfaces pass with zero console, page, or HTTP errors. Hosted workflow `47593978435` passed Studio/backend, PostgreSQL recovery, and Playwright on `609d750`. This rehearsal verifies SQLite backup/restore and tenant-authenticated inspection. PostgreSQL restore and actual expired-lease recovery remain covered separately by Bend 71; the local identity fixture does not attest an external identity provider or production disaster-recovery objectives.

## Next acceptance

Continue with the remaining fresh-checkout evidence lifecycle and operator recovery criteria, ensuring each persisted state transition is inspectable and independently attributable. Keep provider, identity, KPI-source, and hardware evidence explicitly unverified until separately attested. The persistent goal remains active.
