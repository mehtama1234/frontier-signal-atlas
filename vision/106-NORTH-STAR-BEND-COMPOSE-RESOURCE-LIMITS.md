# North Star Bend 106: Bound local Compose resource use

## Why this bend

The supported local stack had no explicit CPU, memory, or swap ceilings. A busy service or runaway process could consume resources needed by the other parts of the local workflow and its tests.

## Shipped

- PostgreSQL, Redis, backend, and frontend each have explicit Compose CPU, memory, and swap limits.
- The runtime verifier now checks Docker's applied `NanoCpus`, `Memory`, and `MemorySwap` values for every service against the local policy.
- Regression coverage verifies all supported service limits and rejects a declaration that Docker did not enforce.

## Validation

The focused Compose security tests pass (`10 passed`). `make -C platform validate`, `docker compose -f platform/docker-compose.yml config --quiet`, and `git diff --check` pass. The live verifier confirmed Docker applied the configured CPU, memory, and swap ceilings to all four services in the locally running stack. Hosted workflow confirmation remains pending.

## Limits

These caps are development defaults. They do not represent workload capacity tests, production sizing, service-level objectives, or a dedicated host-level lab worker identity. Production deployments need independently chosen quotas and validation on their target cgroup/runtime configuration.

## Acceptance

- All four local Compose services declare CPU, memory, and swap limits.
- The hosted smoke verifies the runtime values are active.
- A service without an applied limit fails verification.
