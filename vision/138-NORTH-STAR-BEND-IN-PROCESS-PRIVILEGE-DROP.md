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
- Hosted worker verification: pending for this bend. Acceptance requires the Compose smoke to confirm the worker process runs as UID/GID 65534 with zero capability sets while preserving mount, network, and resource restrictions.

## Limits and next step

The in-process privilege transition has only been validated by local launcher regressions so far. A hosted runtime may still reject the transition; if it does, use the bounded diagnostic to identify the specific kernel/container constraint and choose a supported isolation design. The persistent platform goal remains active.
