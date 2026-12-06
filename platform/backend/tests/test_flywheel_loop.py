from datetime import datetime, timezone
import json
from uuid import uuid4

from sqlalchemy import text
from app.db.models import DepartmentRun, WatchlistSignal
from app.routers.decisions import DecisionRun


def test_fabric_telemetry_on_research_paper_to_mml(client, monkeypatch):
    from app.services import agent_dag

    monkeypatch.setattr(agent_dag, "execute", lambda _path: {
        "metrics": {"synthetic_gate_fixture": 1},
    })
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "research-paper-to-mml"}).json()["id"]
    halted = client.get(f"{path}/{rid}").json()
    assert halted["status"] == "halted"
    assert halted["fabric_ms_saved"] > 0

    assert client.post(f"{path}/{rid}/gates/meaning_review/approve").status_code == 200
    completed = client.get(f"{path}/{rid}").json()
    assert completed["status"] == "completed"
    assert completed["tokens_saved_by_routing"] > 0
    assert completed["fabric_ms_saved"] > halted["fabric_ms_saved"]

    passed_events = [e for e in completed["events"] if e.get("status") == "passed"]
    # 5 automated nodes + 1 human approval event
    automated_passed = [e for e in passed_events if "fabric_ms_saved" in e]
    assert len(automated_passed) == 5
    assert all(e["fabric_ms_saved"] > 0 for e in automated_passed)
    assert round(sum(e["fabric_ms_saved"] for e in automated_passed), 2) == completed["fabric_ms_saved"]

    telem = client.get("/api/v1/departments/telemetry").json()
    assert telem["completed_runs"] >= 1
    assert telem["total_tokens_saved"] >= completed["tokens_saved_by_routing"]
    assert telem["total_fabric_ms_saved"] >= completed["fabric_ms_saved"]


def test_watchlist_audit_records_summary_event(client):
    with client.sessions() as db:
        if not db.query(WatchlistSignal).first():
            db.add(
                WatchlistSignal(
                    id="SIG-CI-01",
                    theme_slug="ci-fallback-theme",
                    kpi="test_kpi",
                    baseline_dec_2026="10%",
                    bull_confirmation_2027=">= 20%",
                    bear_disproof_2027="< 10%",
                    cadence="monthly",
                    status="watching",
                )
            )
            db.commit()
    path = "/api/v1/departments/runs"
    rid = client.post(path, json={"blueprint_id": "2027-watchlist-audit"}).json()["id"]
    run = client.get(f"{path}/{rid}").json()
    assert run["status"] == "completed"
    assert run["fabric_ms_saved"] > 0
    assert len(run["watchlist_audits"]) == 1

    audit = run["watchlist_audits"][0]
    assert audit["event_type"] == "watchlist_audit"
    assert audit["watchlist_count"] > 0
    assert len(audit["watchlist_signal_ids"]) == audit["watchlist_count"]
    assert audit["fabric_ms_saved"] == run["fabric_ms_saved"]

    telem = client.get("/api/v1/departments/telemetry").json()
    assert len(telem["watchlist_audits"]) >= 1
    assert telem["watchlist_audits"][0]["run_id"] == rid


