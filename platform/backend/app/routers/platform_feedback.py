"""Tenant-scoped, non-promoting handoff of AgentOS receipts to Atlas review."""
from __future__ import annotations

import hashlib
import hmac
import json
import os
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from typing import Literal
from uuid import uuid4

import jsonschema
from fastapi import APIRouter, Cookie, Depends, Header, HTTPException, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    AtlasFeedbackProposalRecord, AtlasFeedbackReviewRecord, DepartmentRun,
    PlatformContractRecord, WorkNodeRecord,
)
from ..db.session import session
from ..services.identity import Principal, require_principal

router = APIRouter(prefix="/platform/feedback")


class FeedbackReviewInput(BaseModel):
    decision: Literal["accept", "revise", "reject"]
    rationale: str = Field(min_length=1, max_length=4000)
    proposal_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")


def _canonical(value: dict) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _sha256(value: dict) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


@lru_cache(maxsize=1)
def _proposal_validator():
    schema_path = Path(__file__).resolve().parents[4] / "contracts/platform/v1/atlas-feedback-proposal.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema, format_checker=jsonschema.FormatChecker())


def _validate_proposal(value: dict) -> None:
    errors = sorted(_proposal_validator().iter_errors(value), key=lambda error: list(error.path))
    if errors:
        detail = "; ".join(error.message for error in errors[:8])
        raise HTTPException(500, f"Generated Atlas feedback proposal failed its schema: {detail}")


def _view(row: AtlasFeedbackProposalRecord) -> dict:
    observed = _sha256(row.proposal_json)
    if observed != row.proposal_sha256:
        raise HTTPException(500, "Atlas feedback proposal integrity check failed")
    return {
        "id": row.id,
        "source_run_id": row.source_run_id,
        "proposal_sha256": row.proposal_sha256,
        "created_at": row.created_at.isoformat(),
        "proposal": row.proposal_json,
    }


def _review_view(row: AtlasFeedbackReviewRecord) -> dict:
    return {
        "id": row.id,
        "proposal_id": row.proposal_id,
        "decision": row.decision,
        "reviewed_by": row.created_by_subject,
        "rationale": row.rationale,
        "proposal_sha256": row.proposal_sha256,
        "created_at": row.created_at.isoformat(),
        "claims_allowed": False,
        "atlas_promotion_authorized": False,
    }


def _owner_principal(authorization: str | None, scope: str, roles: tuple[str, ...]) -> Principal:
    return require_principal(authorization, scope, allowed_roles=roles)


def _curator_principal(
    authorization: str | None,
    session_token: str | None,
    scope: str,
) -> Principal:
    credential = authorization or (f"Bearer {session_token}" if session_token else None)
    return require_principal(
        credential, scope, allowed_roles=("atlas_curator",), allow_production=True,
    )


def _csrf_configuration() -> tuple[str, str]:
    origin = os.environ.get("PLATFORM_AUTH_PUBLIC_ORIGIN", "").rstrip("/")
    secret = os.environ.get("PLATFORM_AUTH_CSRF_SECRET", "")
    if not origin.startswith("https://") or len(secret) < 32:
        raise HTTPException(503, "Curator session CSRF origin or secret is not configured")
    return origin, secret


def _csrf_token(session_token: str) -> str:
    origin, secret = _csrf_configuration()
    message = f"atlas-feedback-review\0{origin}\0{session_token}".encode("utf-8")
    return hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()


def _check_cookie_csrf(
    request: Request,
    session_token: str,
    supplied_token: str | None,
) -> None:
    origin, _secret = _csrf_configuration()
    if request.headers.get("origin") != origin:
        raise HTTPException(403, "Curator session request origin is not allowed")
    expected_token = _csrf_token(session_token)
    if not supplied_token or not hmac.compare_digest(supplied_token, expected_token):
        raise HTTPException(403, "Curator session CSRF token is missing or invalid")


