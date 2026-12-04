import json
from pathlib import Path


def test_masked_assignment_retry_persistence_and_unblinding(client):
    fixture = Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    base = "/api/v1/decisions/extraction"
    run = client.post(base+"/runs",json=json.loads(fixture.read_bytes())).json()
    view = client.post(base+"/runs/"+run["id"]+"/blind",json={"reviewer":"Pseudonym 7"}).json()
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
    assert receipt["reviewer"]=="Pseudonym 7"
    assert receipt["reviewer_subject"]=="user:test-operator"
    assert receipt["reviewer_tenant_id"]=="tenant:test"
    assert len({r["case"] for r in receipt["judgments"]})==6
    assert {row["reviewed_by_subject"] for row in receipt["judgments"]}=={"user:test-operator"}
    assert {row["reviewed_by_tenant_id"] for row in receipt["judgments"]}=={"tenant:test"}
    assert sum(r["policy"]=="candidate" for r in receipt["judgments"])==3
    assert sum(r["accepted_answerable"] for r in receipt["judgments"])==0


def test_blind_session_is_bound_to_creator_subject_within_tenant(client, agent_auth):
    from app.routers.blind_review import BlindSession

    fixture = Path(__file__).resolve().parents[2]/"experiments/extraction-span-v2/desk-replay.json"
    base = "/api/v1/decisions/extraction"
    run = client.post(base+"/runs",json=json.loads(fixture.read_bytes())).json()
    view = client.post(base+"/runs/"+run["id"]+"/blind",json={"reviewer":"Alias not identity"}).json()
    path = base+"/blind/"+view["session_id"]
    peer_headers = {"Authorization": f"Bearer {agent_auth(subject='user:same-tenant-peer')}"}
    payload = dict(item=view["item"], final_selection=view["selection"], resolution="accept",
                   verify_seconds=1, correct_seconds=0, escalate_seconds=0)

    assert client.get(path, headers=peer_headers).status_code == 404
    assert client.post(path, json=payload, headers=peer_headers).status_code == 404
    assert client.get(path).json() == view
    assert client.post(path, json=payload).status_code == 200
    view = client.get(path).json()
    while view.get("item"):
        next_payload = dict(item=view["item"], final_selection=view["selection"], resolution="accept",
                            verify_seconds=1, correct_seconds=0, escalate_seconds=0)
        view = client.post(path, json=next_payload).json()
    assert client.get(path, headers=peer_headers).status_code == 404
    assert client.post(path, json=payload, headers=peer_headers).status_code == 404
    assert client.get(path+"/receipt", headers=peer_headers).status_code == 200

    legacy = BlindSession(id="legacy-unowned-session", run_id=run["id"], reviewer="Legacy alias",
                          items=[], answers=[], cursor=0)
    with client.sessions() as db:
        db.add(legacy)
        db.commit()
    assert client.get(base+"/blind/legacy-unowned-session").status_code == 404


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


def test_pilot_requires_passing_quality_and_priced_completed_session(client, agent_auth):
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
    reviewer={"Authorization": f"Bearer {agent_auth(subject='user:reviewer', roles=['reviewer'], scopes=['decision:review','decision:read'])}"}
    sign=dict(action="pilot",reviewer="Synthetic reviewer",rationale="Test fixture",
              reopen_when="Test condition",inspected_cases=[c["id"] for c in cases])
    assert client.get(run_path+"/review-receipt").status_code==409
    assert client.post(run_path+"/review",json=sign,headers=reviewer).status_code==422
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
    assert client.post(run_path+"/review",json={**sign,"cost_review":unknown},headers=reviewer).status_code==422
    price=client.post(run_path+"/cost-preview",json=cost).json()
    assert price["lower_cost"]
    for p in price["policies"].values():
        assert p["human_accepted_answerable"]==20
    signed=client.post(run_path+"/review",json={**sign,"cost_review":cost},headers=reviewer).json()
    assert signed["review"]["summary"]["human_economics"]==price
    assert client.get(run_path).json()["review"]==signed["review"]
    receipt=client.get(run_path+"/review-receipt",headers=reviewer).json()
    assert receipt["run"]==signed
    assert receipt["blinded_review"]["run_id"]==run["id"]
    assert receipt["blinded_review"]["reviewer"]=="Synthetic timer"
    assert len(receipt["blinded_review"]["judgments"])==60
    assert all("item" not in row for row in receipt["blinded_review"]["judgments"])
