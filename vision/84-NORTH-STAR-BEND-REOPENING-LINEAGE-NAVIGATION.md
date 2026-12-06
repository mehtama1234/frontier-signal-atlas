# Bend 84 — Follow KPI reopening lineage in Operations

## North-star connection

A later reviewed KPI breach can reopen an outcome that had already received a resolution. The durable records already carried references between the prior resolution, later evidence, and follow-up proposal, but operators could not move among those records directly. A closed-loop workflow needs auditable navigation across each exact record so decisions remain grounded in the right evidence.

## Shipped locally

- KPI outcome cards expose stable anchors in Operations.
- A previously resolved outcome links to the later reviewed KPI outcome that reopened it and to the resulting follow-up proposal.
- The reopened proposal links back to the prior resolved outcome and forward to the later breach outcome.
- Browser coverage verifies both proposal links resolve to exactly one displayed Operations record, then continues through independent proposal review, Fabric replan, separately gated simulation and measurement, and reviewed resolution.

## Validation and limits

`make e2e` passes all six surfaces with zero console, page, or HTTP errors. The frontend production build succeeds as part of that run. Hosted validation is pending. Navigation uses records already returned by the authenticated tenant-scoped Operations API; it does not grant review or execution authority. Local fixture evidence does not attest a production KPI source or external identity provider.

## Next acceptance

Keep joining the full evidence and decision chain from the Watchlist trigger through the resolution and any subsequent reopening. Each link must land on the exact tenant-owned digest-pinned record and retain its provenance, reviewer, and authority boundaries. The persistent goal remains active.
