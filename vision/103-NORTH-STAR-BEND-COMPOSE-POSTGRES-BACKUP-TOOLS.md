# North Star Bend 103: Operate encrypted PostgreSQL backups in Compose

## Why this bend

The encrypted backup adapter and PostgreSQL 16 recovery tests existed, but the supported backend container did not include `pg_dump` or `pg_restore`. As a result, the Compose deployment could not run the backup operation it documented, despite host-side integration coverage.

## Shipped

- The backend image copies PostgreSQL 16 `pg_dump` and `pg_restore`, plus their shared runtime libraries, from the Debian Trixie PostgreSQL 16 image into the matching Python 3.12 Trixie runtime.
- The image build checks that both clients report major version 16, matching the Compose PostgreSQL service and the adapter's major-version requirement.
- The Compose smoke creates and verifies a database backup from inside the running backend container, using the privately generated `local-v1` encryption key.
- The smoke asserts the backup contains only `database.enc` and `manifest.json`, and that the manifest identifies the active key.

## Validation

- The backend image builds with a temporary Dockerfile overlay that mounts the workspace CA as a BuildKit secret for pip. Neither the CA nor the overlay is stored in the repository or image. Both copied tools execute as PostgreSQL 16.16.
- The full Compose stack starts with the repository Dockerfiles plus temporary CA-only RUN mounts. The backend is healthy, frontend returns HTTP 200, generated principals authenticate, and the runtime mount/resource verifier passes.
- An encrypted PostgreSQL backup is created and verified in the running backend; its directory contains only `database.enc` and `manifest.json` with key ID `local-v1`. The PostgreSQL restore rehearsal passes.
- Hosted Compose workflow execution remains pending. `make -C platform validate`, `python3 scripts/validate_all.py`, and `git diff --check` pass.

## Limits

This closes runtime availability for local Compose backups; it does not establish a remote backup destination, external key escrow, retention policy, cross-host disaster recovery, or production RPO/RTO. Backup and restore remain explicit operator actions.

## Acceptance

- The backend image contains PostgreSQL 16 client binaries and required runtime libraries.
- Running PostgreSQL 16 Compose can be backed up and the encrypted artifact verified from inside the built backend container.
- The generated backup directory contains no plaintext database payload.
- The persistent goal remains active until the other end-state gates are demonstrated.
