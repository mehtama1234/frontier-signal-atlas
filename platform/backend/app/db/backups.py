"""Verified SQLite/PostgreSQL backups with optional authenticated encryption."""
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

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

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
ENCRYPTED_BACKUP_FORMAT = "signal-desk-encrypted-database-backup-v1"
ENCRYPTED_FILENAME = "database.enc"
ENCRYPTED_MAGIC = b"SDENC1"
ENCRYPTION_ALGORITHM = "AES-256-GCM"


def _backup_key(value: str | bytes | None) -> bytes | None:
    if value is None or value == "":
        return None
    if isinstance(value, bytes):
        key = value
    else:
        try:
            key = bytes.fromhex(value)
        except ValueError as exc:
            raise ValueError("SIGNAL_DESK_BACKUP_KEY must be 64 hexadecimal characters (32 bytes).") from exc
    if len(key) != 32:
        raise ValueError("SIGNAL_DESK_BACKUP_KEY must be 64 hexadecimal characters (32 bytes).")
    return key


def _configured_backup_keyring() -> tuple[dict[str, bytes], str | None]:
    raw_keyring = settings.signal_desk_backup_keyring_json
    legacy_key = settings.signal_desk_backup_key
    if raw_keyring:
        if legacy_key:
            raise ValueError("Configure either SIGNAL_DESK_BACKUP_KEYRING_JSON or legacy SIGNAL_DESK_BACKUP_KEY, not both.")
        try:
            parsed = json.loads(raw_keyring)
        except json.JSONDecodeError as exc:
            raise ValueError("SIGNAL_DESK_BACKUP_KEYRING_JSON must be a JSON object of key IDs to 64-character hexadecimal keys.") from exc
        if not isinstance(parsed, dict) or not parsed:
            raise ValueError("SIGNAL_DESK_BACKUP_KEYRING_JSON must be a non-empty JSON object.")
        keys = {}
        for key_id, value in parsed.items():
            if not isinstance(key_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", key_id):
                raise ValueError("Backup key IDs must be 1-64 ASCII letters, digits, dots, underscores, or hyphens.")
            if not isinstance(value, str):
                raise ValueError(f"Backup key {key_id!r} must be hexadecimal text.")
            key = _backup_key(value)
            if key is None:
                raise ValueError(f"Backup key {key_id!r} must contain exactly 32 bytes.")
            keys[key_id] = key
        active_key_id = settings.signal_desk_backup_active_key_id
        if active_key_id not in keys:
            raise ValueError("SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID must name a key in SIGNAL_DESK_BACKUP_KEYRING_JSON.")
        return keys, active_key_id
    key = _backup_key(legacy_key)
    return ({"default": key}, "default") if key is not None else ({}, None)


def _key_for_backup(encryption_key: str | bytes | None, key_id: str | None = None, *, creating: bool = False) -> tuple[bytes | None, str | None]:
    if encryption_key is not None:
        key = _backup_key(encryption_key)
        return key, (key_id or "default") if key is not None else None
    keys, active_key_id = _configured_backup_keyring()
    if creating:
        return keys.get(active_key_id), active_key_id
    if not keys:
        return None, None
    selected_id = key_id or "default"
    if selected_id not in keys:
        raise ValueError(f"No configured backup key matches key ID {selected_id!r}.")
    return keys[selected_id], selected_id


def _encrypt_file(source: Path, destination: Path, key: bytes) -> None:
    nonce = os.urandom(12)
    encryptor = Cipher(algorithms.AES(key), modes.GCM(nonce)).encryptor()
    encryptor.authenticate_additional_data(ENCRYPTED_MAGIC)
    with source.open("rb") as src, destination.open("xb") as dst:
        dst.write(ENCRYPTED_MAGIC + nonce)
        for block in iter(lambda: src.read(1024 * 1024), b""):
            dst.write(encryptor.update(block))
        dst.write(encryptor.finalize())
        dst.write(encryptor.tag)
        dst.flush()
        os.fsync(dst.fileno())


def _decrypt_file(source: Path, destination: Path, key: bytes) -> None:
    size = source.stat().st_size
    header_size = len(ENCRYPTED_MAGIC) + 12
    if size < header_size + 16:
        raise ValueError("Encrypted backup is truncated.")
    with source.open("rb") as src:
        if src.read(len(ENCRYPTED_MAGIC)) != ENCRYPTED_MAGIC:
            raise ValueError("Encrypted backup header is invalid.")
        nonce = src.read(12)
        src.seek(-16, os.SEEK_END)
        tag = src.read(16)
        src.seek(header_size)
        decryptor = Cipher(algorithms.AES(key), modes.GCM(nonce, tag)).decryptor()
        decryptor.authenticate_additional_data(ENCRYPTED_MAGIC)
        remaining = size - header_size - 16
        output_fd = os.open(destination, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        try:
            with os.fdopen(output_fd, "wb") as dst:
                while remaining:
                    block = src.read(min(1024 * 1024, remaining))
                    if not block:
                        raise ValueError("Encrypted backup is truncated.")
                    remaining -= len(block)
                    dst.write(decryptor.update(block))
                dst.write(decryptor.finalize())
                dst.flush()
                os.fsync(dst.fileno())
        except InvalidTag as exc:
            destination.unlink(missing_ok=True)
            raise ValueError("Backup authentication failed; the key or backup is invalid.") from exc
        except BaseException:
            destination.unlink(missing_ok=True)
            raise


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


def create_backup(database_url: str, output: Path, encryption_key: str | bytes | None = None) -> dict:
    """Create a consistent SQLite or PostgreSQL backup directory, without overwriting."""
    key, key_id = _key_for_backup(encryption_key, creating=True)
    if make_url(database_url).get_backend_name() == "postgresql":
        return _create_postgres_backup(database_url, output, key, key_id)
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
        database_digest = _sha256(snapshot)
        payload = snapshot
        manifest_format = BACKUP_FORMAT
        filename = DATABASE_FILENAME
        if key is not None:
            payload = staging / ENCRYPTED_FILENAME
            _encrypt_file(snapshot, payload, key)
            snapshot.unlink()
            manifest_format = ENCRYPTED_BACKUP_FORMAT
            filename = ENCRYPTED_FILENAME
        manifest = {
            "format": manifest_format,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "database_file": filename,
            "size_bytes": payload.stat().st_size,
            "sha256": _sha256(payload),
            **inventory,
        }
        if key is not None:
            manifest["encryption"] = {
                "algorithm": ENCRYPTION_ALGORITHM,
                "nonce_bytes": 12,
                "tag_bytes": 16,
                "database_sha256": database_digest,
                "key_id": key_id,
            }
        manifest_path = staging / MANIFEST_FILENAME
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        with payload.open("rb") as stream:
            os.fsync(stream.fileno())
        with manifest_path.open("rb") as stream:
            os.fsync(stream.fileno())
        # Move complete files into the reserved, new directory. An interrupted
        # create remains unverifiable instead of appearing as a valid artifact.
        os.replace(payload, output / filename)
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


def _create_postgres_backup(database_url: str, output: Path, key: bytes | None = None, key_id: str | None = None) -> dict:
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
        payload = dump
        manifest_format = POSTGRES_FORMAT
        filename = POSTGRES_FILENAME
        database_digest = _sha256(dump)
        if key is not None:
            payload = staging / ENCRYPTED_FILENAME
            _encrypt_file(dump, payload, key)
            dump.unlink()
            manifest_format = ENCRYPTED_BACKUP_FORMAT
            filename = ENCRYPTED_FILENAME
        manifest = {
            "format": manifest_format,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "database_file": filename,
            "size_bytes": payload.stat().st_size,
            "sha256": _sha256(payload),
            "integrity_check": "pg_restore_listed",
            "alembic_revision": revisions[0],
            "server_version_num": str(version),
            "row_counts": counts,
        }
        if key is not None:
            manifest["encryption"] = {
                "algorithm": ENCRYPTION_ALGORITHM,
                "nonce_bytes": 12,
                "tag_bytes": 16,
                "database_sha256": database_digest,
                "key_id": key_id,
            }
        manifest_path = staging / MANIFEST_FILENAME
        manifest_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        for path in (payload, manifest_path):
            with path.open("rb") as stream:
                os.fsync(stream.fileno())
        os.replace(payload, output / filename)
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


def verify_backup(backup_dir: Path, encryption_key: str | bytes | None = None) -> dict:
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
        ENCRYPTED_BACKUP_FORMAT: ENCRYPTED_FILENAME,
    }.get(manifest.get("format"))
    if filename != expected_filename or {path.name for path in backup_dir.iterdir()} != {filename, MANIFEST_FILENAME}:
        raise ValueError("Backup directory is incomplete or contains unexpected files.")
    snapshot = backup_dir / filename
    if snapshot.is_symlink() or manifest_path.is_symlink():
        raise ValueError("Backup files must not be symlinks.")
    if snapshot.stat().st_size != manifest.get("size_bytes") or _sha256(snapshot) != manifest.get("sha256"):
        raise ValueError("Backup database digest or size does not match its manifest.")
    if manifest["format"] == ENCRYPTED_BACKUP_FORMAT:
        encryption = manifest.get("encryption")
        if not isinstance(encryption, dict) or encryption.get("algorithm") != ENCRYPTION_ALGORITHM or encryption.get("nonce_bytes") != 12 or encryption.get("tag_bytes") != 16 or not re.fullmatch(r"[0-9a-f]{64}", str(encryption.get("database_sha256", ""))):
            raise ValueError("Encrypted backup manifest is malformed.")
        key_id = encryption.get("key_id", "default")
        if not isinstance(key_id, str) or not re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", key_id):
            raise ValueError("Encrypted backup manifest key ID is malformed.")
        key, _ = _key_for_backup(encryption_key, key_id)
        if key is not None:
            expected_plain_filename = POSTGRES_FILENAME if manifest.get("integrity_check") == "pg_restore_listed" else DATABASE_FILENAME
            with tempfile.TemporaryDirectory(prefix="signal-desk-backup-verify-") as temp_dir:
                plaintext = Path(temp_dir) / expected_plain_filename
                _decrypt_file(snapshot, plaintext, key)
                if _sha256(plaintext) != encryption["database_sha256"]:
                    raise ValueError("Decrypted backup database digest does not match its manifest.")
                if expected_plain_filename == DATABASE_FILENAME:
                    actual = _inventory(plaintext)
                    for key_name, value in actual.items():
                        if manifest.get(key_name) != value:
                            raise ValueError(f"Backup manifest does not match the database ({key_name}).")
                else:
                    if manifest.get("integrity_check") != "pg_restore_listed":
                        raise ValueError("PostgreSQL backup manifest is malformed.")
                    if _postgres_client_major() != int(manifest["server_version_num"]) // 10000:
                        raise RuntimeError("The PostgreSQL backup client major version does not match this archive.")
                    _run_pg(["pg_restore", "--list", str(plaintext)], "postgresql:///")
    elif manifest["format"] == BACKUP_FORMAT:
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


def restore_backup(backup_dir: Path, destination: Path | str, encryption_key: str | bytes | None = None) -> dict:
    """Verify a backup and atomically install it at a new database path."""
    manifest = verify_backup(backup_dir, encryption_key)
    backup_dir = backup_dir.expanduser().resolve()
    if manifest["format"] == ENCRYPTED_BACKUP_FORMAT:
        encrypted_key, _ = _key_for_backup(encryption_key, manifest["encryption"].get("key_id", "default"))
        if encrypted_key is None:
            raise ValueError("SIGNAL_DESK_BACKUP_KEY is required to restore this encrypted backup.")
        plain_format = POSTGRES_FORMAT if manifest.get("integrity_check") == "pg_restore_listed" else BACKUP_FORMAT
        plain_filename = POSTGRES_FILENAME if plain_format == POSTGRES_FORMAT else DATABASE_FILENAME
        with tempfile.TemporaryDirectory(prefix="signal-desk-encrypted-restore-") as temp_dir:
            plain_dir = Path(temp_dir) / "plain-backup"
            plain_dir.mkdir(mode=0o700)
            plain_file = plain_dir / plain_filename
            _decrypt_file(backup_dir / ENCRYPTED_FILENAME, plain_file, encrypted_key)
            if _sha256(plain_file) != manifest["encryption"]["database_sha256"]:
                raise ValueError("Decrypted backup database digest does not match its manifest.")
            plain_manifest = {key: value for key, value in manifest.items() if key not in {"encryption", "database_file", "sha256", "size_bytes"}}
            plain_manifest.update({
                "format": plain_format,
                "database_file": plain_filename,
                "sha256": manifest["encryption"]["database_sha256"],
                "size_bytes": plain_file.stat().st_size,
            })
            (plain_dir / MANIFEST_FILENAME).write_text(json.dumps(plain_manifest), encoding="utf-8")
            return restore_backup(plain_dir, destination)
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


def rehearse_sqlite_restore(database_url: str | None = None) -> dict:
    """Run a non-destructive SQLite backup/verify/restore drill in private temp storage."""
    database_url = database_url or settings.database_url
    source = _sqlite_path(database_url)
    if not source.is_file():
        raise FileNotFoundError(f"SQLite database does not exist: {source}")
    with tempfile.TemporaryDirectory(prefix="signal-desk-restore-rehearsal-") as temp_dir:
        workspace = Path(temp_dir)
        backup = workspace / "backup"
        manifest = create_backup(database_url, backup)
        verify_backup(backup)
        restored = workspace / "restored.sqlite3"
        restore_backup(backup, restored)
        restored_inventory = _inventory(restored)
        for field in ("alembic_revision", "row_counts", "integrity_check", "foreign_key_violations"):
            if restored_inventory[field] != manifest.get(field):
                raise ValueError(f"Restore rehearsal did not preserve database inventory ({field}).")
        return {
            "status": "passed",
            "database_type": "sqlite",
            "alembic_revision": restored_inventory["alembic_revision"],
            "table_count": len(restored_inventory["row_counts"]),
            "row_count_total": sum(restored_inventory["row_counts"].values()),
            "backup_encrypted": manifest["format"] == ENCRYPTED_BACKUP_FORMAT,
            "artifact_sha256": manifest["sha256"],
        }


def rehearse_postgres_restore(database_url: str | None = None) -> dict:
    """Run an encrypted PostgreSQL backup and restore drill into a disposable database."""
    database_url = database_url or settings.database_url
    source_url = _postgres_url(database_url)
    if source_url.database == "postgres":
        raise ValueError("The PostgreSQL restore rehearsal requires an application database, not the maintenance database.")
    target_name = f"signal_desk_rehearsal_{uuid4().hex}"
    target_url = source_url.set(database=target_name)
    restored = False
    try:
        with tempfile.TemporaryDirectory(prefix="signal-desk-postgres-restore-rehearsal-") as temp_dir:
            backup = Path(temp_dir) / "backup"
            manifest = create_backup(database_url, backup)
            verify_backup(backup)
            result = restore_backup(backup, target_url.render_as_string(hide_password=False))
            restored = True
            if result["alembic_revision"] != manifest["alembic_revision"]:
                raise ValueError("PostgreSQL restore rehearsal did not preserve the migration revision.")
            return {
                "status": "passed",
                "database_type": "postgresql",
                "alembic_revision": manifest["alembic_revision"],
                "table_count": len(manifest["row_counts"]),
                "row_count_total": sum(manifest["row_counts"].values()),
                "backup_encrypted": manifest["format"] == ENCRYPTED_BACKUP_FORMAT,
                "artifact_sha256": manifest["sha256"],
            }
    finally:
        # restore_backup removes an incomplete target itself; only this successful
        # rehearsal may drop the complete database it created.
        if restored:
            admin_dsn = _psycopg_dsn(target_url.set(database="postgres").render_as_string(hide_password=False))
            with psycopg.connect(admin_dsn, autocommit=True) as admin:
                admin.execute(sql.SQL("DROP DATABASE {} WITH (FORCE)").format(sql.Identifier(target_name)))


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
    parser = argparse.ArgumentParser(description="Create, verify, and restore Signal-Desk database backups.")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Create a consistent SQLite or PostgreSQL backup directory.")
    create.add_argument("--output", required=True, type=Path)
    verify = sub.add_parser("verify", help="Verify a backup before restoring it.")
    verify.add_argument("backup", type=Path)
    restore = sub.add_parser("restore", help="Restore a verified backup to a new database file.")
    restore.add_argument("backup", type=Path)
    restore.add_argument("--database", required=True)
    rehearse = sub.add_parser("rehearse", help="Run a non-destructive SQLite or PostgreSQL backup and restore drill.")
    rehearse.add_argument("--database-type", choices=("sqlite", "postgresql"), default="sqlite")
    args = parser.parse_args(argv)
    if args.command == "create":
        result = create_backup(settings.database_url, args.output)
        print(json.dumps({"backup": str(args.output.resolve()), **result}, indent=2))
    elif args.command == "verify":
        print(json.dumps(verify_backup(args.backup), indent=2))
    elif args.command == "restore":
        print(json.dumps(restore_backup(args.backup, args.database), indent=2))
    elif args.database_type == "postgresql":
        print(json.dumps(rehearse_postgres_restore(), indent=2))
    else:
        print(json.dumps(rehearse_sqlite_restore(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
