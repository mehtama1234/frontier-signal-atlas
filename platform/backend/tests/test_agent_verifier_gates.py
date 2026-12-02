def test_retry_and_stream(client):
    path = "/api/v1/departments/runs"
    rid = client.post(
        path,
        json={
            "blueprint_id": "code-pr-verifier-dept",
            "inject_failure_on_node": "pytest",
        },
    ).json()["id"]
    run = client.get(path + "/" + rid).json()
    assert run["status"] == "completed" and run["tokens_saved_by_routing"] > 0
    assert run["nodes"][2]["retries"] == 1
    stream = client.get(path + "/" + rid + "/stream").text
    assert stream.index('"status": "retrying"') < stream.index("Started security_lint")
    assert client.post(path + "/" + rid + "/gates/pytest/approve").status_code == 409


def test_human_gate(client):
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "research-paper-to-mml"}).json()["id"]
    url = path + "/" + rid
    state = client.get(url).json()
    assert state["status"] == "halted" and state["nodes"][-1]["status"] == "pending"
    assert client.post(url + "/gates/meaning_review/approve").status_code == 200
    assert client.get(url).json()["status"] == "completed"


def test_failed_verifier_exhausts_local_retries(client, monkeypatch):
    from app.services import agent_dag as agents

    original = agents.produce

    def fail(db, role, prior):
        if role == "implement":
            raise ValueError("Invalid artifact")
        return original(db, role, prior)

    monkeypatch.setattr(agents, "produce", fail)
    url = "/api/v1/departments/runs"
    rid = client.post(url, json={"blueprint_id": "code-pr-verifier-dept"}).json()["id"]
    state = client.get(url + "/" + rid).json()
    assert state["status"] == "halted"
    assert [n["status"] for n in state["nodes"]] == [
        "passed",
        "escalated",
        "pending",
        "pending",
    ]
    assert state["nodes"][1]["retries"] == 1
