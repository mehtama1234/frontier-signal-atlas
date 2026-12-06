# Bend 91 — Inspect frozen Watchlist proposals

## Goal

Continue the AtlasOS → FabricOS → AgentOS operator loop by making its frozen Watchlist candidate artifact inspectable after creation. An operator can reopen a tenant-owned proposal, see its snapshot, payload, and record digests, inspect each included observation, and follow the already-recorded review and AgentOS provenance. The immutable proposal API remains the source of truth; the browser does not rewrite the frozen payload.

## Implementation

- Atlas lists recent proposals returned by the authenticated tenant-scoped API and opens each proposal at `?proposal=<id>`.
- Proposal detail is fetched by ID through the tenant-scoped endpoint and displays the frozen digests, base revision, creator, status, and included entries.
- Each entry links to the exact candidate observation and source AgentOS run; any accepted Meaning Review attribution is displayed beside the entry without changing the frozen payload.
- Creating a proposal opens its inspectable detail view and adds the proposal ID to the page URL.
- Browser coverage freezes one candidate, reloads its proposal using the deep link, follows its observation link, and verifies a second tenant receives 404 for the same proposal.

## Validation and evidence

`make -C platform e2e` passes all six surfaces with zero console, page, or HTTP errors. The browser fixture now selects a Watchlist signal only when its Atlas theme is present in the seeded dataset, avoiding a prior hosted-only fixture mismatch. Hosted validation of this bend is pending. The proposal remains `queued_for_local_pr`; inspection does not approve publication or merge a PR. Candidate evidence classes and external source verification retain their existing status.

## Remaining north-star work

Continue the review-to-meaning-to-Fabric replan path, separately authorized simulation and measurement, and newly reviewed resolution. Expand operator inspection to show proposal delivery/review lifecycle where supported, and retain tenant isolation and immutable digest verification at each read. Identity-provider, live KPI, and hardware claims remain unverified until backed by external evidence.
