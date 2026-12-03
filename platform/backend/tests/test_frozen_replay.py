import json
from pathlib import Path


def test_v2_counterexample_and_pilot_gate(client):
    fixture = Path(__file__).resolve().parents[2] / "experiments/extraction-span-v2/desk-replay.json"
    response = client.post("/api/v1/decisions/extraction/runs", json=json.loads(fixture.read_bytes()))
    assert response.status_code == 201
    evidence = response.json()["evidence"]
    assert evidence["assessment"]["action"] == "reject"
    assert evidence["assessment"]["case_id"] == "N01"
    assert evidence["summary"]["eligible"] is False
    n01 = next(row for row in evidence["rows"] if row["id"] == "N01")
    assert n01["candidate"]["text"] == "L15"
    assert n01["span_key"]["sufficient_line"] == "L11"
    assert not n01["candidate"]["passed"]
