# North Star Bend 111: Expose lab worker health and recovery in Operations

Bend 110 made lab attempts durable and inspectable in the Labs view. Operators still had to infer whether the dedicated worker was reachable or merely not configured, and had no Operations summary of lab failures that belonged to their tenant.

## Implementation

- The worker's private health route now reports whether its one-process admission gate is available or busy, the active count, and the local concurrency scope.
- The tenant-scoped Operations summary probes the configured private worker health endpoint with a short timeout. It reports `healthy`, `unavailable`, `misconfigured`, or `not_configured` without returning the endpoint URL, token, or exception text.
- Operations groups the requesting tenant's recent append-only lab lifecycle events, projects stale attempts as interrupted, summarizes outcomes, and shows recent issues with safe reason strings.
- The dashboard links directly to Labs for attempt details and a retry path. It labels the direct sandbox fallback as lacking a shared admission gate when no dedicated worker URL is configured.
- The browser fixture explicitly disables the dedicated worker and verifies the unconfigured message and recovery link.

## Validation evidence

- Focused Operations and worker API tests: 9 passed. Coverage includes health/admission metadata, tenant-specific attempt counts, unconfigured and unavailable worker states, and URL/token redaction.
- Frontend production build and TypeScript checks passed.
- `make e2e` passed the Labs retry/history browser flow and the new Operations worker-status/recovery-link browser check. The complete suite later timed out in the AgentOS human-gate scenario while waiting for its approval button; Operations' broader existing end-to-end scenario did not run.
- Compose and repository validation pass.

## Limits

The health response is a point-in-time local process snapshot. A successful probe is not an SLO, durable queue, cross-replica view, or guarantee the next run will start. Attempt summaries contain up to the latest 500 tenant lifecycle events. Recovery is linked through Labs, where operators can inspect history and retry; Operations does not restart containers or alter lifecycle records.

## Acceptance map

- [x] Worker health reports local admission and active capacity without credentials.
- [x] Operations probes the configured private endpoint and degrades safely if it is unavailable.
- [x] Recent lab outcomes and attention items are tenant-filtered.
- [x] Operator can navigate from Operations to inspect or retry via Labs.
- [ ] AgentOS human-gate browser flow passes as part of the complete suite.
- [ ] A production deployment supplies an independently validated worker health, queue, and recovery contract.

Operators can now distinguish worker reachability from individual lab failures using the existing review-safe recovery path. The persistent platform goal remains active.
