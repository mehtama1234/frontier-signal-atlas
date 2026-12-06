# North Star Bend 101: Rehearse local SQLite restore

## Why this bend

Bend 100 adds authenticated database backups, but the documented recovery sequence still requires a hand-built backup/restore command chain. Operators need a repeatable check that exercises the entire SQLite path without touching the source database or leaving another copy of tenant data behind.

## Shipped

- `python -m app.db.backups rehearse` performs backup, artifact verification, restore, and restored inventory comparison under a private temporary directory.
- `make -C platform restore-rehearsal` applies the configured `DATABASE_URL` and project Python path.
- The drill checks Alembic revision, integrity status, foreign-key status, and row counts for every table. It reports a compact result with the artifact digest and removes all temporary data when it exits.
- If `SIGNAL_DESK_BACKUP_KEY` is configured, the rehearsal uses the encrypted backup path; key errors fail the drill.
- PostgreSQL URLs and non-file-backed SQLite URLs are rejected before the drill starts.

## Validation

The focused SQLite backup, bootstrap, and CLI suites pass (8 passed total), including the rehearsal and rejection of a PostgreSQL URL. A real `make restore-rehearsal` invocation against a disposable migrated SQLite database passes and leaves the source intact. All six PostgreSQL 16 backup/recovery tests also pass against a separate disposable database. `make -C platform validate`, `python3 scripts/validate_all.py`, and `git diff --check` pass. The rehearsal command itself intentionally remains SQLite-only.

## Limits

This exercises only a local SQLite snapshot and restore with the current checkout. It does not exercise Compose/PostgreSQL, remote backup storage, separate-host recovery, key custody, restoration of external services, or an RPO/RTO target.

## Acceptance

- One command verifies and restores an existing SQLite database into isolated temporary storage, compares its schema revision and table inventory, and cleans every temporary artifact.
- The command leaves the source unchanged and refuses unsupported database URLs rather than copying a shared database.
- An encrypted backup key is used automatically when configured.
