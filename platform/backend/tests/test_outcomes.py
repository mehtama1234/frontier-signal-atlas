from uuid import uuid4

from test_decisions import URL, SIGN


def test_signed_sample_reopens_without_overwriting_review(client, agent_auth):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    reviewer = {"Authorization": f"Bearer {agent_auth(subject='user:outcome-reviewer', roles=['reviewer'], scopes=['decision:review'])}"}
    sample = dict(
        sample_id=str(uuid4()),
        environment="shadow",
        source="audit batch A",
        observer="Reviewer",
        audited=10,
        unsupported=1,
        note="One inaccurate claim",
    )
    assert client.post(path + "/outcomes", json=sample).status_code == 409
    signed = client.post(
        path + "/review", json={**SIGN, "action": "hold", "max_unsupported_pct": 10}, headers=reviewer
    ).json()["review"]
    assert not client.post(path + "/outcomes", json=sample).json()["reopen"]
    assert client.post(path + "/outcomes", json=sample).status_code == 200
    assert (
        client.post(path + "/outcomes", json={**sample, "unsupported": 2}).status_code
        == 409
    )
    assert (
        client.post(
            path + "/outcomes", json={**sample, "environment": "production"}
        ).status_code
        == 422
    )
    assert (
        client.post(path + "/outcomes", json={**sample, "unsupported": 11}).status_code
        == 422
    )
    assert client.post(
        path + "/outcomes", json={**sample, "sample_id": str(uuid4()), "unsupported": 2}
    ).json()["reopen"]
    state = client.get(path + "/outcomes").json()
    assert state["needs_review"] and len(state["observations"]) == 2
    assert client.get(path).json()["review"] == signed

    assert client.get(URL).json()["history"][0]["status"] == "reopen for review"


def test_source_line_verification(client):
    cases = client.get(URL).json()["template"]
    case = cases[0]
    case.update(
        passage="L11 Direct answer.\nL15 Distractor.",
        span_key={
            "lines": {"L11": "Direct answer.", "L15": "Distractor."},
            "sufficient_line": "L11",
        },
    )
    case["deep"]["text"] = "L11"
    case["cheap"]["text"] = "L15"
    body = dict(
        origin="team",
        cases=cases,
        dataset="frozen",
        baseline_model="deep",
        cheaper_model="cheap",
    )
    response = client.post(URL + "/runs", json=body)
    row = response.json()["evidence"]["rows"][0]
    assert row["baseline"]["verified_quote"] == "Direct answer."
    assert row["candidate"]["verified_quote"] is None and not row["candidate"]["passed"]
    case["span_key"]["lines"]["L11"] = "Unpinned"
    assert client.post(URL + "/runs", json=body).status_code == 422


def test_partial_cost_blocks_pilot(client, agent_auth):
    run = client.post(URL + "/runs", json={"cost_scope": "provider_fees_only"}).json()
    reviewer = {"Authorization": f"Bearer {agent_auth(subject='user:cost-reviewer', roles=['reviewer'], scopes=['decision:review'])}"}
    assert not run["evidence"]["summary"]["eligible"]
    assert (
        client.post(URL + "/runs/" + run["id"] + "/review", json=SIGN, headers=reviewer).status_code
        == 422
    )


def test_span_assessment_prioritizes_routing_regression(client):
    cases = client.get(URL).json()["template"]
    for case in cases:
        absent = case["kind"] == "insufficient"
        case.update(passage="L1 Answer.\nL2 Distractor.", span_key={
            "lines": {"L1": "Answer.", "L2": "Distractor."},
            "sufficient_line": None if absent else "L1"})
        for model in ("deep", "cheap"):
            case[model].update(text="ABSENT" if absent else "L1", citation=case["source"])
    body = dict(origin="team", cases=cases, dataset="paired", baseline_model="deep",
                cheaper_model="cheap", cost_scope="provider_fees_only")
    def assessment():
        response = client.post(URL+"/runs", json=body)
        assert response.status_code == 201
        return response.json()["evidence"]["assessment"]
    assert assessment()["action"] == "hold"
    cases[0]["cheap"]["text"] = "L2"
    cases[0]["deep"]["text"] = "L2"
    cases[1]["cheap"]["text"] = "L2"
    result = assessment()
    assert result["action"] == "reject" and result["case_id"] == cases[1]["id"]
