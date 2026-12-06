import hashlib
import json
from datetime import datetime, timezone

from app.config import settings
from app.db.models import (DepartmentRun, PlatformContractRecord, LabAuditDispositionLinkRecord, LabAuditReviewDecisionRecord,
                           LabAuditReviewPacketRecord, LabDefinition, LabExecutionDispositionRecord,
                           LabExecutionEvent, LabExecutionJobRecord)
from app.services.lab_audit_verifier import canonical_json
from app.services.reviewer_auth import authenticated_reviewer
from app.routers.local_kpis import (LocalKpiOutcomeRecord, LocalKpiOutcomeReviewRecord,
                                    LocalKpiRuleRecord, _canonical_digest)


def make_archive():
    event_body = {"event_id": "event-1", "status": "completed"}
    event = {**event_body, "event_sha256": hashlib.sha256(canonical_json(event_body)).hexdigest()}
    metrics = {"tokens_per_second": 12.4}
    disposition = {"id": "audit-disposition", "source_execution_id": "audit-source",
                   "replay_execution_id": "audit-replay", "outcome": "replay_result_accepted",
                   "rationale": "Fixture disposition for review", "created_by": "author",
                   "created_at": "2026-12-06T00:00:00+00:00",
                   "source_metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest(),
                   "replay_metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest()}
    entry_body = {"execution_id": "audit-source", "tenant_id": "alpha", "events": [event],
                  "result": {"metrics": metrics, "metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest(),
                             "evidence_class": "deterministic_local_lab_simulation"},
                  "disposition": disposition}
    entry = {**entry_body, "entry_sha256": hashlib.sha256(canonical_json(entry_body)).hexdigest()}
    replay_body = {"execution_id": "audit-replay", "tenant_id": "alpha", "events": [],
                   "result": {"metrics": metrics, "metrics_sha256": hashlib.sha256(canonical_json(metrics)).hexdigest(),
                              "evidence_class": "deterministic_local_lab_simulation"},
                   "disposition": disposition}
    replay_entry = {**replay_body, "entry_sha256": hashlib.sha256(canonical_json(replay_body)).hexdigest()}
    payload = {"format": "signal-desk-lab-audit-payload-v1", "schema_version": 1,
               "tenant_id": "alpha", "evidence_class": "deterministic_local_lab_simulation", "entries": [entry, replay_entry]}
    digest = lambda value: hashlib.sha256(canonical_json(value)).hexdigest()
    core = {"format": "signal-desk-lab-audit-manifest-v1", "digest_algorithm": "sha256",
            "canonicalization": "utf8-json-sort-keys-compact-v1", "payload_sha256": digest(payload),
            "entries_sha256": digest([entry, replay_entry]), "included_execution_count": 2, "total_tenant_execution_count": 2,
            "included_event_count": 1, "total_tenant_event_count": 1, "included_disposition_count": 1,
            "total_tenant_disposition_count": 1, "truncated": False, "execution_limit": 500}
    manifest = {**core, "manifest_sha256": digest(core)}
    return {"payload": payload, "manifest": manifest, "generated_at": "2026-12-06T00:00:00Z"}


def test_audit_packet_is_verified_tenant_scoped_and_requires_independent_append_only_review(client, monkeypatch):
    author_token = "audit-packet-author-token-long-0000000000000"
    reviewer_token = "audit-packet-reviewer-token-long-000000000000"
    beta_token = "audit-packet-beta-token-long-000000000000000"
    reader_token = "audit-packet-reader-token-long-0000000000000"
    policy = {"version": 2, "principals": {
        "author": {"token": author_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "independent": {"token": reviewer_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "beta": {"token": beta_token, "tenant_id": "beta", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
        "reader": {"token": reader_token, "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.read"]},
        "linker": {"token": "audit-packet-linker-token-long-0000000000000", "tenant_id": "alpha", "capabilities": ["api.mutate", "operations.manage", "operations.read"]},
    }}
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", False)
    monkeypatch.setattr(settings, "atlas_access_policy_json", json.dumps(policy))
    client.app.dependency_overrides.pop(authenticated_reviewer, None)
    author = {"Authorization": f"Bearer {author_token}"}
    independent = {"Authorization": f"Bearer {reviewer_token}"}
    beta = {"Authorization": f"Bearer {beta_token}"}
    reader = {"Authorization": f"Bearer {reader_token}"}
    linker = {"Authorization": "Bearer audit-packet-linker-token-long-0000000000000"}
    path = "/api/v1/operations/labs/audit-packets"
    archive = make_archive()

    with client.sessions() as db:
        lab = db.query(LabDefinition).filter(LabDefinition.repo_id == "frontier-signal-atlas").first()
        for execution_id, replay_of in (("audit-source", None), ("audit-replay", "audit-source")):
            db.add(LabExecutionJobRecord(
                id=execution_id, lab_id=lab.id, tenant_id="alpha", created_by="author",
                created_at="2026-12-06T00:00:00+00:00", status="completed", attempts=1,
                available_at=0, lease_expires_at=None, lease_token=None, updated_at=0,
                last_error=None, last_failure_class=None, recovery_state="none", replay_of_execution_id=replay_of,
            ))
            db.add(LabExecutionEvent(
                id=f"event-{execution_id}", execution_id=execution_id, lab_id=lab.id,
                tenant_id="alpha", created_by="author", created_at="2026-12-06T00:00:00+00:00",
                status="completed", reason=None,
            ))
        db.flush()
        db.add(LabExecutionDispositionRecord(
            id="audit-disposition", source_execution_id="audit-source", replay_execution_id="audit-replay",
            tenant_id="alpha", created_by="author", created_at="2026-12-06T00:00:00+00:00",
            outcome="replay_result_accepted", rationale="Fixture disposition for review",
            source_metrics_sha256=hashlib.sha256(canonical_json({"tokens_per_second": 12.4})).hexdigest(),
            replay_metrics_sha256=hashlib.sha256(canonical_json({"tokens_per_second": 12.4})).hexdigest(),
        ))
        db.commit()

    invalid = json.loads(json.dumps(archive))
    invalid["payload"]["entries"][0]["result"]["metrics"]["tokens_per_second"] = 99
    assert client.post(path, headers=author, json={"archive": invalid}).status_code == 422

    created = client.post(path, headers=author, json={"archive": archive})
    assert created.status_code == 201, created.text
    packet = created.json()
    assert packet["report"]["valid"] is True
    assert packet["evidence_class"] == "deterministic_local_lab_simulation"
    packet_id = packet["id"]
    assert client.post(path, headers=author, json={"archive": archive}).json()["id"] == packet_id
    assert client.get(path, headers=beta).json() == []
    assert client.get(path, headers=reader).json()[0]["id"] == packet_id
    assert client.post(path, headers=reader, json={"archive": archive}).status_code == 403
    assert client.get(f"{path}/{packet_id}/archive", headers=beta).status_code == 404
    assert client.post(f"{path}/{packet_id}/review", headers=author,
                       json={"decision": "accept_for_internal_review", "rationale": "The packet looks suitable for internal review."}).status_code == 409

    archive_response = client.get(f"{path}/{packet_id}/archive", headers=independent)
    assert archive_response.status_code == 200
    assert json.loads(archive_response.text) == archive
    reviewed = client.post(f"{path}/{packet_id}/review", headers=independent,
                           json={"decision": "accept_for_internal_review", "rationale": "Digest chain and scope are acceptable for internal review."})
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["latest_review"]["reviewer"] == "independent"
    assert reviewed.json()["latest_review"]["decision"] == "accept_for_internal_review"
    assert reviewed.json()["evidence_class"] == "deterministic_local_lab_simulation"
    assert any("does not promote" in text for text in reviewed.json()["limits"])
    # Create a reviewed, locally measured KPI row to exercise the distinct provenance bridge.
    with client.sessions() as db:
        db.add(DepartmentRun(id="audit-kpi-run", tenant_id="alpha", created_by="kpi-evaluator",
                             name="KPI provenance fixture", blueprint_id="local-kpi-followup", status="completed"))
        db.flush()
        db.add(PlatformContractRecord(id="audit-kpi-benchmark", run_id="audit-kpi-run", tenant_id="alpha",
            authenticated_actor_id="kpi-evaluator", contract_type="LocalBenchmarkRun", sha256="b" * 64,
            contract_json={}, created_at=datetime.now(timezone.utc)))
        rule_payload = {"name": "fixture"}
        db.add(LocalKpiRuleRecord(id="audit-kpi-rule", tenant_id="alpha", authored_by="rule-author",
            created_at="2026-12-06T00:00:00Z", rule_sha256=_canonical_digest(rule_payload), payload=rule_payload))
        outcome_payload = {"tenant_id": "alpha", "evaluator": "kpi-evaluator",
                           "evidence_class": "local_measured_unattested"}
        db.add(LocalKpiOutcomeRecord(id="audit-kpi-outcome", tenant_id="alpha", rule_id="audit-kpi-rule",
            benchmark_id="audit-kpi-benchmark", evaluated_by="kpi-evaluator", request_key="fixture",
            created_at="2026-12-06T00:00:00Z", outcome_sha256=_canonical_digest(outcome_payload), payload=outcome_payload))
        db.add(LocalKpiOutcomeReviewRecord(id="audit-kpi-review", outcome_id="audit-kpi-outcome", tenant_id="alpha",
            outcome_sha256=_canonical_digest(outcome_payload), decision="accept_for_internal_followup",
            reviewer="kpi-independent", rationale="The locally measured outcome is suitable for internal follow-up.",
            created_at="2026-12-06T00:00:00Z"))
        db.commit()
    provenance_path = "/api/v1/operations/local-kpis/outcomes/audit-kpi-outcome/lab-provenance-links"
    assert client.post(provenance_path, headers=beta, json={"packet_id": packet_id}).status_code == 404
    provenance = client.post(provenance_path, headers=linker, json={"packet_id": packet_id})
    assert provenance.status_code == 201, provenance.text
    assert provenance.json()["integrity_valid"] is True
    assert provenance.json()["lab_evidence_class"] == "deterministic_local_lab_simulation"
    assert provenance.json()["kpi_evidence_class"] == "local_measured_unattested"
    assert client.post(provenance_path, headers=linker, json={"packet_id": packet_id}).status_code == 409
    link_path = f"{path}/{packet_id}/dispositions/audit-source/link"
    assert client.post(f"{path}/{packet_id}/dispositions/audit-source/link", headers=beta, json={}).status_code == 404
    linked = client.post(link_path, headers=independent, json={})
    assert linked.status_code == 201, linked.text
    linked_row = linked.json()["linked_dispositions"][0]
    assert linked_row["source_execution_id"] == "audit-source"
    assert linked_row["replay_execution_id"] == "audit-replay"
    assert linked_row["integrity_valid"] is True
    assert linked_row["packet_sha256"] == packet["archive_sha256"]
    assert linked_row["review_decision_id"] == reviewed.json()["latest_review"]["id"]
    tenant_lab_runs = client.get("/api/v1/labs/runs", headers=independent)
    assert tenant_lab_runs.status_code == 200
    source_view = next(item for item in tenant_lab_runs.json() if item["execution_id"] == "audit-source")
    audit_link = source_view["audit_packet_links"][0]
    assert audit_link["packet_id"] == packet_id
    assert audit_link["integrity_valid"] is True
    assert audit_link["disposition_sha256"] == linked_row["disposition_sha256"]
    assert client.get("/api/v1/labs/runs", headers=beta).json() == []
    assert len(client.post(link_path, headers=independent, json={}).json()["linked_dispositions"]) == 1

    with client.sessions() as db:
        stored = db.get(LabAuditReviewPacketRecord, packet_id)
        decision = db.query(LabAuditReviewDecisionRecord).filter_by(packet_id=packet_id).one()
        link = db.query(LabAuditDispositionLinkRecord).filter_by(packet_id=packet_id).one()
        assert stored.uploaded_by == "author" and stored.tenant_id == "alpha"
        assert decision.reviewer == "independent" and decision.packet_sha256 == stored.archive_sha256
        stored.evidence_class = "measured_hardware"
        try:
            db.commit()
        except Exception:
            db.rollback()
        else:
            raise AssertionError("audit packet storage must be append-only")
        link.linked_by = "tampered"
        try:
            db.commit()
        except Exception:
            db.rollback()
        else:
            raise AssertionError("audit packet links must be append-only")

