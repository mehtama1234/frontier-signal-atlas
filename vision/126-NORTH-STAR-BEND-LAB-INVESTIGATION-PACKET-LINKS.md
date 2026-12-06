# Bend 126 — Inspect packet provenance from lab investigations

## Outcome

Tenant Lab execution history exposes immutable audit packet links beside the final replay disposition that they document.

## Implementation

- `/labs/runs` projects the tenant's latest packet-to-disposition links onto the matching source execution. It recomputes the link, packet/report, review, and disposition digests, re-verifies the archive, confirms both jobs and replay lineage remain tenant-owned, and reports an integrity status.
- Labs presents the packet, payload, manifest, independent review, disposition, and link digests with the synthetic evidence class and an Operations deep link to the retained packet.
- Projection is read-only and bounded to ten recent links. It does not modify KPI decisions, Atlas claims, evidence status, or publication state.

## Validation

The focused packet/verifier/Operations/lab/migration/hardware suite passes (27 passed, 1 host-dependent sandbox test deselected). The frontend production build, platform validation, Compose config, Python compilation, and whitespace checks pass. All seven browser surfaces pass with zero console, page, or HTTP errors; a synthetic linked investigation is rendered in Labs with an Operations packet deep link. This validates tenant projection and UI wiring, not physical measurement or archive producer identity.

## Next step

Connect this provenance view to reviewed KPI outcome investigations without merging their measurement class or independent decision history.
