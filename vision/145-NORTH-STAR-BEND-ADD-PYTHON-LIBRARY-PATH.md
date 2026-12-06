# Bend 145: Include the Python prefix library path

## Finding

Hosted workflow `47658972848` started the user-namespace sandbox after the proc-sysctl workaround, but the dynamic loader could not find `libpython3.12.so.1.0`. The Python prefix is mounted read-only; the loader still needs its `lib` directory explicitly on `LD_LIBRARY_PATH` after the UID/GID mapping.

## Change

The sandbox now sets `LD_LIBRARY_PATH` to `<python-prefix>/lib:/opt/postgres-client/lib`, keeping both the Python shared library and PostgreSQL client dependencies available inside the minimal mount tree. The prefix path is derived from the interpreter rather than tied to one image layout.

## Validation

- The host sandbox command tests and actual local worker probe passed on the local namespace-capable host.
- `make validate`, Compose configuration parsing, Python compilation, and `git diff --check` passed.
- Hosted Compose verification on `e213d1d` started the worker successfully and reported `process_limit_enforced: false`; other measured sandbox fields passed.

## Acceptance

The loader issue is closed. Hosted run `47660742906` confirms Python loads and the worker boundary passes with Bend 146's kernel process ceiling; see [Bend 146](146-NORTH-STAR-BEND-ENFORCE-WORKER-PROCESS-CEILING.md). The persistent goal remains active.
