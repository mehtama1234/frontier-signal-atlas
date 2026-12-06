import hashlib
import json
import time
from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import text

from app.config import settings
from app.db.models import (
    AgentRunJobRecord,
    DepartmentRun,
    LabExecutionEvent,
    LabExecutionJobRecord,
    PublicationDeliveryEventRecord,
    PublicationOutboxRecord,
    WatchlistAgentRunLinkRecord,
    WatchlistObservationRecord,
    WatchlistPublicationOutboxRecord,
    WatchlistSignal,
    WorkNodeRecord,
)
from app.services.agent_jobs import _canonical_digest
from app.services.reviewer_auth import authenticated_reviewer


def test_operations_summary_is_tenant_scoped_and_redacts_synthetic_payloads(client, monkeypatch):
    from app.routers import operations as operations_router

    monkeypatch.setattr(settings, "lab_worker_url", "http://lab-worker:8001")
    monkeypatch.setattr(settings, "lab_worker_token", "worker-token-that-must-not-be-exposed")
    class WorkerHealth:
        def raise_for_status(self):
            return None

        def json(self):
            return {"status": "ok", "admission": "available", "active_executions": 0,
                    "concurrency_limit": 1, "capacity_scope": "single_worker_process"}

    monkeypatch.setattr(operations_router.httpx, "get", lambda *_args, **_kwargs: WorkerHealth())
    tokens = {
        "alpha": "operations-tenant-alpha-token-long-000000000000",
        "beta": "operations-tenant-beta-token-long-0000000000000",
        "alpha_observer": "operations-alpha-observer-token-long-0000000000",
        "observer": "operations-no-capability-token-long-00000000",
    }
    policy = {"version": 2, "principals": {
        "alpha": {"token": tokens["alpha"], "tenant_id": "alpha", "capabilities": ["operations.read"]},
        "beta": {"token": tokens["beta"], "tenant_id": "beta", "capabilities": ["operations.read"]},
        "alpha.observer": {"token": tokens["alpha_observer"], "tenant_id": "alpha", "capabilities": ["operations.read"]},
        "observer": {"token": tokens["observer"], "tenant_id": "observer", "capabilities": ["agent.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    monkeypatch.setattr(settings, "agentos_global_concurrency_limit", 2)
    monkeypatch.setattr(settings, "agentos_tenant_concurrency_limit", 3)
    from app import main
    from app.services.agent_jobs import ensure_agent_job_coordinator_slots
    ensure_agent_job_coordinator_slots(main.engine)
    client.app.dependency_overrides.pop(authenticated_reviewer, None)

    def headers(tenant):
        return {"Authorization": f"Bearer {tokens[tenant]}"}

    with client.sessions() as db:
        signal_id = db.query(WatchlistSignal.id).first()
        if signal_id is None:
            db.add(WatchlistSignal(
                id="SYNTHETIC-OPERATIONS-CI-SIGNAL",
                theme_slug="synthetic-operations-fixture",
                kpi="fixture-only-kpi",
                baseline_dec_2026="unknown",
                bull_confirmation_2027="unknown",
                bear_disproof_2027="unknown",
                cadence="fixture",
            ))
            db.flush()
            signal_id = db.query(WatchlistSignal.id).filter_by(
                id="SYNTHETIC-OPERATIONS-CI-SIGNAL",
            ).one()
        signal_id = signal_id[0]
        for tenant, run_id in (("alpha", "ops-alpha-run"), ("beta", "ops-beta-run")):
            db.add(DepartmentRun(
                id=run_id, tenant_id=tenant, name="synthetic operations fixture",
                blueprint_id="2027-watchlist-audit", status="running", events=[],
            ))
            db.flush()
            context = {"fixture": "synthetic", "tenant": tenant}
            db.add(AgentRunJobRecord(
                run_id=run_id, tenant_id=tenant, status="queued",
                execution_context_json=context, context_sha256=_canonical_digest(context),
                attempts=0, lease_expires_at=None, updated_at=time.time(),
            ))
            db.add(WorkNodeRecord(
                id=f"{run_id}:node:0", run_id=run_id, tenant_id=tenant,
                step_order=0, role="synthetic_verifier", reasoning_mode="test",
                depends_on_json=[], gate_type="test_gate", gate_spec="synthetic",
                status="escalated", retries=0, max_retries=1,
                output_json={}, gate_log="Verifier-step budget exhausted before retry",
            ))
            queued_at = datetime.now(timezone.utc) - timedelta(seconds=120 if tenant == "alpha" else 45)
            db.add(LabExecutionJobRecord(
                id=f"ops-{tenant}-queued-lab", lab_id=f"frontier-signal-atlas:{'rsi' if tenant == 'alpha' else 'hpma'}",
                tenant_id=tenant, created_by=f"{tenant}.operator", created_at=queued_at.isoformat(),
                status="queued", attempts=1, available_at=time.time() + 300,
                lease_expires_at=None, lease_token=None, updated_at=time.time(), last_error=None,
            ))
            observation = WatchlistObservationRecord(
                id=f"ops-{tenant}-observation", tenant_id=tenant, signal_id=signal_id,
                proposed_status="watching", observed_value=1, unit="fixture units",
                evidence="synthetic evidence, not a real Atlas observation",
                evaluator="synthetic-ci", source_url="https://example.test/synthetic",
                notes="must never be returned by the operations summary",
            )
            db.add(observation)
            proposal_id = f"ops-{tenant}-proposal"
            db.add(WatchlistPublicationOutboxRecord(
                id=proposal_id, tenant_id=tenant, request_key=f"request-{tenant}",
                snapshot_sha256="a" * 64, payload_sha256="b" * 64,
                record_sha256="c" * 64, base_revision="d" * 40,
                observation_ids=[observation.id], payload_json={"fixture": "synthetic"},
            ))
            created_at = datetime.now(timezone.utc)
            event_json = {"status": "failed", "ci_status": "failure", "private_error": "synthetic-only-secret"}
            event_material = {
                "proposal_type": "watchlist_observation_candidates",
                "proposal_id": proposal_id,
                "event": event_json,
                "created_at": created_at.isoformat(),
                "tenant_id": tenant,
            }
            event_digest = hashlib.sha256(json.dumps(
                event_material, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            ).encode("utf-8")).hexdigest()
            db.add(PublicationDeliveryEventRecord(
                id=f"ops-{tenant}-event", tenant_id=tenant,
                proposal_type="watchlist_observation_candidates", proposal_id=proposal_id,
                report_key=f"report-{tenant}", event_sha256=("e" * 64 if tenant == "beta" else event_digest),
                event_json=event_json, created_at=created_at,
            ))
            review_proposal_id = f"ops-{tenant}-review-proposal"
            db.add(PublicationOutboxRecord(
                id=review_proposal_id, created_by=tenant,
                request_key=f"review-request-{tenant}", snapshot_sha256=("1" if tenant == "alpha" else "2") * 64,
                payload_sha256="3" * 64, record_sha256="4" * 64, base_revision="5" * 40,
                review_ids=[f"review-{tenant}"], payload_json={"fixture": "shared-ledger"},
            ))
            review_event_json = {
                "status": "published" if tenant == "alpha" else "failed",
                "ci_status": "success" if tenant == "alpha" else "failure",
                "private_error": f"{tenant}-review-event-private-detail",
            }
            review_event_material = {
                "proposal_type": "review_ledger", "proposal_id": review_proposal_id,
                "event": review_event_json, "created_at": created_at.isoformat(),
                "tenant_id": tenant, "recorded_by": tenant,
            }
            review_event_digest = hashlib.sha256(json.dumps(
                review_event_material, sort_keys=True, separators=(",", ":"), ensure_ascii=False,
            ).encode("utf-8")).hexdigest()
            db.add(PublicationDeliveryEventRecord(
                id=f"ops-{tenant}-review-event", tenant_id=tenant, recorded_by=tenant,
                proposal_type="review_ledger", proposal_id=review_proposal_id,
                report_key=f"review-report-{tenant}",
                event_sha256=("f" * 64 if tenant == "beta" else review_event_digest),
                event_json=review_event_json, created_at=created_at,
            ))
            if tenant == "alpha":
                db.add(WatchlistAgentRunLinkRecord(
                    observation_id=observation.id, agent_run_id=run_id,
                    agent_replay_run_id=None, meaning_review_id=None,
                    source_sha256="f" * 64, execution_plan_sha256="1" * 64,
                    decision_receipt_sha256="2" * 64, replay_input_sha256=None,
                    replay_comparison_sha256=None, reviewer="synthetic-ci",
                ))
        db.add(DepartmentRun(
            id="ops-alpha-expired-run", tenant_id="alpha", created_by="alpha.operator",
            name="synthetic expired recovery fixture", blueprint_id="2027-watchlist-audit",
            status="running", events=[
                {"event_type": "run_started", "started_by": "alpha.operator"},
                {"event_type": "agent_job_queued", "job_attempt": 0},
                {"event_type": "agent_job_claimed", "job_attempt": 1},
            ],
        ))
        db.flush()
        recovery_context = {"fixture": "expired-recovery"}
        db.add(AgentRunJobRecord(
            run_id="ops-alpha-expired-run", tenant_id="alpha", status="running",
            execution_context_json=recovery_context, context_sha256=_canonical_digest(recovery_context),
            attempts=1, lease_expires_at=time.time() - 42, updated_at=time.time(),
        ))
        for execution_id, tenant, lab_id, status, reason in (
            ("alpha-lab-rejected", "alpha", "rsi", "rejected", "Lab worker is at its local execution limit"),
            ("beta-lab-timeout", "beta", "hpma", "timed_out", "Lab execution exceeded its time budget"),
        ):
            db.add(LabExecutionEvent(
                id=f"{execution_id}-event", execution_id=execution_id,
                lab_id=f"frontier-signal-atlas:{lab_id}", tenant_id=tenant,
                created_by=f"{tenant}.operator", created_at=datetime.now(timezone.utc).isoformat(),
                status=status, reason=reason,
            ))
        db.commit()

    alpha = client.get("/api/v1/operations/summary", headers=headers("alpha"))
    beta = client.get("/api/v1/operations/summary", headers=headers("beta"))
    alpha_observer = client.get("/api/v1/operations/summary", headers=headers("alpha_observer"))
    assert alpha.status_code == beta.status_code == alpha_observer.status_code == 200
    a, b, ao = alpha.json(), beta.json(), alpha_observer.json()
    assert a["agent_jobs"]["queued"] == b["agent_jobs"]["queued"] == 1
    assert a["agent_jobs"]["verifier_failures"] == 1
    assert a["agent_jobs"]["budget_exhaustions"] == 1
    assert a["agent_jobs"]["tenant_concurrency_limit"] == 3
    assert a["agent_jobs"]["tenant_concurrency_limit_effective"] == 2
    assert a["agent_jobs"]["tenant_concurrency_scope"] == "current_process"
    assert a["lab_worker"]["status"] == "healthy"
    assert a["lab_worker"]["admission"] == "available"
    assert a["lab_worker"]["active_executions"] == 0
    assert a["lab_worker"]["attempt_counts"]["rejected"] == 1
    assert a["lab_worker"]["queue"]["queued"] == 1
    assert a["lab_worker"]["queue"]["running"] == 0
    assert a["lab_worker"]["queue"]["oldest_queued"]["execution_id"] == "ops-alpha-queued-lab"
    assert a["lab_worker"]["queue"]["oldest_queued_age_seconds"] >= 110
    assert a["lab_worker"]["queue"]["dispatch_policy"] == "round_robin_tenant_fifo"
    assert a["lab_worker"]["recent_attention"][0]["execution_id"] == "alpha-lab-rejected"
    assert b["lab_worker"]["queue"]["queued"] == 1
    assert b["lab_worker"]["queue"]["oldest_queued"]["execution_id"] == "ops-beta-queued-lab"
    assert 40 <= b["lab_worker"]["queue"]["oldest_queued_age_seconds"] <= 60
    assert "ops-beta-queued-lab" not in json.dumps(a["lab_worker"])
    assert b["lab_worker"]["attempt_counts"]["timed_out"] == 1
    assert b["lab_worker"]["recent_attention"][0]["execution_id"] == "beta-lab-timeout"
    assert "beta-lab-timeout" not in json.dumps(a["lab_worker"])
    assert "alpha-lab-rejected" not in json.dumps(b["lab_worker"])
    assert len(a["agent_jobs"]["expired_lease_recovery_queue"]) == 1
    recovery_item = a["agent_jobs"]["expired_lease_recovery_queue"][0]
    assert recovery_item["run_id"] == "ops-alpha-expired-run"
    assert recovery_item["created_by"] == "alpha.operator"
    assert recovery_item["latest_event_type"] == "agent_job_claimed"
    assert recovery_item["latest_event_sequence"] == 2
    assert len(recovery_item["latest_event_sha256"]) == 64
    assert b["agent_jobs"]["expired_lease_recovery_queue"] == []
    assert a["publication"]["publisher_failures"] == 1
    assert a["publication"]["ci_failures"] == 1
    assert a["publication"]["event_integrity_failures"] == 0
    assert a["publication"]["shared_review_ledger_proposals_created_by_principal"] == 1
    assert a["publication"]["shared_review_ledger_proposals_without_tenant_delivery_report"] == 0
    assert a["publication"]["shared_review_ledger_publisher_successes"] == 1
    assert a["publication"]["shared_review_ledger_ci_successes"] == 1
    assert a["publication"]["shared_review_ledger_event_integrity_failures"] == 0
    assert a["evidence"]["observations_with_run_or_hardware_link"] == 1
    assert b["evidence"]["observations_with_run_or_hardware_link"] == 0
    assert b["publication"]["publisher_failures"] == 0
    assert b["publication"]["event_integrity_failures"] == 1
    assert b["publication"]["shared_review_ledger_proposals_created_by_principal"] == 1
    assert b["publication"]["shared_review_ledger_event_integrity_failures"] == 1
    assert ao["publication"]["tenant_watchlist_proposals"] == 1
    assert ao["publication"]["shared_review_ledger_proposals_created_by_principal"] == 0
    assert ao["publication"]["shared_review_ledger_proposals_without_tenant_delivery_report"] == 0
    assert "alpha-review-event-private-detail" not in json.dumps(ao)
    assert "ops-beta-run" not in json.dumps(a)
    assert "synthetic-only-secret" not in json.dumps(a)
    assert "beta-review-event-private-detail" not in json.dumps(a)
    assert "alpha-review-event-private-detail" not in json.dumps(b)
    assert "must never be returned" not in json.dumps(a)
    assert "tenant_scoped_operational_snapshot" == a["evidence_class"]
    assert "worker-token-that-must-not-be-exposed" not in json.dumps(a)
    def worker_offline(*_args, **_kwargs):
        raise operations_router.httpx.ConnectError("worker endpoint unavailable")
    monkeypatch.setattr(operations_router.httpx, "get", worker_offline)
    offline = client.get("/api/v1/operations/summary", headers=headers("alpha")).json()
    assert offline["lab_worker"]["status"] == "unavailable"
    assert offline["lab_worker"]["admission"] == "unknown"
    assert "lab-worker" not in json.dumps(offline["lab_worker"])
    assert client.get("/api/v1/operations/summary", headers=headers("observer")).status_code == 403


def test_operations_summary_fails_closed_on_corrupt_agent_run_history(client, monkeypatch):
    token = "operations-integrity-alpha-token-long-000000000"
    policy = {"version": 2, "principals": {
        "alpha": {"token": token, "tenant_id": "alpha", "capabilities": ["operations.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    monkeypatch.setattr(settings, "lab_worker_url", None)
    monkeypatch.setattr(settings, "lab_worker_token", None)
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    with client.sessions() as db:
        db.add(DepartmentRun(
            id="ops-integrity-run", tenant_id="alpha", name="integrity fixture",
            blueprint_id="synthetic", status="completed", events=[],
        ))
        db.commit()
        db.execute(text("UPDATE department_runs SET events='[{\"event_type\":\"forged\"}]' WHERE id='ops-integrity-run'"))
        db.commit()

    response = client.get("/api/v1/operations/summary", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 409
    assert response.json()["detail"] == "AgentOS run event history failed integrity verification"


def test_operations_lab_queue_drain_is_durable_scoped_and_resumable(client, monkeypatch):
    from app.db.models import LabDefinition, LabExecutionJobRecord
    from app.services import lab_jobs
    from sqlalchemy import select

    manager_token = "operations-lab-manager-token-long-000000000000"
    reader_token = "operations-lab-reader-token-long-0000000000000"
    policy = {"version": 2, "principals": {
        "manager": {"token": manager_token, "tenant_id": "alpha", "capabilities": ["operations.read", "operations.manage"]},
        "reader": {"token": reader_token, "tenant_id": "alpha", "capabilities": ["operations.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    monkeypatch.setattr(settings, "lab_worker_url", None)
    monkeypatch.setattr(settings, "lab_worker_token", None)
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    manager = {"Authorization": f"Bearer {manager_token}"}
    reader = {"Authorization": f"Bearer {reader_token}"}
    with client.sessions() as db:
        lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
        now = time.time()
        for job_id, tenant, status in (
            ("drain-alpha-active", "alpha", "running"),
            ("drain-alpha-expired", "alpha", "running"),
            ("drain-alpha-queued", "alpha", "queued"),
            ("drain-alpha-resolved", "alpha", "completed"),
            ("drain-beta-active-private", "beta", "running"),
        ):
            db.add(LabExecutionJobRecord(
                id=job_id, lab_id=lab.id, tenant_id=tenant, created_by=f"{tenant}.operator",
                created_at=datetime.now(timezone.utc).isoformat(), status=status,
                attempts=2 if job_id == "drain-alpha-resolved" else (1 if status == "running" else 0),
                available_at=now,
                lease_expires_at=(now - 60 if job_id == "drain-alpha-expired" else now + 60)
                    if status == "running" else None,
                lease_token="active-token" if status == "running" else None, updated_at=now, last_error=None,
                last_failure_class="worker_response_lost" if job_id in {"drain-alpha-queued", "drain-alpha-resolved"} else None,
                recovery_state=(
                    "retry_scheduled_outcome_unknown" if job_id == "drain-alpha-queued"
                    else "resolved_after_retry" if job_id == "drain-alpha-resolved" else "none"
                ),
            ))
        db.commit()

    assert client.post("/api/v1/operations/labs/drain", headers=reader).status_code == 403
    drained = client.post("/api/v1/operations/labs/drain", headers=manager)
    assert drained.status_code == 200
    assert drained.json()["mode"] == "draining"
    assert drained.json()["active_leases"] == 2
    assert lab_jobs._claim_one(client.sessions) is None

    summary = client.get("/api/v1/operations/summary", headers=manager).json()
    queue = summary["lab_worker"]["queue"]
    assert summary["can_manage_lab_queue"] is True
    assert queue["drain_mode"] == "draining"
    assert queue["drained"] is False
    assert [slot["execution_id"] for slot in queue["active_slots"]] == ["drain-alpha-active"]
    recovery_by_id = {item["execution_id"]: item for item in queue["recovery_items"]}
    assert recovery_by_id["drain-alpha-expired"]["decision"] == "lease_expired_pending_reclaim"
    assert recovery_by_id["drain-alpha-queued"]["decision"] == "retry_scheduled_outcome_unknown"
    assert recovery_by_id["drain-alpha-resolved"]["decision"] == "resolved_after_retry"
    assert "completed successfully" in recovery_by_id["drain-alpha-resolved"]["reason"]
    assert "drain-beta-active-private" not in json.dumps(summary)

    with client.sessions() as db:
        job = db.get(LabExecutionJobRecord, "drain-alpha-active")
        job.status = "completed"
        job.lease_expires_at = None
        job.lease_token = None
        beta_job = db.get(LabExecutionJobRecord, "drain-beta-active-private")
        beta_job.status = "completed"
        beta_job.lease_expires_at = None
        beta_job.lease_token = None
        db.commit()
    assert client.get("/api/v1/operations/summary", headers=manager).json()["lab_worker"]["queue"]["drained"] is True
    resumed = client.post("/api/v1/operations/labs/resume", headers=manager)
    assert resumed.status_code == 200
    assert resumed.json()["mode"] == "serving"
    assert client.get("/api/v1/operations/summary", headers=reader).json()["can_manage_lab_queue"] is False


def test_operator_replay_requires_duplicate_acknowledgement_and_preserves_tenant_lineage(client, monkeypatch):
    from app.db.models import LabDefinition, LabExecutionEvent, LabExecutionJobRecord
    from sqlalchemy import select

    manager_token = "operator-replay-manager-token-long-000000000"
    other_token = "operator-replay-other-token-long-00000000000"
    policy = {"version": 2, "principals": {
        "manager": {"token": manager_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.read", "operations.manage"]},
        "other": {"token": other_token, "tenant_id": "beta", "capabilities": ["api.mutate", "operations.read", "operations.manage"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    alpha = {"Authorization": f"Bearer {manager_token}"}
    beta = {"Authorization": f"Bearer {other_token}"}
    with client.sessions() as db:
        lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
        source = LabExecutionJobRecord(
            id="operator-replay-uncertain", lab_id=lab.id, tenant_id="alpha", created_by="alpha.worker",
            created_at=datetime.now(timezone.utc).isoformat(), status="failed", attempts=3,
            available_at=time.time(), lease_expires_at=None, lease_token=None, updated_at=time.time(),
            last_error="Prior sandbox outcome is unknown", last_failure_class="worker_response_lost",
            recovery_state="terminal_outcome_unknown", replay_of_execution_id=None,
        )
        db.add(source)
        db.commit()

    recovery = client.get("/api/v1/operations/summary", headers=alpha).json()["lab_worker"]["queue"]["recovery_items"]
    assert next(item for item in recovery if item["execution_id"] == "operator-replay-uncertain")["replay_available"] is True
    url = "/api/v1/operations/labs/operator-replay-uncertain/replay"
    assert client.post(url, headers=beta, json={"acknowledge_possible_duplicate": True}).status_code == 404
    assert client.post(url, headers=alpha, json={"acknowledge_possible_duplicate": False}).status_code == 422
    replay = client.post(url, headers=alpha, json={"acknowledge_possible_duplicate": True})
    assert replay.status_code == 202, replay.text
    result = replay.json()
    assert result["replay_of_execution_id"] == "operator-replay-uncertain"
    assert result["possible_duplicate_acknowledged"] is True
    replay_id = result["execution_id"]
    assert client.post(url, headers=alpha, json={"acknowledge_possible_duplicate": True}).status_code == 409

    with client.sessions() as db:
        child = db.get(LabExecutionJobRecord, replay_id)
        assert child.tenant_id == "alpha"
        assert child.created_by == "manager"
        assert child.replay_of_execution_id == "operator-replay-uncertain"
        events = list(db.scalars(select(LabExecutionEvent).where(
            LabExecutionEvent.execution_id == replay_id,
            LabExecutionEvent.tenant_id == "alpha",
        )))
        assert len(events) == 1
        assert "may duplicate work" in events[0].reason
        assert "operator-replay-uncertain" in events[0].reason
    recovery = client.get("/api/v1/operations/summary", headers=alpha).json()["lab_worker"]["queue"]["recovery_items"]
    assert next(item for item in recovery if item["execution_id"] == "operator-replay-uncertain")["replay_available"] is False


def test_labs_compare_replay_pair_and_record_immutable_final_disposition(client, monkeypatch):
    from app.db.models import (
        LabDefinition, LabExecutionDispositionRecord, LabExecutionEvent,
        LabExecutionJobRecord, LabExecutionRecord,
    )
    from sqlalchemy import select

    manager_token = "lab-disposition-manager-token-000000000000"
    other_token = "lab-disposition-other-token-00000000000000"
    reader_token = "lab-disposition-reader-token-0000000000000"
    policy = {"version": 2, "principals": {
        "manager": {"token": manager_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "other": {"token": other_token, "tenant_id": "beta", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "reader": {"token": reader_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    monkeypatch.setattr(settings, "lab_worker_url", None)
    monkeypatch.setattr(settings, "lab_worker_token", None)
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    manager = {"Authorization": f"Bearer {manager_token}"}
    other = {"Authorization": f"Bearer {other_token}"}
    reader = {"Authorization": f"Bearer {reader_token}"}
    with client.sessions() as db:
        lab = db.scalar(select(LabDefinition).where(LabDefinition.repo_id == "frontier-signal-atlas"))
        now = datetime.now(timezone.utc)
        source = LabExecutionJobRecord(
            id="disposition-source", lab_id=lab.id, tenant_id="alpha", created_by="alpha.worker",
            created_at=now.isoformat(), status="failed", attempts=3, available_at=time.time(),
            lease_expires_at=None, lease_token=None, updated_at=time.time(), last_error="response lost",
            last_failure_class="worker_response_lost", recovery_state="terminal_outcome_unknown",
            replay_of_execution_id=None,
        )
        replay = LabExecutionJobRecord(
            id="disposition-replay", lab_id=lab.id, tenant_id="alpha", created_by="manager",
            created_at=(now + timedelta(seconds=1)).isoformat(), status="completed", attempts=1,
            available_at=time.time(), lease_expires_at=None, lease_token=None, updated_at=time.time(),
            last_error=None, last_failure_class=None, recovery_state="resolved_after_retry",
            replay_of_execution_id=source.id,
        )
        db.add_all([source, replay])
        db.add_all([
            LabExecutionEvent(
                id="disposition-source-event", execution_id=source.id, lab_id=lab.id, tenant_id="alpha",
                created_by="alpha.worker", created_at=now.isoformat(), status="failed", reason="response lost; outcome unknown",
            ),
            LabExecutionEvent(
                id="disposition-replay-event", execution_id=replay.id, lab_id=lab.id, tenant_id="alpha",
                created_by="manager", created_at=(now + timedelta(seconds=1)).isoformat(), status="completed", reason=None,
            ),
            LabExecutionRecord(
                id=replay.id, lab_id=lab.id, tenant_id="alpha", created_by="manager",
                created_at=(now + timedelta(seconds=1)).isoformat(), metrics_json={"quality": 0.97, "samples": 40},
                takeaway="Replay reproduced the local result.",
            ),
        ])
        db.commit()

    history = client.get("/api/v1/labs/runs", headers=manager)
    assert history.status_code == 200, history.text
    source_view = next(item for item in history.json() if item["execution_id"] == "disposition-source")
    replay_view = next(item for item in history.json() if item["execution_id"] == "disposition-replay")
    assert source_view["replay_children"] == [{
        "execution_id": "disposition-replay", "status": "completed", "attempts": 1,
        "recovery_state": "resolved_after_retry",
    }]
    assert replay_view["replay_of_execution_id"] == "disposition-source"
    assert replay_view["result"]["metrics"] == {"quality": 0.97, "samples": 40}
    assert client.get("/api/v1/labs/runs", headers=other).json() == []
    with client.sessions() as db:
        beta_job = LabExecutionJobRecord(
            id="disposition-beta-private", lab_id=lab.id, tenant_id="beta", created_by="beta.operator",
            created_at=(now + timedelta(seconds=2)).isoformat(), status="failed", attempts=1,
            available_at=time.time(), lease_expires_at=None, lease_token=None, updated_at=time.time(),
            last_error="tenant private", last_failure_class="lab_verification_failed",
            recovery_state="terminal_failure", replay_of_execution_id=None,
        )
        db.add(beta_job)
        db.add(LabExecutionEvent(
            id="disposition-beta-event", execution_id=beta_job.id, lab_id=lab.id, tenant_id="beta",
            created_by="beta.operator", created_at=(now + timedelta(seconds=2)).isoformat(),
            status="failed", reason="tenant private event",
        ))
        db.commit()
    pending_summary = client.get("/api/v1/operations/summary", headers=manager).json()
    pending_disposition = next(item for item in pending_summary["lab_worker"]["queue"]["replay_disposition_items"]
                                if item["source_execution_id"] == "disposition-source")
    assert pending_disposition["decision_status"] == "awaiting_disposition"
    assert pending_disposition["replay_execution_id"] == "disposition-replay"

    path = "/api/v1/labs/disposition-source/disposition"
    body = {"outcome": "replay_result_accepted", "rationale": "Replay result matches the expected local fixture."}
    assert client.post(path, headers=reader, json=body).status_code == 403
    assert client.post(path, headers=other, json=body).status_code == 404
    accepted = client.post(path, headers=manager, json=body)
    assert accepted.status_code == 201, accepted.text
    receipt = accepted.json()
    assert receipt["source_execution_id"] == "disposition-source"
    assert receipt["replay_execution_id"] == "disposition-replay"
    assert receipt["created_by"] == "manager"
    assert receipt["replay_metrics_sha256"]
    assert client.post(path, headers=manager, json=body).status_code == 409

    final_source = next(item for item in client.get("/api/v1/labs/runs", headers=manager).json()
                        if item["execution_id"] == "disposition-source")
    assert final_source["disposition"]["id"] == receipt["id"]
    assert final_source["disposition"]["outcome"] == "replay_result_accepted"
    operations = client.get("/api/v1/operations/summary", headers=manager)
    assert operations.status_code == 200, operations.text
    disposition = next(item for item in operations.json()["lab_worker"]["queue"]["replay_disposition_items"]
                       if item["source_execution_id"] == "disposition-source")
    assert disposition["decision_status"] == "recorded"
    assert disposition["outcome"] == "replay_result_accepted"
    assert disposition["recorded_by"] == "manager"
    assert disposition["review_href"] == "/labs#lab-run-disposition-source"
    assert disposition["replay_metrics_sha256"] == receipt["replay_metrics_sha256"]
    other_dispositions = client.get("/api/v1/operations/summary", headers=other).json()["lab_worker"]["queue"]["replay_disposition_items"]
    assert not any(item["source_execution_id"] == "disposition-source" for item in other_dispositions)
    audit_response = client.get("/api/v1/operations/labs/audit-export", headers=manager)
    assert audit_response.status_code == 200, audit_response.text
    assert audit_response.headers["content-type"].startswith("application/json")
    audit_export = audit_response.json()
    payload = audit_export["payload"]
    manifest = audit_export["manifest"]
    assert payload["evidence_class"] == "deterministic_local_lab_simulation"
    assert {entry["execution_id"] for entry in payload["entries"]} == {"disposition-source", "disposition-replay"}
    assert all(entry["tenant_id"] == "alpha" for entry in payload["entries"])
    source_entry = next(entry for entry in payload["entries"] if entry["execution_id"] == "disposition-source")
    replay_entry = next(entry for entry in payload["entries"] if entry["execution_id"] == "disposition-replay")
    assert source_entry["disposition"]["id"] == receipt["id"]
    assert replay_entry["replay_of_execution_id"] == source_entry["execution_id"]
    assert replay_entry["result"]["metrics_sha256"]
    assert manifest["included_execution_count"] == 2
    assert manifest["truncated"] is False
    canonical = lambda value: json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()
    assert manifest["payload_sha256"] == hashlib.sha256(canonical(payload)).hexdigest()
    assert manifest["entries_sha256"] == hashlib.sha256(canonical(payload["entries"])).hexdigest()
    manifest_core = {key: value for key, value in manifest.items() if key != "manifest_sha256"}
    assert manifest["manifest_sha256"] == hashlib.sha256(canonical(manifest_core)).hexdigest()
    for entry in payload["entries"]:
        entry_core = {key: value for key, value in entry.items() if key != "entry_sha256"}
        assert entry["entry_sha256"] == hashlib.sha256(canonical(entry_core)).hexdigest()
        for event_item in entry["events"]:
            event_core = {key: value for key, value in event_item.items() if key != "event_sha256"}
            assert event_item["event_sha256"] == hashlib.sha256(canonical(event_core)).hexdigest()
    assert f'lab-audit-{manifest["payload_sha256"][:16]}.json' in audit_response.headers["content-disposition"]
    beta_audit = client.get("/api/v1/operations/labs/audit-export", headers=other).json()
    assert [entry["execution_id"] for entry in beta_audit["payload"]["entries"]] == ["disposition-beta-private"]
    assert "disposition-source" not in json.dumps(beta_audit)
    from app.routers import operations as operations_router
    monkeypatch.setattr(operations_router, "MAX_LAB_AUDIT_EXPORT_EXECUTIONS", 1)
    bounded_export = client.get("/api/v1/operations/labs/audit-export", headers=manager).json()
    assert bounded_export["manifest"]["included_execution_count"] == 1
    assert bounded_export["manifest"]["total_tenant_execution_count"] == 2
    assert bounded_export["manifest"]["truncated"] is True
    with client.sessions() as db:
        record = db.get(LabExecutionDispositionRecord, receipt["id"])
        record.rationale = "forged"
        with pytest.raises(ValueError, match="append-only"):
            db.commit()
        db.rollback()
