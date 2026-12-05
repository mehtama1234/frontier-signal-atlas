# North Star Bend 19 — Pin follow-up evidence to an open outcome

> **North Star bend:** Convert the next required evidence into an immutable, tenant-owned reference that can be checked before any revised work is planned.

## User-visible operation

Within an unresolved DecisionDesk reopening, an operator can add a follow-up source reference, source revision, exact location, and excerpt. The service computes an excerpt digest and discards the excerpt itself. The card displays the pinned digest and the submitter's independence attestation, labeled as awaiting Meaning Review.

## Contract and lifecycle

- `OutcomeEvidencePin` (contract 1.3.0) retains the signed decision, opening sample, and origin-observation digests alongside a source reference, revision, locator, and excerpt SHA-256.
- Pins are append-only, require an authenticated principal in the owning tenant, and can only be attached while the opening remains unresolved.
- Repeated submissions with the same evidence identifier and same content are idempotent; reuse for different evidence conflicts.
- Only the excerpt digest is stored. `operator_supplied` classifies the provenance; the submitted independence attestation is not machine-verified and cannot satisfy Meaning Review.
- Pins cannot close the reopening, authorize execution, promote claims, or change public Atlas status.

## Acceptance

Backend and contract tests cover digest-only retention, idempotency, conflicting reuse, rejection after closure, append-only storage, and tenant isolation. A live browser flow pins synthetic follow-up evidence in DecisionDesk and displays its review status. Local backend/experiment tests (155 passed, 10 PostgreSQL-only skipped), schema/migration tests, focused north-star integration, frontend production build, Atlas validation (90/90 trend packets and 103 HTML pages), and six-surface browser E2E (zero console/page/HTTP errors) pass. Hosted PostgreSQL recovery, Studio, and both Playwright runs pass on draft PR #21.

## Limits and next work

This bend records provenance and the submitter's attestation; it does not establish source independence, validate evidence sufficiency, or produce measurements. The next increment should compare the retained evidence with the opening requirement, then prepare a revised Fabric `PlanBundle` through the existing bounded human-gated AgentOS plan-review path. Identity, external providers, measured KPIs, and hardware remain separate unverified evidence tracks.
