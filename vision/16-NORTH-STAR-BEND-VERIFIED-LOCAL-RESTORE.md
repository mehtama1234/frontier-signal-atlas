# Bend 16 — Verified Local Database Restore

> **North Star bend:** A local installation can preserve durable review/run history and restore it to a new database only after the backup's integrity, schema revision, and content digest have been verified.

## Gap

The platform persists reviews, outcomes, tenant-owned evidence, and AgentOS execution state in SQL, but operators have only a prose instruction to "restore a verified backup." There is no supported local backup artifact, no verifiable manifest, and no rehearsal proving that a restored database retains the evidence and append-only history. This leaves Gate F's local recovery claim unproven.

## Local SQLite contract

- `python -m app.db.backups create --output PATH` creates a point-in-time snapshot using SQLite's online backup API, so WAL-backed databases are captured consistently while the app is serving traffic.
- The output is a new directory containing the database snapshot and a manifest with SHA-256, Alembic revision, SQLite integrity result, creation time, and per-table row counts.
- `verify PATH` checks the manifest digest, SQLite integrity, foreign keys, schema revision, and table counts before any restore.
- `restore PATH --database DESTINATION` refuses to overwrite an existing file, verifies and stages the snapshot in the destination directory, and atomically installs the restored database only after verification succeeds.
- Tests inject corruption, manifest mismatch, and destination conflicts, and restore records containing a signed review, a resolved reopening, and durable AgentOS data without losing history.
- PostgreSQL backups, remote object storage, encryption/key management, retention, and production restore objectives remain explicitly outside this local adapter and unverified until separately exercised.

## Acceptance evidence

A deterministic local rehearsal creates a backup from a live SQLite database, verifies it, restores it to a new path, opens it with the application's ORM models, and checks the original append-only evidence records and row counts. Negative cases prove corrupt or incomplete backups never replace an existing database. Documentation gives operators commands and states exactly which deployment mode they cover. The manifest digest detects accidental corruption; it is not a digital signature and does not authenticate a backup against a malicious writer.