def test_halted_verifier_emits_flywheel_alert_and_shadow_observation(client, monkeypatch):
    from app.services import agent_dag as agents

    original = agents.produce

    def fail_implement(db, role, prior):
        if role == "implement":
            raise ValueError("Invalid artifact")
        return original(db, role, prior)

    monkeypatch.setattr(agents, "produce", fail_implement)

    # Seed a DecisionRun so the halted verifier appends a deterministic shadow observation.
    dec_id = "dec-flywheel-shadow-1"
    with client.sessions() as db:
        db.add(
            DecisionRun(
                id=dec_id,
                created_at=datetime.now(timezone.utc).isoformat(),
                evidence={"origin": "team", "rows": []},
                review={"action": "pilot", "max_unsupported_pct": 5},
            )
        )
        db.commit()

    path = "/api/v1/departments/runs"
    rid = client.post(path, json={
        "blueprint_id": "code-pr-verifier-dept",
        "decision_run_id": dec_id,
    }).json()["id"]
    run = client.get(f"{path}/{rid}").json()
    assert run["status"] == "halted"
    assert len(run["flywheel_alerts"]) == 1

    alert = run["flywheel_alerts"][0]
    assert alert["event_type"] == "flywheel_alert"
    assert alert["role"] == "implement"
    assert alert["status"] == "halted"
    assert alert["decision_run_id"] == dec_id
    assert alert["origin_observation"]["agent_run_id"] == rid
    assert alert["origin_observation"]["node_id"] == alert["node_id"]
    assert alert["additional_evidence_required"]
    assert alert["shadow_observation"]["environment"] == "shadow"
    assert alert["shadow_observation"]["condition_observed"] is True
    assert alert["shadow_observation"]["origin_observation"] == alert["origin_observation"]

    outcomes = client.get(f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes").json()
    assert outcomes["needs_review"] is True
    assert len(outcomes["observations"]) == 1
    assert outcomes["observations"][0]["sample_id"] == alert["shadow_observation"]["sample_id"]
    assert outcomes["observations"][0]["reopen"] is True
    assert outcomes["observations"][0]["origin_observation"] == alert["origin_observation"]
    assert outcomes["observations"][0]["additional_evidence_required"] == alert["additional_evidence_required"]
    assert len(alert["origin_observation"]["sha256"]) == 64

    review_body = {
            "sample_id": str(uuid4()),
            "source": "AgentOS verifier receipt",
            "observer": "Reviewer",
            "environment": "shadow",
            "audited": 1,
            "unsupported": 1,
            "condition_observed": True,
            "origin_observation": {
                "kind": "agent_verifier_event",
                "id": alert["origin_observation"]["id"],
            },
            "additional_evidence_required": "Run the verifier independently against the pinned artifact.",
            "note": "The verifier attempt remains unresolved pending independent evidence.",
        }
    resolved_origin = client.post(
        f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes", json=review_body
    )
    assert resolved_origin.status_code == 200, resolved_origin.text
    linked_outcomes = client.get(f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes").json()
    resolved = next(
        row for row in linked_outcomes["observations"]
        if row["origin_observation"].get("kind") == "agent_verifier_event"
        and row["sample_id"] != alert["shadow_observation"]["sample_id"]
    )
    assert resolved["reopen"] is True
    assert resolved["origin_observation"]["kind"] == "agent_verifier_event"
    assert len(resolved["origin_observation"]["sha256"]) == 64
    assert resolved["origin_observation"]["sha256"] == alert["origin_observation"]["sha256"]

    with client.sessions() as db:
        agent_run = db.get(DepartmentRun, rid)
        forged_events = [
            {**event, "reason": "tampered after recording"}
            if event.get("event_type") == "flywheel_alert"
            else event
            for event in agent_run.events
        ]
        # Model a database-side edit that bypasses ORM append guards. API readers
        # must still detect the mismatch against the immutable event ledger.
        db.execute(text("UPDATE department_runs SET events=:events WHERE id=:run_id"),
                   {"events": json.dumps(forged_events), "run_id": rid})
        db.commit()
    review_body["sample_id"] = str(uuid4())
    tampered = client.post(
        f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes", json=review_body
    )
    assert tampered.status_code == 409


def test_agent_failure_does_not_attach_to_unrelated_latest_decision(client, monkeypatch):
    from app.services import agent_dag as agents

    original = agents.produce

    def fail_implement(db, role, prior):
        if role == "implement":
            raise ValueError("Invalid artifact")
        return original(db, role, prior)

    monkeypatch.setattr(agents, "produce", fail_implement)
    dec_id = "dec-unlinked-flywheel"
    with client.sessions() as db:
        db.add(DecisionRun(
            id=dec_id,
            created_at=datetime.now(timezone.utc).isoformat(),
            evidence={"origin": "team", "rows": []},
            review={"action": "pilot", "max_unsupported_pct": 5},
        ))
        db.commit()

    run_path = "/api/v1/departments/runs"
    rid = client.post(run_path, json={"blueprint_id": "code-pr-verifier-dept"}).json()["id"]
    alert = client.get(f"{run_path}/{rid}").json()["flywheel_alerts"][0]
    assert alert["decision_run_id"] is None
    assert alert["origin_observation"]["agent_run_id"] == rid
    assert client.get(f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes").json()["observations"] == []
    rejected = client.post(
        f"/api/v1/decisions/extraction/runs/{dec_id}/outcomes",
        json={
            "sample_id": str(uuid4()),
            "source": "Unlinked verifier event",
            "observer": "Reviewer",
            "environment": "shadow",
            "audited": 1,
            "unsupported": 1,
            "condition_observed": True,
            "origin_observation": {
                "kind": "agent_verifier_event",
                "id": alert["origin_observation"]["id"],
            },
            "additional_evidence_required": "Name the signed DecisionRun link.",
            "note": "Must not attach without explicit link.",
        },
    )
    assert rejected.status_code == 422


def test_agent_link_requires_existing_signed_decision_run(client):
    path = "/api/v1/departments/runs"
    assert client.post(path, json={
        "blueprint_id": "code-pr-verifier-dept",
        "decision_run_id": "missing-decision",
    }).status_code == 404
    from app.routers.decisions import DecisionRun
    with client.sessions() as db:
        db.add(DecisionRun(
            id="dec-needs-review",
            created_at=datetime.now(timezone.utc).isoformat(),
            evidence={"origin": "team", "rows": []},
            review=None,
        ))
        db.commit()
    assert client.post(path, json={
        "blueprint_id": "code-pr-verifier-dept",
        "decision_run_id": "dec-needs-review",
    }).status_code == 409
