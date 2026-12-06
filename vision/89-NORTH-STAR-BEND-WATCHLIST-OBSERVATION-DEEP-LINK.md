# Bend 89 — Deep-link to an exact Watchlist observation

## North-star connection

After navigating from AgentOS to an Atlas signal, operators need to inspect the exact tenant-owned candidate observation behind a decision or proposal. A signal can have many candidate observations over time, so landing on the signal alone is not enough for evidence review.

## Shipped locally

- Candidate observations expose stable IDs in Atlas.
- The existing observation deep link selects the Watchlist view, filters to the exact observation through the tenant-scoped API, and scrolls the matching record into view when loaded.
- Browser coverage follows the real Atlas observation creation path, verifies a second tenant cannot read the record, then opens the observation deep link and confirms the exact single card and evidence text.

## Validation and limits

The frontend production build and `make e2e` pass all six surfaces with zero console, page, or HTTP errors. Tenant isolation is also asserted against the authenticated observation API. Candidate evidence remains unverified until its required Meaning Review, and does not change the shared Watchlist signal status.

## Next acceptance

Make the observation card’s existing authenticated source-run and accepted Meaning Review provenance directly inspectable, with unknown or absent links shown honestly. Keep frozen publication proposals tenant-scoped and digest-pinned. The persistent goal remains active.
