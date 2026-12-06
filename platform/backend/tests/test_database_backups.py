import hashlib
import json
import os
from pathlib import Path
import subprocess
import secrets
import sys
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, inspect, select, text
from sqlalchemy.orm import sessionmaker

from app import main
from app.config import settings
from app.db.backups import create_backup, rehearse_postgres_restore, rehearse_sqlite_restore, restore_backup, verify_backup
from app.routers.decisions import DecisionRun
from app.routers.outcomes import OutcomeRecord, unresolved_reopening_ids
from test_decisions import URL, SIGN


def test_backup_restore_preserves_open_and_resolved_outcome_history(client, tmp_path):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    case_id = client.get(path).json()["evidence"]["rows"][0]["id"]
    client.post(path + "/review", json={**SIGN, "action": "hold"})
    opening = {
        "sample_id": str(uuid4()), "source": "synthetic audit",
        "observer": "backup-test", "environment": "shadow", "audited": 1,
        "unsupported": 1, "condition_observed": True,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "additional_evidence_required": "Check the frozen source.", "note": "Synthetic opening.",
    }
    assert client.post(path + "/outcomes", json=opening).json()["reopen"] is True
    resolution = {
        "sample_id": str(uuid4()), "source": "synthetic second audit",
        "observer": "backup-test", "environment": "shadow", "audited": 1,
        "unsupported": 0, "condition_observed": False,
        "origin_observation": opening["origin_observation"],
        "resolves_sample_id": opening["sample_id"],
        "resolution_evidence": "The frozen source confirms the claim.",
        "note": "Synthetic resolution.",
    }
    assert client.post(path + "/outcomes", json=resolution).status_code == 200

    source = Path(main.engine.url.database)
    backup = tmp_path / "verified-backup"
    manifest = create_backup("sqlite:///" + str(source), backup)
    assert verify_backup(backup) == manifest
    restored = tmp_path / "restored.db"
    restore_backup(backup, restored)
    engine = create_engine("sqlite:///" + str(restored))
    try:
        with sessionmaker(engine)() as db:
            assert db.get(DecisionRun, run["id"]) is not None
            rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == run["id"])))
            assert len(rows) == 2
            assert unresolved_reopening_ids(rows) == set()
            assert manifest["row_counts"]["extraction_outcome_observations"] >= 2
    finally:
        engine.dispose()


def test_corrupt_backup_and_existing_targets_are_never_overwritten(client, tmp_path):
    source = Path(main.engine.url.database)
    backup = tmp_path / "backup"
    create_backup("sqlite:///" + str(source), backup)
    with pytest.raises(FileExistsError):
        create_backup("sqlite:///" + str(source), backup)

    destination = tmp_path / "existing.db"
    destination.write_bytes(b"keep this file")
    with pytest.raises(FileExistsError):
        restore_backup(backup, destination)
    assert destination.read_bytes() == b"keep this file"
    (backup / "database.sqlite3").write_bytes(b"corrupt snapshot")
    with pytest.raises(ValueError, match="digest or size"):
        restore_backup(backup, destination)
    assert destination.read_bytes() == b"keep this file"


def test_encrypted_backup_authenticates_key_and_restores_without_plaintext_artifact(client, tmp_path):
    source = Path(main.engine.url.database)
    key = secrets.token_hex(32)
    backup = tmp_path / "encrypted-backup"
    manifest = create_backup("sqlite:///" + str(source), backup, encryption_key=key)
    assert manifest["format"] == "signal-desk-encrypted-database-backup-v1"
    assert manifest["encryption"]["algorithm"] == "AES-256-GCM"
    assert {path.name for path in backup.iterdir()} == {"database.enc", "manifest.json"}
    assert not (backup / "database.sqlite3").exists()
    assert verify_backup(backup)["sha256"] == manifest["sha256"]
    assert verify_backup(backup, encryption_key=key) == manifest
    with pytest.raises(ValueError, match="authentication failed"):
        verify_backup(backup, encryption_key=secrets.token_hex(32))
    restored = tmp_path / "encrypted-restored.db"
    restore_backup(backup, restored, encryption_key=key)
    engine = create_engine("sqlite:///" + str(restored))
    try:
        with sessionmaker(engine)() as db:
            assert set(manifest["row_counts"]) <= set(inspect(engine).get_table_names())
            assert manifest["alembic_revision"] == db.execute(text("SELECT version_num FROM alembic_version")).scalar_one()
    finally:
        engine.dispose()


def test_encrypted_backup_requires_key_for_restore_and_rejects_bad_key_format(client, tmp_path):
    source = Path(main.engine.url.database)
    backup = tmp_path / "encrypted-backup"
    create_backup("sqlite:///" + str(source), backup, encryption_key=secrets.token_hex(32))
    with pytest.raises(ValueError, match="64 hexadecimal"):
        create_backup("sqlite:///" + str(source), tmp_path / "invalid-key", encryption_key="short")
    with pytest.raises(ValueError, match="authentication failed"):
        restore_backup(backup, tmp_path / "restored.db", encryption_key=secrets.token_hex(32))
    assert not (tmp_path / "restored.db").exists()
    with pytest.raises(ValueError, match="required to restore"):
        restore_backup(backup, tmp_path / "keyless.db", encryption_key="")
    assert not (tmp_path / "keyless.db").exists()


