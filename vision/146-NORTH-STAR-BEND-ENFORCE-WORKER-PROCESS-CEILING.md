# Bend 146: Enforce the worker process ceiling

## Finding

Hosted run `47659840620` loaded and ran the sandbox boundary probe after Bend 145. Its only failed assertion was process enforcement: the worker reports `RLIMIT_NPROC=32`, but the hosted kernel allowed 40 forks for UID 65534 inside the user namespace. A visible rlimit is not evidence that the kernel enforces it.

## Change

Compose now sets `pids_limit: 40` on the dedicated lab-worker container. This is a kernel-backed ceiling around the worker process tree and therefore limits aggregate worker processes (including concurrent jobs) even where `RLIMIT_NPROC` is ineffective. The boundary probe attempts 80 forks and requires `EAGAIN`; `make validate` guards the Compose ceiling so it cannot silently disappear. `RLIMIT_NPROC=32` remains as a narrower per-UID limit where supported.

This supplies a hard aggregate limit for the isolated worker service. It does not claim an independently allocated 32-process cgroup per job; per-job kernel cgroups remain a later hardening step if worker concurrency is raised beyond one.

## Validation

- Focused sandbox command tests: 2 passed.
- Full local backend and frozen experiment suite: 250 passed, 22 skipped; `make build`, `make north-star-e2e` (1 passed), `make validate`, Compose config parsing, Python compilation, and `git diff --check` passed.
- Hosted workflow `47660742906` passed Studio, PostgreSQL recovery, full-stack Playwright, and Compose smoke. The Compose boundary probe passed inside the running deployment, confirming excess forks are rejected under the worker's pids ceiling and the other sandbox assertions remain true.
- The North Star lifecycle test passed locally (`make north-star-e2e`: 1 passed).

## Acceptance

The hosted probe demonstrates the worker starts as UID/GID 65534, capability sets are empty, `NoNewPrivs=1`, `/proc` and host paths are hidden, filesystem/network limits hold, and the kernel refuses excess process creation. The limit applies to the dedicated worker cgroup as a whole; per-job cgroup allocation remains a future scaling hardening item if concurrency is raised. This closes the latest Gate F acceptance gap; the complete Gates A–F program is recorded in the charter. The persistent goal remains active until its final acceptance check is recorded.
