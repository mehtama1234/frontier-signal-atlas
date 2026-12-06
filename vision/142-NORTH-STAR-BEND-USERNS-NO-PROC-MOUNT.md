# Bend 142: Run the lab in a user namespace without procfs

## Hosted findings

Workflow `47654775163` showed the host denies both bounding-set reductions and supplementary-group clearing after Bubblewrap sets `NoNewPrivs`. The earlier user-namespace attempt failed specifically while Bubblewrap mounted `/proc`.

## Change

The sandbox now creates a fresh user namespace and maps the final Python process to UID/GID 65534 before execution. Bubblewrap drops all capabilities at the final exec, disables further nested user namespaces, and leaves `/proc` as an empty directory rather than attempting the denied procfs mount. The trusted launcher no longer performs an identity or capability transition; it only applies its process limit and runs the staged lab after the readiness handshake.

The boundary probe uses `capget` and `PR_CAPBSET_READ` rather than `/proc/self/status`. It checks identity, groups, all four capability sets, `NoNewPrivs`, hidden procfs and host paths, scratch-only writes, filesystem/network isolation, and limits.

## Local evidence

- Focused worker command and sandbox tests: **2 passed**.
- Full backend and frozen experiment suite: **250 passed, 22 skipped**.
- `make validate`, Compose config parsing, Python compilation, and `git diff --check`: passed.
- Actual worker boundary fixture executed locally through Bubblewrap: UID/GID 65534, supplementary groups empty, all capability sets empty including bounding, `NoNewPrivs=1`, `/proc` hidden, read-only filesystem, scratch-only writes, resource limits, and network isolation all passed.
- Hosted Compose boundary verification: pending.

The first hosted attempt reached the worker but failed its group-count assertion: the runner reports multiple supplementary-group entries, all mapped to GID 65534. Bend 143 accepts only an empty list or entries equal to the sandbox GID.

## Acceptance

The fresh hosted Compose smoke must confirm the same worker boundary and complete its backup/recovery checks. The persistent platform goal remains active.
