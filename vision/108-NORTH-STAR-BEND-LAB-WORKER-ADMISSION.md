# North Star Bend 108: Bound concurrent lab execution

Bend 107 made one sandboxed lab run work end to end through the supported Compose stack. Per-process CPU, memory, process-count, and wall-time limits still left a capacity gap: several simultaneous jobs could each consume most of the worker's memory ceiling. This bend adds explicit admission control to the single-worker local deployment.

## Implementation

- The worker admits one lab execution at a time with a nonblocking process-local lock. It validates the token and source path first, then rejects concurrent work with HTTP 429 and `Retry-After: 1` before spawning a process.
- The backend preserves the worker's 429 response and retry hint. Other worker failures retain the existing safe status mapping.
- The worker lock releases in a `finally` path when sandbox execution succeeds or raises.
- The persistent acceptance map now distinguishes this local single-worker capacity guarantee from production distributed scheduling and host-level sandbox identity.

## Validation evidence

- Focused worker, Compose isolation, and local bootstrap suites: 21 passed.
- `make -C platform validate`, Compose configuration, and `git diff --check`: passed.
- Bend 107's built-worker sandbox regression and authenticated Compose lab smoke remain the end-to-end evidence for the unchanged sandbox execution path.

## Limits

This is an in-memory gate for the supported single-process Compose worker. It does not coordinate multiple worker replicas or persist accepted jobs across restarts; AgentOS durable execution remains the path for restart-safe DAG work. A busy lab request is rejected before execution and must be retried by the caller. Production still needs deployment-specific worker identity, syscall/network policy, and capacity sizing.

## Acceptance map

- [x] A second concurrent request is rejected before launching another sandbox process.
- [x] The API returns HTTP 429 with a retry hint and the backend preserves that response.
- [x] The execution lock is released after a completed job or an exception.
- [ ] A distributed deployment uses a durable, explicitly sized queue and admission policy rather than this local process lock.

The local resource multiplication gap is closed for the supported Compose topology. The persistent platform goal stays active for the remaining closed-loop, operator, and deployment gates.
