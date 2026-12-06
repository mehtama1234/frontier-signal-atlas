from uuid import uuid4
import hashlib

import pytest
from fastapi import HTTPException
from sqlalchemy import update

from app.routers.outcomes import (
    OutcomeEvidenceMeaningReview, OutcomeEvidenceMeaningReviewRecord,
    OutcomeEvidencePinRecord, OutcomeRecord, RevisedFabricPlanInput,
    _checked_evidence_pin_payload, _checked_evidence_review_payload,
    review_followup_evidence_endpoint, revised_fabric_plan_endpoint,
)
from fastapi import BackgroundTasks
from test_decisions import URL, SIGN


def test_outcome_evidence_actor_columns_must_match_contract_payloads():
    from types import SimpleNamespace

    with pytest.raises(HTTPException) as pin_mismatch:
        _checked_evidence_pin_payload(SimpleNamespace(
            payload={"submitted_by": "payload-actor"}, submitted_by_actor="mapped-actor",
        ))
    assert pin_mismatch.value.status_code == 409
    with pytest.raises(HTTPException) as review_mismatch:
        _checked_evidence_review_payload(SimpleNamespace(
            payload={"reviewer_id": "payload-reviewer", "requirement_text": "A recorded requirement.", "requirement_sha256": hashlib.sha256(b"A recorded requirement.").hexdigest()},
            reviewed_by_actor="mapped-reviewer",
        ))
    assert review_mismatch.value.status_code == 409
    with pytest.raises(HTTPException) as requirement_mismatch:
        _checked_evidence_review_payload(SimpleNamespace(
            payload={"reviewer_id": "mapped-reviewer", "requirement_text": "A changed requirement.", "requirement_sha256": hashlib.sha256(b"A recorded requirement.").hexdigest(), "contract_version": "1.5.0"},
            reviewed_by_actor="mapped-reviewer",
        ))
    assert requirement_mismatch.value.status_code == 409


def test_signed_sample_reopens_without_overwriting_review(client):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    origin_case_id = client.get(path).json()["evidence"]["rows"][0]["id"]
    sample = dict(
        sample_id=str(uuid4()),
        environment="shadow",
        source="audit batch A",
        observer="Reviewer",
        audited=10,
        unsupported=1,
        origin_observation={"kind": "decision_case", "id": origin_case_id},
        note="One inaccurate claim",
    )
    assert client.post(path + "/outcomes", json=sample).status_code == 409
    signed = client.post(
        path + "/review", json={**SIGN, "action": "hold", "max_unsupported_pct": 10}
    ).json()["review"]
    assert not client.post(path + "/outcomes", json=sample).json()["reopen"]
    assert client.post(path + "/outcomes", json=sample).status_code == 200
    assert (
        client.post(path + "/outcomes", json={
            **sample,
            "unsupported": 2,
            "additional_evidence_required": "Re-audit the pinned output against the source span.",
        }).status_code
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
        path + "/outcomes", json={
            **sample,
            "sample_id": str(uuid4()),
            "unsupported": 2,
            "additional_evidence_required": "Re-audit the pinned output against the source span.",
        }
    ).json()["reopen"]
    state = client.get(path + "/outcomes").json()
    assert state["needs_review"] and len(state["observations"]) == 2
    reopened = next(row for row in state["observations"] if row["reopen"])
    assert reopened["origin_observation"]["kind"] == "decision_case"
    assert reopened["origin_observation"]["id"] == origin_case_id
    assert len(reopened["origin_observation"]["sha256"]) == 64
    assert reopened["additional_evidence_required"] == "Re-audit the pinned output against the source span."
    assert reopened["recorded_by"] == "ci-reviewer"
    assert client.get(path).json()["review"] == signed

    assert client.get(URL).json()["history"][0]["status"] == "reopen for review"

    with client.sessions() as db:
        record = db.get(OutcomeRecord, (run["id"], sample["sample_id"]))
        assert record.tenant_id == "legacy"
        assert record.recorded_by == "ci-reviewer"
        record.payload = {**record.payload, "note": "Attempted overwrite"}
        with pytest.raises(ValueError, match="append-only"):
            db.flush()
        db.rollback()
        record = db.get(OutcomeRecord, (run["id"], sample["sample_id"]))
        db.delete(record)
        with pytest.raises(ValueError, match="append-only"):
            db.flush()