def test_encrypted_backup_rejects_tampering_even_if_manifest_digest_is_rewritten(client, tmp_path):
    source = Path(main.engine.url.database)
    key = secrets.token_hex(32)
    backup = tmp_path / "encrypted-backup"
    create_backup("sqlite:///" + str(source), backup, encryption_key=key)
    payload = backup / "database.enc"
    changed = bytearray(payload.read_bytes())
    changed[20] ^= 1
    payload.write_bytes(changed)
    manifest_path = backup / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["sha256"] = hashlib.sha256(changed).hexdigest()
    manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(ValueError, match="authentication failed"):
        verify_backup(backup, encryption_key=key)


def test_backup_cli_uses_configured_key_for_create_verify_and_restore(client, tmp_path):
    source = Path(main.engine.url.database)
    key = secrets.token_hex(32)
    backup = tmp_path / "cli-backup"
    restored = tmp_path / "cli-restored.db"
    environment = os.environ.copy()
    environment.update({
        "PYTHONPATH": str(Path(__file__).resolve().parents[1]),
        "DATABASE_URL": "sqlite:///" + str(source),
        "SIGNAL_DESK_BACKUP_KEYRING_JSON": json.dumps({"cli-v1": key}),
        "SIGNAL_DESK_BACKUP_ACTIVE_KEY_ID": "cli-v1",
    })
    environment.pop("SIGNAL_DESK_BACKUP_KEY", None)
    for args in (
        ["create", "--output", str(backup)],
        ["verify", str(backup)],
        ["rehearse"],
        ["restore", str(backup), "--database", str(restored)],
    ):
        result = subprocess.run(
            [sys.executable, "-m", "app.db.backups", *args],
            cwd=Path(__file__).resolve().parents[1],
            env=environment,
            check=True,
            capture_output=True,
            text=True,
        )
        assert key not in result.stdout + result.stderr
    assert (backup / "database.enc").is_file()
    assert restored.is_file()


def test_restore_rehearsal_reports_inventory_and_rejects_unsafe_sources(client):
    source = Path(main.engine.url.database)
    source_digest = hashlib.sha256(source.read_bytes()).hexdigest()
    result = rehearse_sqlite_restore("sqlite:///" + str(source))
    assert result["status"] == "passed"
    assert result["database_type"] == "sqlite"
    assert result["table_count"] > 0
    assert len(result["artifact_sha256"]) == 64
    assert hashlib.sha256(source.read_bytes()).hexdigest() == source_digest
    with pytest.raises(ValueError, match="file-backed SQLite"):
        rehearse_sqlite_restore("postgresql://localhost/example")
    with pytest.raises(ValueError, match="application database"):
        rehearse_postgres_restore("postgresql://localhost/postgres")


def test_backup_key_rotation_keeps_old_backups_restorable(client, tmp_path, monkeypatch):
    source = Path(main.engine.url.database)
    database_url = "sqlite:///" + str(source)
    old_key, new_key = secrets.token_hex(32), secrets.token_hex(32)
    monkeypatch.setattr(settings, "signal_desk_backup_key", None)
    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", None)
    monkeypatch.setattr(settings, "signal_desk_backup_key", old_key)
    monkeypatch.setattr(settings, "signal_desk_backup_active_key_id", None)
    legacy_backup = tmp_path / "legacy-backup"
    legacy_manifest = create_backup(database_url, legacy_backup)
    legacy_manifest["encryption"].pop("key_id")  # Shape emitted before key IDs were added.
    (legacy_backup / "manifest.json").write_text(json.dumps(legacy_manifest), encoding="utf-8")

    monkeypatch.setattr(settings, "signal_desk_backup_key", None)
    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", json.dumps({"default": old_key, "backup-v1": old_key}))
    monkeypatch.setattr(settings, "signal_desk_backup_active_key_id", "backup-v1")
    old_backup = tmp_path / "backup-v1"
    old_manifest = create_backup(database_url, old_backup)
    assert old_manifest["encryption"]["key_id"] == "backup-v1"

    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", json.dumps({"default": old_key, "backup-v1": old_key, "backup-v2": new_key}))
    monkeypatch.setattr(settings, "signal_desk_backup_active_key_id", "backup-v2")
    new_backup = tmp_path / "backup-v2"
    new_manifest = create_backup(database_url, new_backup)
    assert new_manifest["encryption"]["key_id"] == "backup-v2"
    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", json.dumps({"backup-v1": old_key, "backup-v2": new_key}))
    with pytest.raises(ValueError, match="No configured backup key"):
        verify_backup(legacy_backup)
    monkeypatch.setattr(settings, "signal_desk_backup_keyring_json", json.dumps({"default": old_key, "backup-v1": old_key, "backup-v2": new_key}))
    assert verify_backup(legacy_backup) == legacy_manifest
    assert verify_backup(old_backup) == old_manifest
    assert verify_backup(new_backup) == new_manifest

    old_restored = tmp_path / "restored-v1.db"
    new_restored = tmp_path / "restored-v2.db"
    legacy_restored = tmp_path / "restored-legacy.db"
    assert restore_backup(legacy_backup, legacy_restored)["alembic_revision"] == legacy_manifest["alembic_revision"]
    assert restore_backup(old_backup, old_restored)["alembic_revision"] == old_manifest["alembic_revision"]
    assert restore_backup(new_backup, new_restored)["alembic_revision"] == new_manifest["alembic_revision"]
