# Bend 145: Include the Python prefix library path

## Finding

Hosted workflow `47658972848` started the user-namespace sandbox after the proc-sysctl workaround, but the dynamic loader could not find `libpython3.12.so.1.0`. The Python prefix is mounted read-only; the loader still needs its `lib` directory explicitly on `LD_LIBRARY_PATH` after the UID/GID mapping.

## Change

The sandbox now sets `LD_LIBRARY_PATH` to `<python-prefix>/lib:/opt/postgres-client/lib`, keeping both the Python shared library and PostgreSQL client dependencies available inside the minimal mount tree. The prefix path is derived from the interpreter rather than tied to one image layout.

## Validation

- Focused worker command and sandbox tests: pending.
- Actual worker boundary probe: pending.
- Hosted Compose boundary check: pending.

## Acceptance

The hosted worker must start as UID/GID 65534 with all capability sets empty, `NoNewPrivs=1`, hidden `/proc`, and all filesystem/network/resource constraints verified. The persistent goal remains active.
