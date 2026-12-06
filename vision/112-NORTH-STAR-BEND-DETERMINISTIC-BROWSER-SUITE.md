# North Star Bend 112: Restore the deterministic seven-surface browser suite

The E2E browser suite exercised the AgentOS human-approval flow through `research-paper-to-mml`, whose `lab_check` step called the host sandbox directly. This made a UI/gate test depend on bubblewrap being available in the test host; when it was absent, the run halted before the human gate and later surfaces never ran.

## Implementation

- The isolated E2E app now supplies a deterministic `agent_dag.execute` adapter for the AgentOS lab-check step. Its result labels itself `deterministic_local_lab_simulation` and states that no sandbox execution occurred.
- The E2E harness keeps `LAB_WORKER_URL` and its token unset to verify the Operations not-configured path. Real sandbox execution remains independently covered by worker and Compose smoke tests.
- Browser tests now check the Operations worker status and Labs recovery link before AgentOS, and the existing seven-surface run proceeds through the human gate and full same-rule KPI/Fabric resolution journey.
- The Labs test deliberately injects one worker 429, asserts its `Retry-After`, history, and successful retry, then removes the matching HTTP response and Chromium's exact console echo from the error list. Other console/network errors remain failures.

## Validation evidence

- `make e2e`: **all seven surfaces passed** with zero console errors, page errors, or unexpected HTTP errors.
- The browser verified Labs backpressure/history, Operations worker state and recovery link, AgentOS approval and cancellation, and the reopened KPI-to-Fabric-plan-to-resolution flow.
- Frontend production build/type checks pass.
- Earlier focused Operations/worker tests: 9 passed; repository and Compose validation passed.

## Limits

The synthetic E2E lab adapter proves the AgentOS API/UI review flow, not filesystem or namespace isolation. The browser harness does not run an actual sandboxed lab; the dedicated worker security tests and Compose smoke remain the evidence for that boundary. The health check remains an instantaneous local process snapshot, not a service-level guarantee.

## Acceptance map

- [x] Seven-surface Playwright suite passes on a fresh temporary SQLite database.
- [x] Intentional lab-worker 429 is only classified as expected after the response and successful retry are asserted.
- [x] E2E human-gate and Operations flows do not depend on host bubblewrap availability.
- [x] Synthetic lab-check evidence remains explicitly labeled and separate from real worker isolation tests.
- [ ] Durable queueing and lease recovery replace process-local lab admission for deployments requiring worker restart recovery.

The full local browser flow is green again, while sandbox isolation remains validated through its dedicated path. The persistent platform goal stays active for durable worker queue recovery and the other open end-state gates.
