from copy import deepcopy

import pytest

URL = "/api/v1/decisions/extraction"
SIGN = {
    "inspected_cases": ["cascade", "latency", "transfer", "abstain"],
    "reviewer": "Test reviewer",
    "action": "pilot",
    "rationale": "Keep contested briefs on deep reasoning.",
    "reopen_when": "A qualifier escapes review.",
}


def test_paired_replay_and_signoff(client):
    assert client.get(URL).json()["latest"] is None
    run = client.post(URL + "/runs", json={}).json()
    evidence = run["evidence"]
    assert evidence["summary"]["eligible"]
    assert evidence["summary"]["policies"]["candidate"]["accepted"] == 4
    assert evidence["summary"]["policies"]["baseline"]["per_accepted"] == pytest.approx(
        0.34
    )
    path = URL + "/runs/" + run["id"]
    assert (
        client.post(
            path + "/review", json={**SIGN, "vetoes": ["cascade:candidate"]}
        ).status_code
        == 422
    )
    assert (
        client.post(path + "/review", json={**SIGN, "inspected_cases": []}).status_code
        == 422
    )
    assert client.post(path + "/review", json=SIGN).status_code == 200
    assert client.post(path + "/review", json=SIGN).status_code == 409
    assert client.get(URL).json()["latest"]["review"]["reviewer"] == "Test reviewer"
    unsafe = client.post(URL + "/runs", json={"scope": "all"}).json()
    assert not unsafe["evidence"]["summary"]["eligible"]
    assert client.get(path).json()["review"]["action"] == "pilot"
    path = URL + "/runs/" + unsafe["id"] + "/review"
    assert client.post(path, json=SIGN).status_code == 422
    assert client.post(path, json={**SIGN, "action": "reject"}).status_code == 200


def test_team_traces_charge_for_failed_outputs(client):
    rows = deepcopy(client.get(URL).json()["template"])
    rows[0]["cheap"]["citation"] = "other source"
    rows[0]["cheap"]["attempts"] = 2
    body = {
        "dataset": "reviewed cases v1",
        "baseline_model": "deep v1",
        "cheaper_model": "fast v2",
        "origin": "team",
        "cases": rows,
        "reviewer_hourly_usd": 0,
    }
    run = client.post(URL + "/runs", json=body).json()
    summary = run["evidence"]["summary"]
    assert not summary["eligible"]
    assert summary["policies"]["candidate"]["accepted"] == 3
    assert abs(summary["policies"]["candidate"]["spend"] - 0.21) < 1e-9
    assert (
        client.post(URL + "/runs", json={**body, "cases": rows[:2]}).status_code == 422
    )
    assert client.post(URL + "/runs", json={"origin": "team"}).status_code == 422


def test_decision_runs_are_signed_and_tenant_scoped(client, agent_auth):
    assert client.get(URL, headers={"Authorization": ""}).status_code == 401
    run = client.post(URL + "/runs", json={}).json()
    other = {"Authorization": f"Bearer {agent_auth(tenant='tenant:other')}"}
    assert client.get(URL + "/runs/" + run["id"], headers=other).status_code == 404
    assert client.get(URL, headers=other).json()["latest"] is None
    assert client.get(URL + "/runs/" + run["id"] + "/outcomes", headers=other).status_code == 404
    read_only = {"Authorization": f"Bearer {agent_auth(scopes=['decision:read'])}"}
    assert client.post(URL + "/runs", json={}, headers=read_only).status_code == 403
    reviewer = {"Authorization": f"Bearer {agent_auth(roles=['operator'], scopes=['decision:review'])}"}
    assert client.post(URL + "/runs/" + run["id"] + "/review", json=SIGN, headers=reviewer).status_code == 403
