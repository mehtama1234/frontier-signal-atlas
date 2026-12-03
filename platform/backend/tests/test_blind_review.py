import json
from pathlib import Path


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
    assert receipt["reviewer"]=="Test reviewer"
    assert len({r["case"] for r in receipt["judgments"]})==6
    assert sum(r["policy"]=="candidate" for r in receipt["judgments"])==3
    assert sum(r["accepted_answerable"] for r in receipt["judgments"])==0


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
