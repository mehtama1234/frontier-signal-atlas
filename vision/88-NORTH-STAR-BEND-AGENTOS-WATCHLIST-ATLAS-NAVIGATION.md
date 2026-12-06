# Bend 88 — Navigate AgentOS Watchlist audits to Atlas signals

## North-star connection

AgentOS records a verified Watchlist audit with the signal identifiers it considered. Operators could inspect those identifiers in the run history, but had to navigate to Atlas and find each signal manually. The cross-platform loop should preserve a direct path from durable execution history to the exact catalog item under review.

## Shipped locally

- Watchlist signal identifiers in AgentOS audit history are links into Atlas.
- Atlas accepts a `signal` deep link, selects the Watchlist tab, and preselects the referenced signal in its evaluator.
- Browser coverage launches a persisted tenant-owned `2027-watchlist-audit` run, opens its exact signal from the verified run detail, and confirms Atlas selected that signal.

## Validation and limits

`make e2e` passes all six surfaces with zero console, page, or HTTP errors. Hosted workflow `47602653801` also passed Studio/backend, PostgreSQL recovery, and Playwright on `f1c21e0`. The link comes from an AgentOS audit event and lands on an existing Watchlist catalog signal. This joins operator navigation; it does not verify the external truth or provenance of a source observation.

## Next acceptance

From a selected Watchlist signal, navigate to its exact candidate observation and any attached meaning review, source run, and frozen proposal. Preserve tenant filtering and keep absent or unverified provenance explicit. The persistent goal remains active.
