# Signal-Desk Platform Handoff

Use this note to continue work on the Signal-Desk platform without replaying completed work. The canonical long-range requirements are in [`14-PERSISTENT-PLATFORM-END-STATE.md`](14-PERSISTENT-PLATFORM-END-STATE.md); the user-facing journey contract is in [`platform/frontend/PRODUCT-EXPERIENCE.md`](../platform/frontend/PRODUCT-EXPERIENCE.md).

## Repository and product

- Repository: `mehtama1234/frontier-signal-atlas` (`/workspace/frontier-signal-atlas` in this environment).
- Signal-Desk Studio frontend and backend are in this same repository under `platform/frontend` and `platform/backend`; there is no separate `signal-desk-ui` repository required for the current Studio.
- This is an evidence-first research and operations platform. AtlasOS manages source-pinned research, claims, reviews, and Watchlist proposals; FabricOS models resource/serving plans; AgentOS runs bounded, verifier-gated jobs; Labs provides reproducible local experiments; Operations handles queue health, recovery, audits, outcomes, and provenance.
- The intended loop is **source → evidence → human review → bounded plan → authorized run → verified outcome → follow-up or publication**. Each transition is tenant-scoped, linked to its exact backend record, and must preserve independent human gates.

## Product rules that must survive future changes

1. Draft claims stay gated until an authorized human Meaning Review. A review, simulation, integrity check, operator observation, or proposal does not itself establish scientific truth.
2. Proposals are deterministic and reviewable; a person reviews and merges repository changes. The application must not silently promote claims or rewrite canonical truth.
3. Simulated, locally measured, hardware-measured, and operator-reported data remain clearly distinct. Never upgrade the evidence label for convenience.
4. Resource estimates are labeled, bounded by declared policy, and never silently become execution authorization.
5. Tenant isolation, immutable actor attribution, append-only audit history, hash verification, independent review, cancellation/recovery boundaries, and least privilege are product behavior, not implementation details to remove.
6. External identity, provider, private-repository, or accelerator integrations must remain optional for the core local lifecycle. Keep secrets out of git.

## What is already implemented

The backend has a broad, tenant-scoped capability surface: source and evidence cataloging; Meaning Review and Watchlist proposal/delivery ledgers; Decision Desk comparisons, outcomes, and blind review; Fabric simulations and plan reviews; durable AgentOS jobs, gates, cancellation, replay, immutable event ledgers and resource bounds; queued/recoverable Labs executions with replay/disposition and audit packets; Operations summaries, queue controls, recovery, KPI and provenance workflows; encrypted backup/restore tooling; and local Compose setup with private dev principals. See `platform/backend/README.md`, `platform/README.md`, backend routers/models/migrations, and the end-state charter for the exact API contracts and limitations.

The Next.js Studio already has the principal workspaces and user journeys: `/overview`, `/atlas`, `/evidence`, `/blind`, `/fabric`, `/agents`, `/labs`, `/operations`, and `/` for Decision Desk. It has a shared shell, in-memory reviewer token validated against backend identity, tenant-aware data refresh, accessible loading/error/empty states, retryable requests, responsive layouts, URL-backed filters and record deep links, and workflow transitions across workspaces. The journey contract describes details and acceptance criteria.

Frontend progress merged immediately before this handoff:

- PR #79 connected Atlas theme evidence to its associated repository lab.
- PR #80 made Overview flywheel run and signal records navigable.
- PR #81 made Decision Desk runs shareable and history/back/forward navigable, including Overview and AgentOS links.
- The hosted Studio workflow passed after those merges: backend/build, PostgreSQL recovery, full-stack Playwright, and Compose smoke.

This handoff itself was added alongside a small follow-up fixing AgentOS's authenticated live event stream; verify its final git/PR state before treating that last change as merged.

## Most recent merged UI/API increment

AgentOS detail polling used the workspace bearer token, but native browser `EventSource` cannot set the `Authorization` header. That left the live stream at `/api/v1/departments/runs/{id}/stream` unauthenticated and made polling obscure the broken timeline. PR [#82](https://github.com/mehtama1234/frontier-signal-atlas/pull/82) replaced it with an abortable authenticated fetch-based SSE reader in `platform/frontend/src/lib/api.ts`, consumes the existing `message` and `settled` events, and closes the stream when the run settles or the screen changes. The browser regression verifies the reviewer bearer token and cancellation while the stream is live. Production build, all nine route checks and seven full-stack surfaces passed locally; hosted Studio, PostgreSQL recovery, Playwright and Compose checks passed. PR #82 is merged to `main` as `bf54cb7`.

## Continue from here

1. Check `git status`, `git log`, remote PRs, and hosted workflow status first. Do not recreate the already merged #79–#81 work.
2. Complete the authenticated SSE follow-up above if it is still in progress. Verify the request sends the reviewer bearer token, event updates reach the run UI, and the stream stops on completion/navigation. Run the build and `make -C platform e2e`.
3. Review the full experience against `platform/frontend/PRODUCT-EXPERIENCE.md`: map every major API capability to a user task, test end-to-end interactions rather than isolated static screens, and prioritize gaps in the source-to-review-to-plan-to-run-to-outcome loop.
4. Use the existing GitHub workflow `.github/workflows/studio.yml` and `platform/Makefile` targets for authoritative checks. Keep increments small, evidenced, and merged to `main`; document unverified or host-specific claims accurately.
5. Keep the persistent goal active until the core journeys are reliable and the experience is coherent across desktop/mobile, keyboard, API failures, tenant changes, and recovery. Do not claim production identity, real hardware validation, production SLOs, or scientific validation from local synthetic tests.

Useful local commands:

```bash
npm --prefix platform/frontend run build
make -C platform e2e
make -C platform test
make -C platform validate
make -C platform north-star-e2e
```

Start with the narrower relevant check, then run the full clean-checkout workflow for release decisions. Hosted Compose and PostgreSQL checks are required when a change affects sandbox boundaries, migrations, recovery, or cross-process behavior.
