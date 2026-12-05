# North Star Bend 27 — Close or continue a reviewed KPI breach

## Why this bend

Bend 26 brought a separately authorized repeat measurement back through KPI evaluation and independent Meaning Review. The feedback loop still needed an explicit terminal decision: a result meeting the accepted target should resolve the reviewed breach, while a persistent breach should carry the measured change into a fresh proposal and a new independent review.

## Shipped slice

- A repeat KPI outcome is eligible for closure only when its follow-up measurement, benchmark, accepted source proposal, original outcome, and their digests verify within the same tenant.
- An independent reviewer may accept an on-track repeat result as resolved. The append-only `AgentLocalKpiFollowupResolution` contract pins the outcome review, prior proposal, repeat measurement, and repeat benchmark.
- An independently accepted repeat breach receives a new deterministic follow-up proposal carrying the prior proposal and its digest, repeat measurement and digest, baseline and measured medians, signed delta, and direction of change.
- The resolution record explicitly distinguishes `resolved` from `breach_persists`; the latter points to the new proposal and digest. That proposal still requires a separate second-person review before another AgentOS run can start.
- The operations view exposes the resolution state, continuation link, and an `Accept as resolved` choice only for on-track repeat measurements.
- Contracts remain append-only in the generic platform ledger. No schema migration is needed. External writes, provider calls, deployment, and claims remain disabled; local timing evidence is unattested and public Atlas status remains separate.

## Acceptance map

| Check | Expected result |
|---|---|
| A non-repeat outcome requests resolution | Rejected |
| Repeat lineage, tenant, or a source digest is stale | Review is rejected |
| On-track repeat result receives independent acceptance | Durable `resolved` contract with no continuation proposal |
| Repeat breach receives independent acceptance | Durable `breach_persists` contract and digest-pinned continuation proposal |
| Continuation proposal is started without a new independent proposal review | AgentOS start remains denied |
| Operations lists a resolution | Contract digest and outcome pins are verified before display |
| Provider, deployment, hardware, or public claim authority | Remains false or unknown |

## Validation

- Backend and experiment suite: 163 passed, 10 PostgreSQL-only skipped.
- North-star integration: passed; platform contract fixtures and the end-to-end local KPI follow-up regression passed.
- Frontend production build and all six browser surfaces passed. The persistent-breach browser path displayed the new resolution and continuation link; console, page, and HTTP error counts were all zero.
- Workflow/Compose YAML validation and repository Atlas/site/ledger validation passed; all 103 generated HTML files and internal links validated.

Hosted CI and real identity, model, provider, and hardware evidence remain unverified until directly observed.

## Next bend

Continue the long-term loop by making KPI interpretation itself auditable against versioned review criteria and by proving the complete close/continue path through the browser E2E flow. Then advance recovery, tenant safety, and the remaining AtlasOS/FabricOS/AgentOS end-state criteria one independently reviewable slice at a time.
