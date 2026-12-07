import json
from pathlib import Path

import pytest

from app.routers.blind_review import BlindSession


def test_masked_assignment_retry_persistence_and_unblinding(client):
    fixture = Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    base = "/api/v1/decisions/extraction"
    run = client.post(base+"/runs",json=json.loads(fixture.read_bytes())).json()
    view = client.post(base+"/runs/"+run["id"]+"/blind",json={"reviewer":"Test reviewer"}).json()
    path = base+"/blind/"+view["session_id"]
    assert client.get(path+"/receipt").status_code == 409
    while view.get("item"):
        assert set(view)=={"session_id","completed","total","item","question","lines","selection"}
        assert client.get(path).json()==view
        payload = dict(item=view["item"],final_selection=view["selection"],resolution="accept",
                       verify_seconds=3,correct_seconds=0,escalate_seconds=0)
        updated = client.post(path,json=payload)
        assert updated.status_code==200
        assert client.post(path,json=payload).json()==updated.json()
        assert client.post(path,json={**payload,"verify_seconds":4}).status_code==409
        view=updated.json()
    receipt = client.get(path+"/receipt").json()
    assert receipt["reviewer"]=="ci-reviewer"
    assert receipt["authenticated_reviewer_id"] == "ci-reviewer"
    assert receipt["tenant_id"] == "legacy"
    assert len({r["case"] for r in receipt["judgments"]})==6
    assert all("item" not in row for row in receipt["judgments"])
    assert sum(r["policy"]=="candidate" for r in receipt["judgments"])==3
    assert sum(r["accepted_answerable"] for r in receipt["judgments"])==0


def test_blind_session_persists_immutable_tenant_and_authenticated_reviewer(client, monkeypatch):
    fixture = Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    base = "/api/v1/decisions/extraction"
    run = client.post(base+"/runs", json=json.loads(fixture.read_bytes())).json()
    view = client.post(base+"/runs/"+run["id"]+"/blind", json={"reviewer":"untrusted body label"}).json()
    with client.sessions() as db:
        session = db.get(BlindSession, view["session_id"])
        assert session.tenant_id == "legacy"
        assert session.authenticated_reviewer_id == "ci-reviewer"
        session.authenticated_reviewer_id = "forged-reviewer"
        with pytest.raises(ValueError, match="ownership and reviewer attribution are immutable"):
            db.commit()
        db.rollback()
    from app.routers import blind_review
    monkeypatch.setattr(blind_review, "atlas_principal_tenant", lambda _reviewer: "other-tenant")
    assert client.get(base+"/blind/"+view["session_id"]).status_code == 404


def test_factorial_uses_frozen_floors_and_keeps_machine_cost_unknown(client):
    fixture = Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    body=json.loads(fixture.read_bytes())
    cases=[]
    for i in range(10):
        for row in body["cases"]:
            cases.append({**row,"id":f"{row['id']}-{i}"})
    body.update(cases=cases,factorial_control=dict(plan_sha256="0"*64,results_sha256="1"*64,
                reference_model="fixture reference",reference_sufficient=33))
    result=client.post("/api/v1/decisions/extraction/runs",json=body)
    assert result.status_code==201
    evidence=result.json()["evidence"]
    assert evidence["quality_gates"]["missing_accuracy"]
    assert not evidence["quality_gates"]["reference_valid"]
    assert not evidence["quality_gates"]["routine_sufficient"]
    assert evidence["assessment"]["action"]=="reject"
    assert not evidence["summary"]["eligible"]


def test_pilot_requires_passing_quality_and_priced_completed_session(client):
    fixture=Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    body=json.loads(fixture.read_bytes())
    cases=[]
    for i in range(10):
        for row in body["cases"]:
            correct=row["span_key"]["sufficient_line"] or "ABSENT"
            cases.append({**row,"id":f"{row['id']}-{i}",
                          "deep":{**row["deep"],"text":correct,"cpu_seconds":4},
                          "cheap":{**row["cheap"],"text":correct,"cpu_seconds":1}})
    body.update(cases=cases,factorial_control=dict(plan_sha256="0"*64,results_sha256="1"*64,
                reference_model="fixture reference",reference_sufficient=40))
    base="/api/v1/decisions/extraction"
    run=client.post(base+"/runs",json=body).json()
    run_path=base+"/runs/"+run["id"]
    sign=dict(action="pilot",reviewer="Synthetic reviewer",rationale="Test fixture",
              reopen_when="Test condition",inspected_cases=[c["id"] for c in cases])
    assert client.get(run_path+"/review-receipt").status_code==409
    assert client.post(run_path+"/review",json=sign).status_code==422
    view=client.post(run_path+"/blind",json={"reviewer":"Synthetic timer"}).json()
    sid=view["session_id"]
    cost=dict(session_id=sid,rate_source="Fixture rates",hourly_wage_usd=30,cpu_hour_usd=2)
    assert client.post(run_path+"/cost-preview",json=cost).status_code==409
    while view.get("item"):
        view=client.post(base+"/blind/"+sid,json=dict(item=view["item"],resolution="accept",
                         final_selection=view["selection"],verify_seconds=1,correct_seconds=0,
                         escalate_seconds=0)).json()
    unknown={**cost,"cpu_hour_usd":None}
    assert not client.post(run_path+"/cost-preview",json=unknown).json()["lower_cost"]
    assert client.post(run_path+"/review",json={**sign,"cost_review":unknown}).status_code==422
    price=client.post(run_path+"/cost-preview",json=cost).json()
    assert price["lower_cost"]
    for p in price["policies"].values():
        assert p["human_accepted_answerable"]==20
    signed=client.post(run_path+"/review",json={**sign,"cost_review":cost}).json()
    assert signed["review"]["summary"]["human_economics"]==price
    assert client.get(run_path).json()["review"]==signed["review"]
    receipt=client.get(run_path+"/review-receipt").json()
    assert receipt["run"]==signed
    assert receipt["blinded_review"]["run_id"]==run["id"]
    assert receipt["blinded_review"]["reviewer"]=="ci-reviewer"
    assert len(receipt["blinded_review"]["judgments"])==60
    assert all("item" not in row for row in receipt["blinded_review"]["judgments"])
