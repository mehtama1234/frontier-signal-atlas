# North Star Bend 29 — Verified KPI follow-up resolution lineage

## Why this bend

Bend 27 made KPI repeat outcomes closable or continuable, and Bend 28 versioned the interpretation criteria. A durable resolution still needs to remain trustworthy when its stored JSON and digest are changed together, or when a referenced review or measurement no longer matches its original record. This bend closes that read-time integrity gap and gives the successful closure path an explicit reproducible test.

## Shipped slice

- Listing local KPI outcomes and idempotently replaying an accepted review now verifies the complete follow-up resolution lineage.
- Verification binds the resolution to the exact repeat KPI outcome, independent append-only review, repeat measurement contract and benchmark, preceding accepted proposal, and repeat authorization.
- A resolved result must be on track, accepted as resolved, and have no continuation proposal. A persistent breach must be accepted for internal follow-up and point to a separately reviewed continuation proposal.
- A stale or recomputed-digest tampered measurement pin is rejected as an integrity failure.
- The positive closure integration scenario uses deterministic test-only benchmark samples. It exercises workflow semantics; it is not measured product or hardware evidence.
- Vision and acceptance documentation record the current cumulative milestone and hosted CI evidence from draft PR #30.

## Acceptance map

| Check | Expected result |
|---|---|
| Read an intact resolved outcome | Full review, measurement, and prior-proposal lineage verifies |
| Change a measurement pin and recompute the resolution digest | Read is rejected with an integrity error |
| Accept an on-track repeat as resolved | Resolution is durable and has no continuation proposal |
| Accept a persistent breach for internal follow-up | Continuation proposal is independently reviewed and linked |
| Repeat the accepted review request | Existing verified resolution is returned idempotently |
| Tenant isolation | Other tenant cannot read the private outcome or proposal |
| Evidence and claim scope | Deterministic test fixture is labeled; product evidence remains local/unattested and public claims remain disabled |

## Validation

Focused local KPI outcomes integration: 2 passed. Backend and extraction suite: 165 passed, 10 PostgreSQL-only skipped. North-star end-to-end integration: 1 passed. Next.js production build passed. Live Playwright E2E passed all six Studio surfaces with zero console, page, or HTTP errors; Operations verified bounded repeat measurement and independent KPI outcome review. Compose/workflow YAML validation passed. `scripts/validate_all.py` passed: all 90 trend packets, 111 signals, 23 bet memos, and 103 rendered HTML pages/internal links validated. Hosted CI remains pending this bend's draft PR.

## Next bend

Bring the positive closure path into user-visible browser operations using a deterministic local adapter and show the verified audit trail. Continue the durable AgentOS-to-AtlasOS reopening and replanning path while preserving independent Meaning Review and the separation between local Fabric timing and public claims.
