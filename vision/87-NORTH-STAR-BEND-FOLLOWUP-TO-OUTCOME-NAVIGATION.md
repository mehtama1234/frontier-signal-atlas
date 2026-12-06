# Bend 87 — Navigate follow-up proposals to their originating outcome

## North-star connection

The follow-up proposal is created from a reviewed KPI outcome. Operations displayed the outcome identifier on the proposal card, but did not let an operator open the source outcome directly. That broke the evidence chain between the proposal's intent and the benchmark, reviewer decision, and reopening history that justified it.

## Shipped locally

- Each tenant-scoped follow-up proposal links to its originating KPI outcome card.
- The target outcome retains its review, pinned benchmark link, source AgentOS run, and reopening lineage when present.
- Browser coverage follows a resolution to the proposal, then follows the proposal's source-outcome link and verifies it resolves to exactly one displayed outcome record.

## Validation and limits

The frontend production build and `make e2e` pass. All six surfaces report zero console, page, or HTTP errors. The navigation uses records already returned by the authenticated tenant-scoped API and does not change proposal or execution authority.

## Next acceptance

Trace the local KPI and Fabric evidence loop into the exact Atlas Watchlist observation and reviewed source claim where the records genuinely share a provenance reference. Do not infer a link when the source record is absent; represent unavailable lineage as unknown. The persistent goal remains active.
