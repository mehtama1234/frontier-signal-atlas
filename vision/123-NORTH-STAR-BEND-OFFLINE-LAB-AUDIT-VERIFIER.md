# Bend 123 — Verify exported lab audits offline

## Outcome

An operator or reviewer can validate a downloaded lab audit without platform credentials or network access and get exact JSON paths for invalid content.

## Implementation

`platform/scripts/verify_lab_audit.py <archive.json>` checks the versioned payload and manifest contract, canonicalization identifier, manifest and payload digests, entries-list digest, each entry and event digest, result metric digests, tenant consistency, unique disposition counts across replay pairs, included/total counts, truncation state, and deterministic local simulation evidence labels. It prints one machine-readable JSON report and exits 0 for a valid archive or 1 for malformed or invalid input. It does not import, publish, or upgrade evidence.

## Validation

Focused verification and Operations API tests pass (9 passed). Fixtures include a linked replay pair with a single disposition, explicit truncation, digest/tenant tampering, and CLI exit/report behavior. The validator's synthetic fixtures verify serialization and integrity handling; they do not establish who produced an archive or whether its source evidence is true.

## Next step

Connect offline-verified archive digests to a tenant's review packet or incident record without allowing archive contents to bypass the existing independent review and evidence-class gates.
