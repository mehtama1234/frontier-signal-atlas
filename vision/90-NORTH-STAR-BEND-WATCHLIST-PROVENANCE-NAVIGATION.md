# Bend 90 — Inspect provenance attached to a Watchlist observation

## North-star connection

An Atlas candidate observation may carry an authenticated link to a completed AgentOS plan-review run and an accepted Meaning Review. Operators could read those IDs and digests, but the observation card did not open the linked records. Reviewers had to manually transfer identifiers between Atlas and AgentOS.

## Shipped locally

- Candidate cards link to their tenant-verified AgentOS source run, and to its matching replay when one is present.
- An attached accepted Meaning Review opens its exact source theme in the Meaning Review panel.
- The tenant-scoped observation API exposes the validated review's theme ID for in-app navigation. Frozen publication proposal payloads retain their existing versioned review-link shape.
- Cards without attached AgentOS or Meaning Review provenance say so explicitly; candidate evidence remains unverified.
- Browser coverage creates a tenant-owned observation with a completed plan-review run and accepted review, navigates to both records, and checks isolation and exact deep links.

## Validation and limits

`make e2e` passes all six surfaces with zero console, page, or HTTP errors. `make north-star-e2e` passes (1 passed), covering the source review, AgentOS run/replay, observation, and frozen proposal contract. Synthetic observation evidence remains synthetic; navigation does not promote it or attest external truth.

## Next acceptance

Continue from the Meaning Review theme to the exact immutable review event and source bytes, then into the frozen tenant-scoped Watchlist proposal that includes this observation. Keep canonical publication behind human review and merge. The persistent goal remains active.
