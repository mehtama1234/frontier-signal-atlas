# Bend 124 — Retain verified lab audits for independent review

## Outcome

Operations can retain a locally exported, server-verified lab archive in a tenant review packet, and a second mapped operator can record a durable disposition without the packet becoming a measurement or public claim.

## Implementation

- `POST /operations/labs/audit-packets` accepts JSON only under `operations.manage`, enforces an 8 MiB cap, recomputes the offline verifier report server-side, and refuses malformed or digest-invalid archives.
- The archive, report, report digest, payload/manifest/archive digests, evidence class, tenant, uploader, and count/truncation summary are retained in append-only database tables. A repeated identical tenant archive returns the existing packet.
- `operations.read` exposes the newest 20 tenant packets and allows retrieval of a retained archive. Another `operations.manage` principal in the same tenant must append a review decision; self-review and cross-tenant access fail closed. Review records pin both archive and report digests.
- Operations provides upload, evidence-class visibility, retained download, independent rationale, and accept-for-internal-review/request-changes actions.

## Validation

The focused packet/verifier/Operations/migration/hardware intake suite passes (38 passed). It verifies server-side tamper rejection, idempotent ingestion, tenant isolation, self-review rejection, a second-person decision, digest pinning, evidence limits, and database immutability. Migration tests verify fresh and existing-baseline SQLite upgrade paths. `make -C platform validate`, Compose config, Python compilation, whitespace checks, and the frontend production build pass. The seven-surface browser flow passes with zero console, page, or HTTP errors and covers packet upload, review, and retained archive download with an explicitly synthetic fixture. PostgreSQL packet-trigger behavior is implemented but not exercised in this local run. All checks validate integrity and UI wiring; they do not authenticate the original archive producer or prove real-world evidence.

## Next step

Bind a reviewed packet to a concrete tenant-owned investigation or resolution record by digest, preserving all existing independent evidence and publication gates.
