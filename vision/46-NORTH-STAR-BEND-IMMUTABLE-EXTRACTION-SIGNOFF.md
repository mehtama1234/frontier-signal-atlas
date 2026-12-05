# Bend 46 — Immutable, tenant-owned extraction sign-off

## North Star connection

AtlasOS review decisions govern whether extraction evidence may feed later outcomes and replanning. A review accepted once through the API must remain the exact review that downstream work consumes, with a verifiable tenant owner and actor provenance.

## Gap found

The API rejected a second review, but the signed decision lived only in `DecisionRun.review`, a mutable JSON field. The review's displayed reviewer and the configured authenticated actor were not represented as distinct durable attribution. Downstream outcome and AgentOS paths read the mutable snapshot directly.

## Change

- Add a tenant-owned `DecisionRunReviewRecord` with a unique run constraint, append-only ORM guards, mapped reviewer attribution, canonical payload SHA-256, and timestamp.
- Write the review receipt and compatibility snapshot atomically; concurrent duplicate sign-offs return conflict.
- Resolve reviews through the receipt digest from API packets, review receipts, outcome pin/replan, and AgentOS paths. The old JSON column remains only as a compatibility snapshot.
- Backfill existing decisions from their stored review payload and parent run tenant; keep `reviewed_by` NULL because legacy payload labels do not establish configured actor identity.
- Freeze `DecisionRun.review` after first sign-off through ORM writes, and retain historical decision bytes and outcomes.

## Acceptance and validation

- Authenticated reviewer ID and tenant are persisted separately from the review payload's reviewer field.
- Cross-tenant run access remains 404; sign-off uniqueness remains one per run.
- Legacy migration preserves review payload, tenant, and digest while leaving actor attribution unknown.
- Migration halts on malformed legacy sign-off content rather than silently leaving it outside the ledger.
- ORM update/delete of receipt and ORM mutation of a signed snapshot fail; receipt remains authoritative if the compatibility JSON is changed through a bulk path.
- Outcome and AgentOS consumers use the digest-checked receipt.
- Focused decision, outcome, migration, and AgentOS integration tests plus browser and hosted checks pass.
- Synthetic extraction evidence remains locally scoped and does not promote public claims.

## Next platform audit item

The shared Atlas `MeaningReviewRecord` has no ORM update/delete guard, while its entries feed claim authorization, evidence bundles, and ledger exports. After this bend passes hosted validation, preserve its public shared-review scope while making each review decision immutable and checking that all downstream consumers retain the exact event.
