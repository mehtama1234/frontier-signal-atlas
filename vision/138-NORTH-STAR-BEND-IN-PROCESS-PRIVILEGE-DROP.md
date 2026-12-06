# Bend 138: Drop lab worker privileges in-process

## Goal

Close the hosted lab worker identity boundary without relying on a separate `setpriv` exec after Bubblewrap has enabled `NoNewPrivs`.

## Change

The trusted Python bootstrap records bounded pre-drop diagnostics, drops every capability from the bounding set, clears supplementary groups, switches to UID/GID 65534, clears effective/permitted/inheritable capability sets, enables `NoNewPrivs`, and applies the process limit before loading the lab. The lab source remains staged read-only and the worker retains the existing private network and filesystem controls. The bootstrap waits for the runner's existing readiness handshake before executing lab code.

## Evidence

- Full backend suite: **249 passed, 23 skipped**.
- `make validate`: passed.
- `docker compose config --quiet`: passed.
- `python3 -m compileall -q backend/app backend/tests`: passed.
- `git diff --check`: passed.
- Hosted workflow `47652719517` passed Studio tests, the measurement re-grade, frontend build, and PostgreSQL recovery, but the Compose boundary probe failed before UID/GID transition when `PR_CAPBSET_DROP` returned `EPERM` for capability 0, already absent from the inherited bounding set. Bend 139 skips absent bits; the next hosted run still returned `EPERM` for a present bit, so Bend 140 adds the attempted number and credential masks to the bounded error.

## Limits and next step

The in-process privilege transition has not yet reached its UID/GID step in hosted Compose. The final boundary is still open and must be verified by the worker probe; the persistent platform goal remains active.
