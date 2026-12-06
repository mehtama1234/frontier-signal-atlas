# North Star Bend 109: Make lab-worker backpressure operable in Studio

Bend 108 bounded sandbox concurrency and returned `429 Retry-After` when the local worker was busy. Studio previously displayed a generic request error, leaving the operator to guess when and how to retry.

## Implementation

- The shared API client now retains HTTP status and `Retry-After` metadata in `ApiRequestError`.
- The Labs view recognizes worker-busy responses, bounds the displayed wait to 1–60 seconds, preserves the selected lab and current reviewer session, and enables an explicit retry after the wait.
- Other failures continue to show their error and do not expose a retry action that would imply safe retryability.
- The browser regression forces one synthetic 429 response followed by a successful synthetic response. It verifies the disabled countdown, retry becoming available, and the resulting execution display.

## Validation evidence

- `make e2e` built the production frontend and passed the new live browser flow through `/labs`: busy response, retry delay, selected-lab retry, and displayed result.
- The full seven-surface browser run subsequently timed out in the existing AgentOS human-gate flow waiting for “Approve human gate”; therefore the overall E2E suite did not pass.
- Bend 108's worker admission and lock-release unit regressions remain part of its focused 21-test validation. Frontend compilation and type checking passed in the production build.

## Limits

This UI handles a rejected request from the supported single-worker Compose profile. It does not queue the job, survive refresh with pending state, or coordinate across worker replicas. HTTP `Retry-After` is treated as a bounded number of seconds; the current worker emits that format. The browser fixture uses synthetic responses and does not claim live concurrent load was exercised here.

## Acceptance map

- [x] Worker 429 status and retry hint are available to the frontend.
- [x] Operator sees a retryable busy state and can retry the selected lab after the hint.
- [x] Browser regression verifies retry succeeds and renders the result.
- [ ] Lab execution lifecycle is durable and inspectable after refresh or worker restart.
- [ ] Full seven-surface E2E run passes end to end.

The local operator can recover from transient single-worker saturation in the UI. The persistent platform goal remains active for durable execution history and the other remaining end-state gates.
