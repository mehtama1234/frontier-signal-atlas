# Bend 125 — Bind reviewed audit packets to lab dispositions

## Outcome

An independently accepted tenant audit packet can be immutably linked to one terminal replay disposition when the archive contains both executions in that pair.

## Implementation

- `POST /operations/labs/audit-packets/{packet_id}/dispositions/{source_execution_id}/link` requires `operations.manage`, a tenant-owned packet, a latest independent `accept_for_internal_review`, and a tenant-owned disposition plus source and replay jobs.
- The API rechecks the retained archive's canonical digest, reruns digest verification, verifies the report digest, and requires both disposition execution IDs in the archive. It never changes the disposition, packet review, KPI, or publication state.
- The append-only `lab_audit_disposition_links` row pins packet/archive digest, verification report digest, accepted review decision digest, exact disposition digest, source/replay IDs, mapped actor, time, and its own link digest. Repeated requests return the same established link.
- Operations exposes recorded tenant dispositions to select, displays linked digest pins, and flags a link whose current immutable source records no longer match.

## Validation

The focused packet/verifier/Operations/migration/hardware suite passes (38 passed), exercising accepted-review requirements, tenant scope, pair membership in the archive, idempotence, pinned digests, link integrity, and immutability. The frontend production build passes. The seven-surface browser suite passes with zero console, page, or HTTP errors and covers linking the packet to the recorded pair from Operations with a synthetic UI fixture. `make -C platform validate`, Compose config, Python compilation, and whitespace checks pass. SQLite immutability is exercised; PostgreSQL trigger behavior is implemented but not exercised in this local run. These checks prove local workflow and record-integrity behavior; they do not establish physical measurement or external source truth.

## Next step

Make tenant investigation views consume packet-to-disposition links, preserving the same pinned lineage while integrating reviewed KPI outcomes and evidence-ledger records.
