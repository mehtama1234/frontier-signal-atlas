# Bend 144: Remove the read-only user-namespace sysctl dependency

## Finding

Hosted workflow `47658163179` passed the Studio suite after Bend 143, but Compose worker startup failed before Python execution. Bubblewrap's optional `--disable-userns` path tried to open `/proc/sys/user/max_user_namespaces` through the container's read-only proc mount.

## Change

The sandbox no longer requests Bubblewrap's nested-userns restriction. It still creates the dedicated outer user namespace, maps the final process to UID/GID 65534, drops all capabilities at exec, sets `NoNewPrivs`, isolates network/PID/IPC/UTS namespaces, hides `/proc`, and keeps the runtime read-only with bounded scratch. Nested user namespaces stay within the outer isolated namespace and cannot gain capabilities over the parent.

## Validation

- Hosted backend suite on the previous commit: passed.
- Hosted Compose verification after removing the flag: pending.
- Local full-suite evidence on the user-namespace implementation: **250 passed, 22 skipped**.

## Acceptance

Hosted workflow `47658972848` moved past the proc sysctl error but the final Python loader could not find `libpython3.12.so.1.0` with the sparse readonly mounts. A local reproduction showed the loader succeeds once `<python-prefix>/lib` is added to `LD_LIBRARY_PATH`. Bend 145 adds that runtime path. The persistent goal remains active.
