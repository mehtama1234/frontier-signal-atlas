"""Verified online snapshots and non-overwriting local SQLite restore."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

from alembic.config import Config
from alembic.script import ScriptDirectory
from sqlalchemy.engine import make_url

from ..config import settings

BACKUP_FORMAT = "signal-desk-sqlite-backup-v1"
DATABASE_FILENAME = "database.sqlite3"
MANIFEST_FILENAME = "manifest.json"


def _sqlite_path(database_url: str) -> Path:
    url = make_url(database_url)
    if url.get_backend_name() != "sqlite" or not url.database or url.database == ":memory:":
        raise ValueError("This backup adapter supports file-backed SQLite databases only.")
    return Path(url.database).expanduser().resolve()


def _readonly_uri(path: Path) -> str:
    return f"file:{quote(str(path), safe='/')}?mode=ro"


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
    """Create a consistent online SQLite backup directory, without overwriting."""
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


def verify_backup(backup_dir: Path) -> dict:
    backup_dir = backup_dir.expanduser()
    if backup_dir.is_symlink() or not backup_dir.is_dir():
        raise ValueError("Backup path must be a directory, not a symlink.")
    backup_dir = backup_dir.resolve()
    expected = {DATABASE_FILENAME, MANIFEST_FILENAME}
    if {path.name for path in backup_dir.iterdir()} != expected:
        raise ValueError("Backup directory is incomplete or contains unexpected files.")
    snapshot = backup_dir / DATABASE_FILENAME
    manifest_path = backup_dir / MANIFEST_FILENAME
    if snapshot.is_symlink() or manifest_path.is_symlink():
        raise ValueError("Backup files must not be symlinks.")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("format") != BACKUP_FORMAT or manifest.get("database_file") != DATABASE_FILENAME:
        raise ValueError("Unsupported or malformed backup manifest.")
    if snapshot.stat().st_size != manifest.get("size_bytes") or _sha256(snapshot) != manifest.get("sha256"):
        raise ValueError("Backup database digest or size does not match its manifest.")
    actual = _inventory(snapshot)
    for key, value in actual.items():
        if manifest.get(key) != value:
            raise ValueError(f"Backup manifest does not match the database ({key}).")
    return manifest


def restore_backup(backup_dir: Path, destination: Path) -> dict:
    """Verify a backup and atomically install it at a new database path."""
    manifest = verify_backup(backup_dir)
    destination = destination.expanduser()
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create and verify local Signal-Desk SQLite backups.")
    sub = parser.add_subparsers(dest="command", required=True)
    create = sub.add_parser("create", help="Create a consistent SQLite snapshot directory.")
    create.add_argument("--output", required=True, type=Path)
    verify = sub.add_parser("verify", help="Verify a backup before restoring it.")
    verify.add_argument("backup", type=Path)
    restore = sub.add_parser("restore", help="Restore a verified backup to a new database file.")
    restore.add_argument("backup", type=Path)
    restore.add_argument("--database", required=True, type=Path)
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