def test_reopening_resolution_is_append_only_pinned_and_closes_review(client):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    case_id = client.get(path).json()["evidence"]["rows"][0]["id"]
    client.post(path + "/review", json={**SIGN, "action": "hold"})
    reopened = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "audit",
        "observer": "Reviewer", "audited": 1, "unsupported": 1,
        "condition_observed": True,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "additional_evidence_required": "Recheck the pinned source span.",
        "note": "Condition observed.",
    }
    assert client.post(path + "/outcomes", json=reopened).json()["reopen"] is True
    resolution = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "follow-up",
        "observer": "Reviewer", "audited": 1, "unsupported": 0,
        "condition_observed": False,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "resolves_sample_id": reopened["sample_id"],
        "resolution_evidence": "Second reviewer verified the cited line against the frozen source.",
        "note": "Evidence requirement satisfied.",
    }
    assert client.post(path + "/outcomes", json={**resolution, "origin_observation": {"kind": "decision_case", "id": "other"}}).status_code == 422
    saved = client.post(path + "/outcomes", json=resolution)
    assert saved.status_code == 200, saved.text
    assert saved.json()["resolves_sample_id"] == reopened["sample_id"]
    assert client.post(path + "/outcomes", json=resolution).status_code == 200
    duplicate_target = {**resolution, "sample_id": str(uuid4())}
    assert client.post(path + "/outcomes", json=duplicate_target).status_code == 409
    state = client.get(path + "/outcomes").json()
    assert state["needs_review"] is False
    assert state["unresolved_sample_ids"] == []
    assert len(state["observations"]) == 2
    assert client.get(URL).json()["history"][0]["status"] == "hold"


def test_unresolved_outcome_creates_hash_pinned_local_agent_replan(client):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    case_id = client.get(path).json()["evidence"]["rows"][0]["id"]
    assert client.post(path + "/review", json={**SIGN, "action": "hold"}).status_code == 200
    opening = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "pinned audit",
        "observer": "Reviewer", "audited": 1, "unsupported": 1,
        "condition_observed": True,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "additional_evidence_required": "Pin an independent source and compare its cited line.",
        "note": "Synthetic reopening for the local replan test.",
    }
    assert client.post(path + "/outcomes", json=opening).json()["reopen"] is True

    launch = client.post(
        f"/api/v1/departments/decisions/{run['id']}/outcomes/{opening['sample_id']}/replan"
    )
    assert launch.status_code == 201, launch.text
    state = client.get(f"/api/v1/departments/runs/{launch.json()['id']}").json()
    assert state["blueprint_id"] == "decision-outcome-replan"
    assert state["status"] == "halted"
    assert [node["status"] for node in state["nodes"]] == ["passed", "passed", "passed", "verifying"]
    proposal = state["nodes"][-1]["output_json"]["replan_proposal"]
    assert proposal["source_decision_run_id"] == run["id"]
    assert proposal["opening_sample_id"] == opening["sample_id"]
    assert proposal["additional_evidence_required"] == opening["additional_evidence_required"]
    replan_event = next(event for event in state["events"] if event.get("event_type") == "decision_outcome_replan")
    assert proposal["origin_observation"]["sha256"] == replan_event["origin_observation"]["sha256"]
    assert proposal["state"] == "awaiting_additional_evidence"
    assert proposal["provider_calls"] == proposal["external_writes"] == 0
    assert proposal["claims_allowed"] is False and proposal["execution_authorized"] is False
    assert proposal["human_review_required"] is True
    assert state["events"][0]["budget"]["provider_calls"] == 0
    assert state["events"][0]["budget"]["external_writes"] == 0

    resolution = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "independent source",
        "observer": "Reviewer", "audited": 1, "unsupported": 0,
        "condition_observed": False,
        "origin_observation": opening["origin_observation"],
        "resolves_sample_id": opening["sample_id"],
        "resolution_evidence": "An independent pinned source confirms the cited line.",
        "note": "Synthetic resolution fixture.",
    }
    assert client.post(path + "/outcomes", json=resolution).status_code == 200
    assert client.post(
        f"/api/v1/departments/runs/{launch.json()['id']}/gates/review_replan/approve"
    ).status_code == 409
    stale = client.post(
        f"/api/v1/departments/decisions/{run['id']}/outcomes/{opening['sample_id']}/replan"
    )
    assert stale.status_code == 409


