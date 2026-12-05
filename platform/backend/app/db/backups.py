"""Verified online snapshots and non-overwriting local SQLite restore."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sqlite3
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

from alembic.config import Config
from alembic.script import ScriptDirectory
import psycopg
from psycopg import sql
from sqlalchemy.engine import make_url

from ..config import settings

BACKUP_FORMAT = "signal-desk-sqlite-backup-v1"
DATABASE_FILENAME = "database.sqlite3"
MANIFEST_FILENAME = "manifest.json"
POSTGRES_FORMAT = "signal-desk-postgresql-backup-v1"
POSTGRES_FILENAME = "database.dump"


def _sqlite_path(database_url: str) -> Path:
    url = make_url(database_url)
    if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        raise ValueError("This backup adapter supports file-backed SQLite databases only.")
    return Path(url.database).expanduser().resolve()


def _readonly_uri(path: Path) -> str:
    return f"file:{quote(str(path), safe='/')}?mode=ro"


def _postgres_url(database_url: str):
    url = make_url(database_url)
    if url.get_backend_name() != "postgresql" or not url.database:
        raise ValueError("A PostgreSQL URL with a database name is required.")
    query = {key: value for key, value in url.query.items() if "password" not in key.lower()}
    return url.set(drivername="postgresql", password=None, query=query)


def _psycopg_dsn(database_url: str) -> str:
    url = make_url(database_url)
    query = {key: value for key, value in url.query.items() if "password" not in key.lower()}
    return url.set(drivername="postgresql", query=query).render_as_string(hide_password=False)


def _postgres_env(database_url: str) -> dict[str, str]:
    source = make_url(database_url)
    env = os.environ.copy()
    if source.password is not None:
        env["PGPASSWORD"] = source.password
    for key, value in source.query.items():
        pg_key = {
            "sslmode": "PGSSLMODE", "sslrootcert": "PGSSLROOTCERT",
            "sslcert": "PGSSLCERT", "sslkey": "PGSSLKEY",
            "connect_timeout": "PGCONNECT_TIMEOUT", "application_name": "PGAPPNAME",
            "options": "PGOPTIONS", "target_session_attrs": "PGTARGETSESSIONATTRS",
        }.get(key)
        if pg_key is not None:
            env[pg_key] = str(value)
    return env


def _pg_dump_args(database_url: str, subcommand: str, *args: str) -> list[str]:
    dsn = _postgres_url(database_url).render_as_string(hide_password=False)
    return [subcommand, *args, "--no-password", "--dbname", dsn]


def _pg_inventory(database_url: str) -> dict:
    dsn = _psycopg_dsn(database_url)
    with psycopg.connect(dsn, autocommit=False) as db:
        db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        version = db.execute("SHOW server_version_num").fetchone()[0]
        revisions = [row[0] for row in db.execute("SELECT version_num FROM alembic_version")]
        if len(revisions) != 1 or set(revisions) != _alembic_heads():
            raise ValueError("PostgreSQL database must be migrated to this checkout's single Alembic head.")
        tables = db.execute(
            "SELECT table_schema, table_name FROM information_schema.tables "
            "WHERE table_type='BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema') "
            "ORDER BY table_schema, table_name"
        ).fetchall()
        counts = {}
        for schema, table in tables:
            key = f"{schema}.{table}"
            counts[key] = db.execute(
                sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                    sql.Identifier(schema), sql.Identifier(table)
                )
            ).fetchone()[0]
        return {
            "alembic_revision": revisions[0],
            "server_version_num": str(version),
            "row_counts": counts,
        }


def _run_pg(command: list[str], database_url: str) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(
            command, env=_postgres_env(database_url), check=True,
            capture_output=True, text=True,
        )
    except FileNotFoundError as exc:
        raise RuntimeError(
            f"{command[0]} is required for PostgreSQL backups; install the PostgreSQL client matching the server major version."
        ) from exc
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or "").strip()
        raise RuntimeError(f"{command[0]} failed with exit code {exc.returncode}: {detail}") from exc


def _postgres_client_major() -> int:
    versions = []
    for name in ("pg_dump", "pg_restore"):
        try:
            result = subprocess.run([name, "--version"], check=True, capture_output=True, text=True)
        except (FileNotFoundError, subprocess.CalledProcessError) as exc:
            raise RuntimeError(
                f"The matching PostgreSQL client ({name}) is required for PostgreSQL backups."
            ) from exc
        match = re.search(r"\(PostgreSQL\)\s+(\d+)", result.stdout)
        if not match:
            raise RuntimeError(f"Could not determine the PostgreSQL client version from {result.stdout!r}.")
        versions.append(int(match.group(1)))
    if versions[0] != versions[1]:
        raise RuntimeError("pg_dump and pg_restore must use the same PostgreSQL major version.")
    return versions[0]


def _alembic_heads() -> set[str]:
    backend_root = Path(__file__).resolve().parents[2]
    config = Config(str(backend_root / "alembic.ini"))
    config.set_main_option("script_location", str(backend_root / "alembic"))
    return set(ScriptDirectory.from_config(config).get_heads())


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _inventory(path: Path) -> dict:
    with sqlite3.connect(_readonly_uri(path), uri=True) as db:
        integrity = db.execute("PRAGMA integrity_check").fetchone()[0]
        if integrity != "ok":
            raise ValueError(f"SQLite integrity_check failed: {integrity}")
        foreign_key_violations = db.execute("PRAGMA foreign_key_check").fetchall()
        if foreign_key_violations:
            raise ValueError("SQLite foreign_key_check found one or more violations.")
        tables = [
            row[0]
            for row in db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' "
                "AND name NOT LIKE 'sqlite_%' ORDER BY name"
            )
        ]
        row_counts = {}
        for name in tables:
            identifier = name.replace('"', '""')
            row_counts[name] = db.execute(f'SELECT COUNT(*) FROM "{identifier}"').fetchone()[0]
        if "alembic_version" not in row_counts:
            raise ValueError("SQLite database has no Alembic schema revision.")
        revisions = [row[0] for row in db.execute("SELECT version_num FROM alembic_version")]
        if len(revisions) != 1 or set(revisions) != _alembic_heads():
            raise ValueError("SQLite database must be migrated to this checkout's single Alembic head.")
    return {
        "integrity_check": integrity,
        "foreign_key_violations": 0,
        "alembic_revision": revisions[0],
        "row_counts": row_counts,
    }


def create_backup(database_url: str, output: Path) -> dict:
    """Create a consistent SQLite or PostgreSQL backup directory, without overwriting."""
    if make_url(database_url).get_backend_name() == "postgresql":
        return _create_postgres_backup(database_url, output)
    source = _sqlite_path(database_url)
    output = output.expanduser()
    if output.is_symlink():
        raise ValueError("Backup output must not be a symlink.")
    output = output.resolve()
    if not source.is_file():
        raise FileNotFoundError(f"SQLite database does not exist: {source}")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(mode=0o700)  # Atomic reservation; an existing target is never replaced.
    staging = Path(tempfile.mkdtemp(prefix=".signal-desk-backup-", dir=output.parent))
    try:
        snapshot = staging / DATABASE_FILENAME
        with sqlite3.connect(_readonly_uri(source), uri=True) as source_db:
            with sqlite3.connect(snapshot) as target_db:
                source_db.backup(target_db)
        inventory = _inventory(snapshot)
        manifest = {
            "format": BACKUP_FORMAT,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "database_file": DATABASE_FILENAME,
            "size_bytes": snapshot.stat().st_size,
            "sha256": _sha256(snapshot),
            **inventory,
        }
        manifest_path = staging / MANIFEST_FILENAME
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        with snapshot.open("rb") as stream:
            os.fsync(stream.fileno())
        with manifest_path.open("rb") as stream:
            os.fsync(stream.fileno())
        # Move complete files into the reserved, new directory. An interrupted
        # create remains unverifiable instead of appearing as a valid artifact.
        os.replace(snapshot, output / DATABASE_FILENAME)
        os.replace(manifest_path, output / MANIFEST_FILENAME)
        directory_fd = os.open(output, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        return manifest
    except BaseException:
        if output.exists() and not any(output.iterdir()):
            output.rmdir()
        raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def _create_postgres_backup(database_url: str, output: Path) -> dict:
    output = output.expanduser()
    if output.is_symlink():
        raise ValueError("Backup output must not be a symlink.")
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(mode=0o700)
    staging = Path(tempfile.mkdtemp(prefix=".signal-desk-backup-", dir=output.parent))
    try:
        dump = staging / POSTGRES_FILENAME
        # Keep the exported repeatable-read snapshot open until pg_dump has
        # finished, making the manifest's inventory describe exactly the dump.
        dsn = _psycopg_dsn(database_url)
        with psycopg.connect(dsn, autocommit=False) as db:
            db.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            snapshot = db.execute("SELECT pg_export_snapshot()").fetchone()[0]
            version = db.execute("SHOW server_version_num").fetchone()[0]
            if _postgres_client_major() != int(version) // 10000:
                raise RuntimeError("pg_dump/pg_restore major version must match the PostgreSQL server.")
            revisions = [row[0] for row in db.execute("SELECT version_num FROM alembic_version")]
            if len(revisions) != 1 or set(revisions) != _alembic_heads():
                raise ValueError("PostgreSQL database must be migrated to this checkout's single Alembic head.")
            tables = db.execute(
                "SELECT table_schema, table_name FROM information_schema.tables "
                "WHERE table_type='BASE TABLE' AND table_schema NOT IN ('pg_catalog','information_schema') "
                "ORDER BY table_schema, table_name"
            ).fetchall()
            counts = {
                f"{schema}.{table}": db.execute(
                    sql.SQL("SELECT COUNT(*) FROM {}.{}").format(
                        sql.Identifier(schema), sql.Identifier(table)
                    )
                ).fetchone()[0]
                for schema, table in tables
            }
            _run_pg(
                _pg_dump_args(
                    database_url, "pg_dump", "--format=custom", "--no-owner", "--no-acl",
                    "--snapshot", snapshot, "--file", str(dump),
                ),
                database_url,
            )
        manifest = {
            "format": POSTGRES_FORMAT,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "database_file": POSTGRES_FILENAME,
            "size_bytes": dump.stat().st_size,
            "sha256": _sha256(dump),
            "integrity_check": "pg_restore_listed",
            "alembic_revision": revisions[0],
            "server_version_num": str(version),
            "row_counts": counts,
        }
        manifest_path = staging / MANIFEST_FILENAME
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        for path in (dump, manifest_path):
            with path.open("rb") as stream:
                os.fsync(stream.fileno())
        os.replace(dump, output / POSTGRES_FILENAME)
        os.replace(manifest_path, output / MANIFEST_FILENAME)
        directory_fd = os.open(output, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        return manifest
    except BaseException:
        if output.exists() and not any(output.iterdir()):
            output.rmdir()
        raise
    finally:
        shutil.rmtree(staging, ignore_errors=True)


def verify_backup(backup_dir: Path) -> dict:
    backup_dir = backup_dir.expanduser()
    if backup_dir.is_symlink() or not backup_dir.is_dir():
        raise ValueError("Backup path must be a directory, not a symlink.")
    backup_dir = backup_dir.resolve()
    manifest_path = backup_dir / MANIFEST_FILENAME
    if not manifest_path.is_file() or manifest_path.is_symlink():
        raise ValueError("Backup directory is incomplete or contains unexpected files.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    filename = manifest.get("database_file")
    expected_filename = {
        BACKUP_FORMAT: DATABASE_FILENAME,
        POSTGRES_FORMAT: POSTGRES_FILENAME,
    }.get(manifest.get("format"))
    if filename != expected_filename or {path.name for path in backup_dir.iterdir()} != {filename, MANIFEST_FILENAME}:
        raise ValueError("Backup directory is incomplete or contains unexpected files.")
    snapshot = backup_dir / filename
    if snapshot.is_symlink() or manifest_path.is_symlink():
        raise ValueError("Backup files must not be symlinks.")
    if snapshot.stat().st_size != manifest.get("size_bytes") or _sha256(snapshot) != manifest.get("sha256"):
        raise ValueError("Backup database digest or size does not match its manifest.")
    if manifest["format"] == BACKUP_FORMAT:
        actual = _inventory(snapshot)
        for key, value in actual.items():
            if manifest.get(key) != value:
                raise ValueError(f"Backup manifest does not match the database ({key}).")
    else:
        if manifest.get("integrity_check") != "pg_restore_listed":
            raise ValueError("PostgreSQL backup manifest is malformed.")
        if _postgres_client_major() != int(manifest["server_version_num"]) // 10000:
            raise RuntimeError("The PostgreSQL backup client major version does not match this archive.")
        _run_pg(["pg_restore", "--list", str(snapshot)], "postgresql:///")
    return manifest


def restore_backup(backup_dir: Path, destination: Path | str) -> dict:
    """Verify a backup and atomically install it at a new database path."""
    manifest = verify_backup(backup_dir)
    backup_dir = backup_dir.expanduser().resolve()
    if manifest["format"] == POSTGRES_FORMAT:
        return _restore_postgres_backup(backup_dir, str(destination), manifest)
    destination = Path(destination).expanduser()
    if destination.is_symlink():
        raise ValueError("Restore destination must not be a symlink.")
    destination = destination.resolve()
    destination.parent.mkdir(parents=True, exist_ok=True)
    staging_fd, staging_name = tempfile.mkstemp(prefix=".signal-desk-restore-", dir=destination.parent)
    staging = Path(staging_name)
    try:
        with os.fdopen(staging_fd, "wb") as target, (backup_dir / DATABASE_FILENAME).open("rb") as source:
            shutil.copyfileobj(source, target)
            target.flush()
            os.fsync(target.fileno())
        if _sha256(staging) != manifest["sha256"]:
            raise ValueError("Staged restore digest changed during copy.")
        _inventory(staging)
        os.link(staging, destination)  # Atomic no-clobber install on the same filesystem.
        directory_fd = os.open(destination.parent, os.O_RDONLY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
        return {"database": str(destination), "sha256": manifest["sha256"], "alembic_revision": manifest["alembic_revision"]}
    finally:
        staging.unlink(missing_ok=True)


def _restore_postgres_backup(backup_dir: Path, destination_url: str, manifest: dict) -> dict:
    target_url = _postgres_url(destination_url)
    database_name = target_url.database
    if not database_name or database_name == "postgres":
        raise ValueError("Choose a new non-maintenance PostgreSQL database name for restore.")
    target_dsn = _psycopg_dsn(destination_url)
    admin_url = make_url(destination_url).set(database="postgres")
    admin_dsn = admin_url.set(drivername="postgresql").render_as_string(hide_password=False)
    created = False
    restore_marker = "signal-desk-backup-restore:" + str(uuid4())
    try:
        with psycopg.connect(admin_dsn, autocommit=True) as admin:
            exists = admin.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s", (database_name,)
            ).fetchone()
            if exists:
                raise FileExistsError(f"Restore database already exists: {database_name}")
            admin.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(database_name)))
            admin.execute(
                sql.SQL("COMMENT ON DATABASE {} IS {}").format(
                    sql.Identifier(database_name), sql.Literal(restore_marker)
                )
            )
            created = True
        _run_pg(
            [
                "pg_restore", "--exit-on-error", "--single-transaction", "--no-owner", "--no-password",
                "--no-acl", "--dbname", target_url.render_as_string(hide_password=False),
                str(backup_dir / POSTGRES_FILENAME),
            ],
            destination_url,
        )
        actual = _pg_inventory(target_dsn)
        for key in ("alembic_revision", "row_counts"):
            if actual[key] != manifest[key]:
                raise ValueError(f"Restored PostgreSQL database does not match backup ({key}).")
        if int(actual["server_version_num"]) // 10000 != int(manifest["server_version_num"]) // 10000:
            raise ValueError("PostgreSQL restore target major version must match the backup source.")
        with psycopg.connect(admin_dsn, autocommit=True) as admin:
            admin.execute(
                sql.SQL("COMMENT ON DATABASE {} IS NULL").format(sql.Identifier(database_name))
            )
        return {
            "database": f"{target_url.host or 'localhost'}:{target_url.port or 5432}/{database_name}",
            "sha256": manifest["sha256"],
            "alembic_revision": manifest["alembic_revision"],
        }
    except BaseException:
        if created:
            with psycopg.connect(admin_dsn, autocommit=True) as admin:
                marker = admin.execute(
                    "SELECT shobj_description(oid, 'pg_database') FROM pg_database WHERE datname = %s",
                    (database_name,),
                ).fetchone()
                if marker and marker[0] == restore_marker:
                    admin.execute(
                        sql.SQL("DROP DATABASE {} WITH (FORCE)").format(
                            sql.Identifier(database_name)
                        )
                    )
        raise


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create and verify local Signal-Desk SQLite backups.")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Create a consistent SQLite snapshot directory.")
    create.add_argument("--output", required=True, type=Path)
    verify = sub.add_parser("verify", help="Verify a backup before restoring it.")
    verify.add_argument("backup", type=Path)
    restore = sub.add_parser("restore", help="Restore a verified backup to a new database file.")
    restore.add_argument("backup", type=Path)
    restore.add_argument("--database", required=True)
    args = parser.parse_args(argv)
    if args.command == "create":
        result = create_backup(settings.database_url, args.output)
        print(json.dumps({"backup": str(args.output.resolve()), **result}, indent=2))
    elif args.command == "verify":
        print(json.dumps(verify_backup(args.backup), indent=2))
    else:
        print(json.dumps(restore_backup(args.backup, args.database), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
