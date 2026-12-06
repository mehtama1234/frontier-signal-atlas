# North Star Bend 104: Rehearse PostgreSQL recovery safely

## Why this bend

The platform had a destructive-safe SQLite restore drill and separate PostgreSQL backup/restore integration tests, but no operator command that rehearsed PostgreSQL recovery against the configured database without leaving a restored copy behind. A supported Compose database also needs a repeatable way to exercise the real backup clients and keyring together.

## Shipped

- `python -m app.db.backups rehearse --database-type postgresql` and `make -C platform postgres-restore-rehearsal` run the same non-destructive drill against the configured application database.
- The command creates and verifies a temporary backup, restores it to a uniquely named temporary database, checks that restore reports the same migration revision and artifact digest, and drops the temporary database after a successful restore.
- Failed restores use the existing marker-guarded cleanup in the restore adapter; successful rehearsals remove the temporary target in `finally`. Temporary backup artifacts live in a private temporary directory.
- The hosted Compose smoke now runs the rehearsal after verifying the encrypted artifact and key ID.
- A PostgreSQL integration regression checks the source migration and row counts remain unchanged and that no rehearsal database remains.

## Validation

The focused PostgreSQL 16 restore-rehearsal integration passes against a disposable role/database (`1 passed`). It verifies encrypted backup, verification, restore, source inventory preservation, and target cleanup. The SQLite backup suite and maintenance-database rejection check pass (`8 passed` across focused backup suites, with PostgreSQL-only cases skipped when no test URL is set). `make -C platform validate` and `git diff --check` pass. The hosted Compose check provides the image-level recovery path; local full image builds remain constrained by the Cloud workspace TLS interception described in Bend 103.

## Limits

This is a same-instance logical restore drill. It does not exercise remote storage, host loss, external key escrow, retention, or production RPO/RTO. The configured database user must be allowed to create and drop databases, and `pg_dump`/`pg_restore` must match the PostgreSQL major version.

## Acceptance

- A fresh local Compose stack can run the rehearsal with its generated encryption key.
- The source database inventory is unchanged after the rehearsal.
- The restored database is removed after success, and incomplete restore cleanup remains guarded by the restore marker.
- Encrypted backup payloads remain ciphertext-only in the final artifact.
