import shutil
from pathlib import Path


def test_opening_published_evidence_is_idempotent(client, tmp_path, monkeypatch):
    experiments = Path(__file__).resolve().parents[2] / "experiments"
    frozen = tmp_path / "extraction-span-v2"
    frozen.mkdir()
    shutil.copyfile(experiments / frozen.name / "desk-replay.json", frozen / "desk-replay.json")
    monkeypatch.setenv("EXPERIMENTS_ROOT", str(tmp_path))
    base = "/api/v1/decisions/extraction"
    listing = client.get(base).json()
    assert listing["latest"] is None
    first = client.post(base + "/published").json()
    assert first["id"] == listing["published"]["id"]
    assert first["evidence"]["assessment"]["action"] == "reject"
    assert client.post(base + "/published").json() == first
    assert len(client.get(base).json()["history"]) == 1
