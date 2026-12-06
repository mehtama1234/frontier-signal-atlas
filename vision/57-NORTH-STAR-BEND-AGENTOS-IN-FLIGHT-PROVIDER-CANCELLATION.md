# Bend 57 — AgentOS in-flight provider cancellation

## North Star

An operator's durable AgentOS cancellation request should interrupt the local
provider transport while an external HTTP call is waiting, release the worker,
and leave an auditable record without retrying uncertain work. Cancellation of
the local connection does not prove that a remote provider stopped processing
or billing.

## Design constraints

- Keep the persisted cancellation request and mapped requester as the source of
  truth; poll it from the active worker during the provider wait.
- Run provider HTTP in a terminable local process so cancellation does not rely
  on unsafe cross-thread socket closure.
- On cancellation, mark the run aborted, record the reserved attempt as locally
  terminated with remote outcome unknown, and do not use fallback output or
  automatically repeat the request.
- If a worker dies after reservation, retain existing recovery escalation and
  preserve an already-aborted run.
- Preserve request timeout, provider-call ceilings, append-only audit records,
  tenant scoping, and existing deterministic local adapters.
- Do not claim remote cancellation, spend avoidance, or provider-side refunds.

## Acceptance

- A cancellation requested during a blocked local HTTP provider call ends the
  local wait within the documented polling/termination bound and releases the
  AgentOS worker slot.
- The run is `aborted`; its attempt and result audit record the cancellation
  and explicitly leave remote completion unknown.
- The provider response is not checkpointed, no later DAG steps run, and no
  fallback/retry is issued for the uncertain call.
- Cancellation before a call still prevents the call; cancellation after a
  completed call remains recorded before checkpointing.
- PostgreSQL worker recovery does not replace an aborted run with a generic
  halt after cancellation.
- Operator docs describe the behavior and external-provider uncertainty.
- Local focused/full validation and hosted Studio, PostgreSQL recovery, and
  Playwright pass.

## Status

Implementation is complete locally. A subprocess-backed HTTP transport polls durable cancellation every 100 ms, terminates locally with a one-second graceful window, records an immutable cancellation result with remote outcome unknown, and preserves the aborted state through job finalization/recovery. Local validation passes: focused AgentOS/router/job tests (38 passed) and the full backend suite (178 passed, 12 skipped); the production frontend build passes. Hosted workflow 47570643234 passed Studio/backend and frontend build, PostgreSQL recovery, and Playwright. No claim is made that remote provider work or billing stops.
