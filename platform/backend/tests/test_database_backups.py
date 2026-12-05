from pathlib import Path
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app import main
from app.db.backups import create_backup, restore_backup, verify_backup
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
