# Bend 80 — Make AgentOS recovery lineage explicit

## North-star connection

The hash-linked AgentOS timeline showed repeated claims after a worker restart, but operators had to infer which earlier attempt the new claim resumed. A durable recovery record should make that relationship explicit and preserve it through backup, restore, and subsequent ledger verification.

## Shipped locally

- A claim made after a prior attempt now includes `recovered_from_attempt` in its append-only event payload. Because event payloads are already covered by the ledger digest, the predecessor relationship is integrity-checked without a schema migration.
- AgentOS run history displays “recovered after attempt N” on the resumed claim.
- The restored SQLite rehearsal represents attempt 1, a recovered attempt 2, and completion; browser checks both claims, the predecessor label, the full event sequence, and digest metadata.
- Backend job coverage checks the predecessor pointer, while PostgreSQL worker-kill and backup/restore regressions assert attempt 2 points back to attempt 1.

## Validation and limits

The focused AgentOS job suite passes (8 passed), the production frontend build passes, and `make e2e` passes all six surfaces with zero console, page, or HTTP errors. The PostgreSQL recovery and restore assertions run in the hosted PostgreSQL job; hosted validation for this bend is pending. The lineage identifies the immediately preceding durable claim. It does not attest to an external worker identity or provider-side completion.

## Next acceptance

Continue the reviewed-outcome bridge: expose enough verified run and recovery lineage for a human to understand why Watchlist/KPI evidence triggered a plan and which new reviewed resolution closes it. Preserve explicit Fabric budgets, tenant boundaries, independent review, and local-versus-external evidence labels.
