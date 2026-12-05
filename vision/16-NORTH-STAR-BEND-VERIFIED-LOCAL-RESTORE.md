# Bend 16 — Verified Local Database Restore

> **North Star bend:** A local installation can preserve durable review/run history and restore it to a new database only after the backup's integrity, schema revision, and content digest have been verified.

## Gap

The platform persists reviews, outcomes, tenant-owned evidence, and AgentOS execution state in SQL, but operators have only a prose instruction to "restore a verified backup." There is no supported local backup artifact, no verifiable manifest, and no rehearsal proving that a restored database retains the evidence and append-only history. This leaves Gate F's local recovery claim unproven.

## Local SQLite contract

- `python -m app.db.backups create --output PATH` creates a point-in-time snapshot using SQLite's online backup API, so WAL-backed databases are captured consistently while the app is serving traffic.
- The output is a new directory containing the database snapshot and a manifest with SHA-256, Alembic revision, SQLite integrity result, creation time, and per-table row counts.
- `verify PATH` checks the manifest digest, SQLite integrity, foreign keys, schema revision, and table counts before any restore.
- `restore PATH --database DESTINATION` refuses to overwrite an existing file, verifies and stages the snapshot in the destination directory, and atomically installs the restored database only after verification succeeds.
- Tests inject corruption, manifest mismatch, and destination conflicts, and restore records containing a signed decision and a resolved reopening without losing history.
- Remote object storage, encryption/key management, retention, and production restore objectives remain explicitly outside the local adapters and unverified until separately exercised.

## PostgreSQL local/CI extension

- PostgreSQL backups use `pg_dump` custom format with an exported repeatable-read snapshot shared with the row-count inventory. The matching major version of `pg_dump`/`pg_restore` is required on `PATH`.
- Verification checks the archive listing and digest before restore. Restore requires a new database name and `CREATE DATABASE` permission, then uses one restore transaction and checks the Alembic revision and every user-table row count. A failed restore drops only the database created by that attempt, guarded by a unique database comment marker.
- A disposable PostgreSQL 16 service in CI and the local Docker rehearsal cover the database path. These tests verify deterministic test data and migrations; they do not establish production backup policy, encryption, retention, or recovery objectives.

## Acceptance evidence

A deterministic local rehearsal creates backups from SQLite and PostgreSQL, verifies them, restores them to new destinations, opens them with the application's models, and checks the original append-only evidence records, migration revision, and row counts. Negative cases prove corrupt or incomplete artifacts and existing destinations are rejected without clobbering data. Documentation gives operators commands and states exactly which deployment mode they cover. The manifest digest detects accidental corruption; it is not a digital signature and does not authenticate a backup against a malicious writer.