def test_followup_evidence_pin_is_tenant_scoped_digest_only_and_append_only(client):
    run = client.post(URL + "/runs", json={}).json()
    path = URL + "/runs/" + run["id"]
    case_id = client.get(path).json()["evidence"]["rows"][0]["id"]
    assert client.post(path + "/review", json={**SIGN, "action": "hold"}).status_code == 200
    opening = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "opening audit",
        "observer": "Reviewer", "audited": 1, "unsupported": 1,
        "condition_observed": True,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "additional_evidence_required": "Compare the independent pinned source against the cited span.",
        "note": "Synthetic follow-up pin fixture.",
    }
    assert client.post(path + "/outcomes", json=opening).json()["reopen"] is True
    excerpt = "Independent source confirms the target span as of this revision."
    body = {
        "evidence_id": str(uuid4()),
        "source_reference": "https://example.test/independent-evidence",
        "source_revision": "2026-12-05-rev-a",
        "locator": "section 4, paragraph 2",
        "excerpt": excerpt,
        "independent_source_attested": True,
        "independence_attestation": "I collected this source separately from the opening observation.",
    }
    pin_path = path + f"/outcomes/{opening['sample_id']}/evidence-pins"
    response = client.post(pin_path, json=body)
    assert response.status_code == 201, response.text
    pin = response.json()
    assert pin["contract_type"] == "OutcomeEvidencePin"
    assert pin["contract_version"] == "1.3.0"
    assert pin["excerpt_sha256"] == hashlib.sha256(excerpt.encode()).hexdigest()
    assert "excerpt" not in pin and excerpt not in response.text
    assert pin["opening_sample_id"] == opening["sample_id"]
    assert pin["origin_observation"]["sha256"]
    assert pin["independent_source_attested"] is True
    assert pin["status"] == "awaiting_meaning_review"
    assert pin["evidence_class"] == "operator_supplied"
    assert pin["claims_allowed"] is False and pin["human_review_required"] is True
    assert pin["authenticated_submitter_id"] == "ci-reviewer"
    assert client.post(pin_path, json=body).json() == pin
    changed = {**body, "source_reference": "https://example.test/changed"}
    assert client.post(pin_path, json=changed).status_code == 409
    audit = client.get(path + "/outcomes").json()
    assert audit["evidence_pins"] == [pin]

    with client.sessions() as db:
        db.execute(update(OutcomeEvidencePinRecord).where(
            OutcomeEvidencePinRecord.id == pin["id"],
        ).values(submitted_by_actor=None))
        db.commit()
        with pytest.raises(HTTPException) as unknown_submitter:
            review_followup_evidence_endpoint(
                run["id"], opening["sample_id"], pin["id"],
                OutcomeEvidenceMeaningReview(decision="accept_for_planning", rationale="Do not promote legacy actor text into identity.", requirement_assessment="The pinned source is not compared here."),
                reviewer="second-reviewer", db=db,
            )
        assert unknown_submitter.value.status_code == 409
        db.execute(update(OutcomeEvidencePinRecord).where(
            OutcomeEvidencePinRecord.id == pin["id"],
        ).values(submitted_by_actor="ci-reviewer"))
        db.commit()
        rejected = review_followup_evidence_endpoint(
            run["id"], opening["sample_id"], pin["id"],
            OutcomeEvidenceMeaningReview(decision="accept_for_planning", rationale="This excerpt directly addresses the requested check.", requirement_assessment="It compares the cited passage with the recorded span."),
            reviewer="second-reviewer", db=db,
        )
        assert rejected["claims_allowed"] is False and rejected["execution_authorized"] is False
        assert rejected["fabric_plan_allowed"] is True
        assert rejected["authenticated_reviewer_id"] == "second-reviewer"
        assert rejected["contract_version"] == "1.5.0"
        assert rejected["requirement_text"] == opening["additional_evidence_required"]
        assert rejected["requirement_sha256"] == hashlib.sha256(opening["additional_evidence_required"].encode()).hexdigest()
        assert rejected["requirement_assessment"] == "It compares the cited passage with the recorded span."
        with pytest.raises(HTTPException) as changed_assessment_retry:
            review_followup_evidence_endpoint(
                run["id"], opening["sample_id"], pin["id"],
                OutcomeEvidenceMeaningReview(decision="accept_for_planning", rationale="This excerpt directly addresses the requested check.", requirement_assessment="A changed comparison should not be idempotent."),
                reviewer="second-reviewer", db=db,
            )
        assert changed_assessment_retry.value.status_code == 409
        assert review_followup_evidence_endpoint(
            run["id"], opening["sample_id"], pin["id"],
            OutcomeEvidenceMeaningReview(decision="accept_for_planning", rationale="This excerpt directly addresses the requested check.", requirement_assessment="It compares the cited passage with the recorded span."),
            reviewer="second-reviewer", db=db,
        ) == rejected
        db.execute(update(OutcomeEvidenceMeaningReviewRecord).where(
            OutcomeEvidenceMeaningReviewRecord.id == rejected["id"],
        ).values(reviewed_by_actor=None))
        db.commit()
        with pytest.raises(HTTPException) as unknown_reviewer:
            revised_fabric_plan_endpoint(
                run["id"], opening["sample_id"], pin["id"],
                RevisedFabricPlanInput(device_memory_gb=80), BackgroundTasks(),
                reviewer="second-reviewer", db=db,
            )
        assert unknown_reviewer.value.status_code == 409
        db.execute(update(OutcomeEvidenceMeaningReviewRecord).where(
            OutcomeEvidenceMeaningReviewRecord.id == rejected["id"],
        ).values(reviewed_by_actor="second-reviewer"))
        db.commit()
        legacy_review = dict(rejected)
        legacy_review["contract_version"] = "1.4.0"
        legacy_review.pop("requirement_text")
        legacy_review.pop("requirement_sha256")
        legacy_review.pop("requirement_assessment")
        db.execute(update(OutcomeEvidenceMeaningReviewRecord).where(
            OutcomeEvidenceMeaningReviewRecord.id == rejected["id"],
        ).values(payload=legacy_review))
        db.commit()
        with pytest.raises(HTTPException) as stale_requirement_review:
            revised_fabric_plan_endpoint(
                run["id"], opening["sample_id"], pin["id"],
                RevisedFabricPlanInput(device_memory_gb=80), BackgroundTasks(),
                reviewer="second-reviewer", db=db,
            )
        assert stale_requirement_review.value.status_code == 409
        db.execute(update(OutcomeEvidenceMeaningReviewRecord).where(
            OutcomeEvidenceMeaningReviewRecord.id == rejected["id"],
        ).values(payload=rejected))
        db.commit()
        tasks = BackgroundTasks()
        plan_run = revised_fabric_plan_endpoint(
            run["id"], opening["sample_id"], pin["id"],
            RevisedFabricPlanInput(device_memory_gb=80), tasks,
            reviewer="second-reviewer", db=db,
        )
        assert plan_run["status"] == "running" and plan_run["execution_authorized"] is False
        from app.db.models import AgentRunJobRecord
        job = db.get(AgentRunJobRecord, plan_run["id"])
        plan_input = job.execution_context_json["input_contract"]
        claim_text = plan_input["evidence_bundles"][0]["claims"][0]["text"]
        assert opening["additional_evidence_required"] in claim_text
        assert rejected["requirement_assessment"] in claim_text
        agent_run = db.get(__import__("app.db.models", fromlist=["DepartmentRun"]).DepartmentRun, plan_run["id"])
        link = next(e for e in agent_run.events if e["event_type"] == "outcome_evidence_fabric_plan")
        assert link["evidence_pin_id"] == pin["id"] and link["meaning_review_id"] == rejected["id"]
        assert db.get(OutcomeEvidenceMeaningReviewRecord, rejected["id"]) is not None
        assert db.get(OutcomeEvidenceMeaningReviewRecord, rejected["id"]).reviewed_by_actor == "second-reviewer"
        api_audit = client.get(path + "/outcomes").json()
        api_pin = next(item for item in api_audit["evidence_pins"] if item["id"] == pin["id"])
        assert api_pin["authenticated_submitter_id"] == "ci-reviewer"
        assert api_pin["meaning_review"]["authenticated_reviewer_id"] == "second-reviewer"

    resolution = {
        "sample_id": str(uuid4()), "environment": "shadow", "source": "follow-up",
        "observer": "Reviewer", "audited": 1, "unsupported": 0,
        "origin_observation": {"kind": "decision_case", "id": case_id},
        "resolves_sample_id": opening["sample_id"],
        "resolution_evidence": "The evidence was independently assessed.",
        "note": "Synthetic resolution fixture.",
    }
    assert client.post(path + "/outcomes", json=resolution).status_code == 200
    assert client.post(pin_path, json={**body, "evidence_id": str(uuid4())}).status_code == 409
    with client.sessions() as db:
        record = db.get(OutcomeEvidencePinRecord, pin["id"])
        record.payload = {**record.payload, "status": "accepted"}
        with pytest.raises(ValueError, match="append-only"):
            db.flush()
    with client.sessions() as db:
        record = db.get(OutcomeEvidencePinRecord, pin["id"])
        record.submitted_by_actor = "forged-actor"
        with pytest.raises(ValueError, match="append-only"):
            db.flush()
    with client.sessions() as db:
        record = db.get(OutcomeEvidenceMeaningReviewRecord, rejected["id"])
        record.reviewed_by_actor = "forged-actor"
        with pytest.raises(ValueError, match="append-only"):
            db.flush()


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


def test_partial_cost_blocks_pilot(client):
    run = client.post(URL + "/runs", json={"cost_scope": "provider_fees_only"}).json()
    assert not run["evidence"]["summary"]["eligible"]
    assert (
        client.post(URL + "/runs/" + run["id"] + "/review", json=SIGN).status_code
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
