# Bend 86 — Navigate benchmark evidence to its Fabric plan

## North-star connection

A pinned local benchmark is produced by a selected candidate in a reviewed Fabric replan. Inspection should let an operator trace the measured result back to the proposal and the plan meaning, simulation, and measurement gates that authorized it. Showing only the plan identifier made that source relationship hard to follow.

## Shipped locally

- When a tenant-scoped benchmark references its follow-up proposal, the Operations benchmark card links directly to that proposal’s exact card.
- That target retains the digest-pinned plan, independent Plan Meaning Review, simulation authorization and result, and separate measurement authorization needed to assess the benchmark context.
- Browser coverage follows a resolution to its benchmark and then to the exact proposal card, verifying both page anchors resolve uniquely while the persisted lifecycle proceeds through resolution.

## Validation and limits

The frontend production build and `make e2e` pass. All six surfaces report zero console, page, or HTTP errors. The plan card is reached from tenant-scoped benchmark data already validated by the API. The linked timing remains local planner evidence, not a hardware or public KPI result. Hosted validation is pending.

## Next acceptance

Continue evidence navigation toward the exact Atlas source and Watchlist observation that led into a Fabric plan. Preserve hashes, tenant ownership, source class, and human review gates across each transition. The persistent goal remains active.
