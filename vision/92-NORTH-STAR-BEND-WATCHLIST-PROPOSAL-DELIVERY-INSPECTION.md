# Bend 92 — Inspect tenant Watchlist proposal delivery history

## Goal

Extend the frozen proposal view into an inspectable publication lifecycle. Operators should be able to tell whether the immutable Watchlist candidate set has merely been queued, validated locally, reported as published, or has an associated CI observation, while preserving the distinction between an operator report and authenticated GitHub evidence.

## Implementation

- Atlas proposal inspection reads the existing tenant-scoped publication delivery event endpoint.
- The view reports each event's status, CI status, branch, mapped recorder, timestamp, changed paths, optional commit/PR URL, and verified event digest.
- Empty history explicitly says no validation or publication report has been recorded; `queued_for_local_pr` is not presented as publication.
- Browser coverage appends a validated event against the frozen snapshot, confirms its digest and actor in the owner UI, and verifies a second tenant receives 404 for the event history.

## Validation and evidence

`make -C platform e2e` passes all six surfaces with zero console, page, or HTTP errors, including the report write, owner inspection, event digest/actor, and cross-tenant 404 checks. Hosted workflow validation is pending. Delivery events remain append-only and digest checked by the existing API. An operator-reported publisher result is not represented as an authenticated CI event; only signed webhook observations qualify as authenticated CI.

## Remaining north-star work

Continue the tenant-safe Atlas → FabricOS → AgentOS feedback loop through independently reviewed plan, simulation, measurement, and resolution gates. A local publisher report is not a GitHub merge or canonical factual promotion. Real provider, identity, live KPI, and hardware evidence still require external validation.
