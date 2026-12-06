# Bend 58 — AgentOS operator cancellation UI

## North Star

An operator with the owning tenant's `agent.cancel` capability can inspect a
running AgentOS job, request cancellation from its detail view, and see the
durable request and terminal outcome in the same screen. The existing API
continues to enforce tenant ownership and capability; the browser never holds
the global operator token.

## Repository evidence

The AgentOS API already has a tenant-scoped cancellation endpoint and the
reviewer policy defines `agent.cancel`. Run detail reports cancellation
requester/time. The Studio AgentOS page has no cancellation affordance or
pending-state display, so operators must leave the product surface to act.

## Acceptance

- Run detail reports whether the authenticated principal has `agent.cancel`;
  it does not trust a caller-supplied role or tenant.
- The AgentOS page shows a clear confirmation step only for a running run when
  the current authenticated principal has the capability.
- Requesting cancellation calls the existing tenant-scoped API with the
  browser's reviewer credential, shows who requested it, and refreshes through
  `aborted` without implying that remote provider work or billing stopped.
- A principal without `agent.cancel` sees no control and cannot bypass the API
  gate. Other tenants cannot inspect or cancel the run.
- Browser E2E uses a slow local provider adapter to exercise cancellation while
  a request is in flight; backend, frontend, and hosted validation pass.

## Status

Implemented locally. Run detail returns capability-derived `can_cancel`, the
AgentOS page offers a confirmation step and displays request attribution, and
the API remains the authority for tenant/capability enforcement. Operator
documentation describes the browser credential boundary and remote-outcome
uncertainty.

Validation: the full backend suite passes (179 passed, 12 PostgreSQL-only
skipped); the frontend production build passes; and the six-surface browser E2E
passes with zero console, page, or HTTP errors. Its local OpenAI-compatible stub
held an in-flight request while the browser requested cancellation, then the
screen showed the actor and `aborted` result. Hosted workflow 47572450963 passed
Studio/backend and frontend build, PostgreSQL migration/restart recovery, and
Playwright E2E.