def create_from_run(run_id: str, authorization: str | None, db) -> dict:
    principal = _owner_principal(
        authorization, "atlas:feedback:propose", ("operator", "agent_service"),
    )
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == run_id,
        DepartmentRun.tenant_id == principal.tenant_id,
    ))
    if run is None:
        raise HTTPException(404, "Unknown run")
    if run.blueprint_id != "roofline-plan-review" or run.status != "completed":
        raise HTTPException(409, "Only a completed roofline-plan-review run can enter Atlas review")

    records = list(db.scalars(
        select(PlatformContractRecord).where(PlatformContractRecord.run_id == run_id)
    ))
    by_type = {record.contract_type: record for record in records}
    if not {"ExecutionPlan", "ExperimentRun", "DecisionReceipt"}.issubset(by_type):
        raise HTTPException(409, "Run is missing its immutable platform contract records")

    contract_digests = {}
    for contract_type in ("ExecutionPlan", "ExperimentRun", "DecisionReceipt"):
        row = by_type[contract_type]
        observed_digest = _sha256(row.contract_json)
        if observed_digest != row.sha256:
            raise HTTPException(409, f"{contract_type} failed its stored SHA-256 integrity check")
        contract_digests[contract_type] = {
            "id": row.id,
            "sha256": row.sha256,
        }

    execution = by_type["ExecutionPlan"].contract_json
    experiment = by_type["ExperimentRun"].contract_json
    receipt = by_type["DecisionReceipt"].contract_json
    receipt_authority = receipt.get("extensions", {}).get("agentos", {})
    if (
        receipt.get("decision") != "hold"
        or receipt.get("gate_status") not in {"human_review_required", "incomplete"}
        or receipt.get("claims_allowed") is not False
        or receipt_authority.get("execution_authorized") is not False
        or receipt_authority.get("atlas_promotion_authorized") is not False
    ):
        raise HTTPException(409, "Only a non-authorizing held DecisionReceipt can enter Atlas review")
    if (
        execution.get("mission_ref") != experiment.get("mission_ref")
        or execution.get("plan_ref") != experiment.get("plan_ref")
        or receipt.get("mission_ref") != experiment.get("mission_ref")
        or receipt.get("plan_ref") != experiment.get("plan_ref")
        or experiment.get("id") not in receipt.get("run_refs", [])
    ):
        raise HTTPException(409, "DecisionReceipt references do not match the verified run contracts")
    imported_node = db.scalar(select(WorkNodeRecord).where(
        WorkNodeRecord.run_id == run_id,
        WorkNodeRecord.role == "import_plan",
        WorkNodeRecord.status == "passed",
    ))
    input_snapshot = imported_node.output_json if imported_node else None
    if not isinstance(input_snapshot, dict):
        raise HTTPException(409, "Run has no validated source snapshot")
    mission = input_snapshot.get("mission_spec")
    evidence_bundles = input_snapshot.get("evidence_bundles")
    plan = input_snapshot.get("plan_bundle")
    if not isinstance(mission, dict) or not isinstance(evidence_bundles, list) or not isinstance(plan, dict):
        raise HTTPException(409, "Persisted run snapshot is incomplete")
    evidence_hashes = input_snapshot.get("evidence_bundle_sha256")
    plan_hashes = plan.get("extensions", {}).get("rooflineos", {}).get("evidence_bundle_sha256", {})
    expected_evidence_hashes = {
        bundle.get("id"): _sha256(bundle) for bundle in evidence_bundles if isinstance(bundle, dict)
    }
    if (
        len(expected_evidence_hashes) != len(evidence_bundles)
        or evidence_hashes != expected_evidence_hashes
        or plan_hashes != expected_evidence_hashes
        or execution.get("mission_sha256") != _sha256(mission)
        or execution.get("plan_sha256") != _sha256(plan)
        or set(mission.get("evidence_bundle_refs", [])) != set(expected_evidence_hashes)
    ):
        raise HTTPException(409, "Validated source snapshot digests do not match the immutable run contracts")
    source_refs = []
    for bundle in evidence_bundles:
        for source in bundle.get("sources", []):
            if not isinstance(source, dict):
                raise HTTPException(409, "EvidenceBundle contains an invalid source reference")
            source_refs.append({
                "evidence_bundle_id": bundle["id"],
                "source_id": source.get("source_id"),
                "repository": source.get("repository"),
                "revision": source.get("revision"),
                "revision_kind": source.get("revision_kind"),
                "source_ref": source.get("source_ref"),
                "source_sha256": source.get("sha256"),
                "inspection_scope": source.get("inspection_scope"),
                "access_class": source.get("access_class"),
            })
    if not source_refs:
        raise HTTPException(409, "EvidenceBundle has no inspectable source references")
    task_quality = next(
        (item for item in experiment.get("observations", []) if item.get("metric") == "task_quality"),
        None,
    )
    proposal_id = f"atlas-feedback-{uuid4().hex}"
    created_at = datetime.now(timezone.utc)
    proposal = {
        "schema_version": "atlas.feedback-proposal.v1",
        "id": proposal_id,
        "status": "draft_awaiting_meaning_review",
        "review_required": True,
        "reviewed_by": None,
        "claims_allowed": False,
        "atlas_promotion_authorized": False,
        "source": {
            "agentos_run_id": run_id,
            "tenant_id": principal.tenant_id,
            "submitted_by_subject": principal.subject,
            "contracts": contract_digests,
            "mission_ref": mission.get("id"),
            "mission_sha256": _sha256(mission),
            "plan_ref": plan.get("id"),
            "plan_sha256": _sha256(plan),
            "evidence_bundles": [
                {"id": bundle.get("id"), "sha256": _sha256(bundle)}
                for bundle in evidence_bundles if isinstance(bundle, dict)
            ],
            "source_refs": source_refs,
        },
        "decision": {
            "value": receipt["decision"],
            "gate_status": receipt["gate_status"],
            "rationale": receipt.get("rationale", ""),
        },
        "task_quality": task_quality,
        "observations": experiment.get("observations", []),
        "artifacts": experiment.get("artifacts", []),
        "created_at": created_at.isoformat(),
        "review_boundary": "Proposal submission does not alter Atlas claims, signals, or publication state.",
    }
    _validate_proposal(proposal)
    proposal_sha256 = _sha256(proposal)
    existing = db.scalar(select(AtlasFeedbackProposalRecord).where(
        AtlasFeedbackProposalRecord.source_run_id == run_id,
        AtlasFeedbackProposalRecord.owner_tenant_id == principal.tenant_id,
    ))
    if existing:
        if existing.proposal_json.get("source", {}).get("contracts") != contract_digests:
            raise HTTPException(409, "An Atlas proposal already exists for a different run snapshot")
        return _view(existing)

    row = AtlasFeedbackProposalRecord(
        id=proposal_id,
        source_run_id=run_id,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
        proposal_sha256=proposal_sha256,
        proposal_json=proposal,
        created_at=created_at,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(select(AtlasFeedbackProposalRecord).where(
            AtlasFeedbackProposalRecord.source_run_id == run_id,
            AtlasFeedbackProposalRecord.owner_tenant_id == principal.tenant_id,
        ))
        if existing is None:
            raise HTTPException(409, "Concurrent Atlas proposal creation failed")
        return _view(existing)
    db.refresh(row)
    return _view(row)


@router.post("/runs/{run_id}/proposals", status_code=201)
def propose_run_feedback(
    run_id: str,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    return create_from_run(run_id, authorization, db)


@router.get("/proposals/{proposal_id}")
def read_run_feedback_proposal(
    proposal_id: str,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _owner_principal(
        authorization, "atlas:feedback:read", ("operator", "agent_service", "atlas_curator"),
    )
    row = db.scalar(select(AtlasFeedbackProposalRecord).where(
        AtlasFeedbackProposalRecord.id == proposal_id,
        AtlasFeedbackProposalRecord.owner_tenant_id == principal.tenant_id,
    ))
    if row is None:
        raise HTTPException(404, "Unknown proposal")
    return _view(row)


@router.get("/proposals")
def list_feedback_proposals(
    authorization: str | None = Header(default=None),
    session_token: str | None = Cookie(default=None, alias="atlas_curator_session"),
    db=Depends(session),
):
    principal = _curator_principal(
        authorization, session_token, "atlas:feedback:review:read",
    )
    proposals = list(db.scalars(
        select(AtlasFeedbackProposalRecord)
        .where(AtlasFeedbackProposalRecord.owner_tenant_id == principal.tenant_id)
        .order_by(AtlasFeedbackProposalRecord.created_at.desc(), AtlasFeedbackProposalRecord.id.desc())
    ))
    result = []
    for proposal in proposals:
        latest_review = db.scalar(select(AtlasFeedbackReviewRecord).where(
            AtlasFeedbackReviewRecord.proposal_id == proposal.id,
            AtlasFeedbackReviewRecord.owner_tenant_id == principal.tenant_id,
        ))
        result.append({"proposal": _view(proposal), "review": _review_view(latest_review) if latest_review else None})
    return result


@router.get("/session/csrf")
def feedback_session_csrf(
    authorization: str | None = Header(default=None),
    session_token: str | None = Cookie(default=None, alias="atlas_curator_session"),
):
    if not session_token:
        raise HTTPException(401, "A trusted curator session cookie is required")
    _curator_principal(
        authorization, session_token, "atlas:feedback:review:record",
    )
    return {"csrf_token": _csrf_token(session_token)}


@router.post("/proposals/{proposal_id}/reviews", status_code=201)
def review_feedback_proposal(
    proposal_id: str,
    body: FeedbackReviewInput,
    request: Request,
    authorization: str | None = Header(default=None),
    csrf_token: str | None = Header(default=None, alias="X-CSRF-Token"),
    session_token: str | None = Cookie(default=None, alias="atlas_curator_session"),
    db=Depends(session),
):
    principal = _curator_principal(
        authorization, session_token, "atlas:feedback:review:record",
    )
    if session_token:
        _check_cookie_csrf(request, session_token, csrf_token)
    proposal = db.scalar(select(AtlasFeedbackProposalRecord).where(
        AtlasFeedbackProposalRecord.id == proposal_id,
        AtlasFeedbackProposalRecord.owner_tenant_id == principal.tenant_id,
    ))
    if proposal is None:
        raise HTTPException(404, "Unknown proposal")
    proposal_view = _view(proposal)
    if body.proposal_sha256 != proposal_view["proposal_sha256"]:
        raise HTTPException(409, "Proposal changed since the reviewer opened it; reload before recording a decision")
    if not body.rationale.strip():
        raise HTTPException(422, "A non-empty review rationale is required")
    if proposal.created_by_subject == principal.subject:
        raise HTTPException(403, "Proposal submitter cannot review their own proposal")
    if proposal.proposal_json.get("claims_allowed") is not False or proposal.proposal_json.get("atlas_promotion_authorized") is not False:
        raise HTTPException(409, "Feedback proposal is not in a non-promoting review state")
    existing = db.scalar(select(AtlasFeedbackReviewRecord).where(
        AtlasFeedbackReviewRecord.proposal_id == proposal_id,
        AtlasFeedbackReviewRecord.owner_tenant_id == principal.tenant_id,
    ))
    if existing:
        raise HTTPException(409, "Proposal already has an immutable curator decision")
    review = AtlasFeedbackReviewRecord(
        id=f"atlas-feedback-review-{uuid4().hex}",
        proposal_id=proposal_id,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
        decision=body.decision,
        rationale=body.rationale.strip(),
        proposal_sha256=proposal_view["proposal_sha256"],
        created_at=datetime.now(timezone.utc),
    )
    db.add(review)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Proposal was reviewed concurrently") from exc
    db.refresh(review)
    return {"proposal": proposal_view, "review": _review_view(review)}
