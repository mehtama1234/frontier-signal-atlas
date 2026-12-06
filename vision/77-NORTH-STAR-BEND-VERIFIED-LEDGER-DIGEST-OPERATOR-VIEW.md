# Bend 77 — Show verified ledger sequence and hashes to operators

## North-star connection

The AgentOS run view labeled history verified and listed claims and completions, but did not expose the sequence numbers or hash links that support that verification. Operators could see a status without inspecting the integrity evidence attached to each recovery attempt.

## Shipped locally

- Added a verified event-record reader that validates event sequence, tenant, previous-hash chain, event digest, and compatibility mirror before returning the immutable database rows.
- Tenant-scoped run detail preserves its existing `events` payload and adds an `event_ledger` projection containing sequence, event payload, previous digest, event digest, and creation time.
- The AgentOS durable-history UI now displays the ledger sequence and both hash links beside each job claim, completion, or failure.
- Backend coverage checks contiguous sequences, event parity, digest shape, and genesis previous hash; the restored-run browser flow asserts the sequence and digest are visible.

## Validation and limits

The focused AgentOS job suite passes (8 passed), the frontend production build passes, and `make e2e` passes all six browser surfaces with zero console, page, and HTTP errors. Hosted validation is pending. Tenant scoping comes from the existing authenticated detail endpoint; the UI exposes only records already returned after integrity verification.

## Next acceptance

Continue the operator recovery audit with the remaining event types and persisted actor links, while preserving the verified event chain as the source of recovery history. Keep the full AtlasOS ↔ FabricOS ↔ AgentOS end state active.
