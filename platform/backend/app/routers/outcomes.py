import hashlib
import json
from datetime import datetime, timezone
from typing import Annotated, Literal
from uuid import UUID, uuid4

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import Field, StringConstraints, model_validator
from sqlalchemy import JSON, ForeignKey, ForeignKeyConstraint, Index, String, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.models import DepartmentRun, WatchlistObservationRecord, verified_agent_run_events
from ..db.session import Base, session
from ..services.outcome_provenance import agent_verifier_origin_snapshot
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer, require_atlas_capability
from .decisions import DecisionRun, Label, Strict, tenant_run

router = APIRouter(prefix="/decisions/extraction/runs")


class OutcomeRecord(Base):
    __tablename__ = "extraction_outcome_observations"
    run_id: Mapped[str] = mapped_column(
        ForeignKey("extraction_decision_runs.id"), primary_key=True
    )
    sample_id: Mapped[str] = mapped_column(primary_key=True)
    # NULL is reserved for historical rows whose ownership could not be verified.
    tenant_id: Mapped[str | None] = mapped_column(String, nullable=True, index=True)
    # Actor attribution is stored outside the evidence JSON for direct auditing.
    recorded_by: Mapped[str | None] = mapped_column(String, nullable=True)
    recorded_at: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON)
    reopen: Mapped[bool]
    resolves_sample_id: Mapped[str | None] = mapped_column(String, nullable=True)


@event.listens_for(OutcomeRecord, "before_update")
def _reject_outcome_update(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


@event.listens_for(OutcomeRecord, "before_delete")
def _reject_outcome_delete(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


class OutcomeEvidencePinRecord(Base):
    __tablename__ = "extraction_outcome_evidence_pins"
    id: Mapped[str] = mapped_column(primary_key=True)
    run_id: Mapped[str] = mapped_column(String, nullable=False)
    opening_sample_id: Mapped[str] = mapped_column(String, nullable=False)
    tenant_id: Mapped[str] = mapped_column(String, nullable=False)
    # NULL means the historical payload label is not verified actor identity.
    submitted_by_actor: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (
        ForeignKeyConstraint(
            ["run_id", "opening_sample_id"],
            ["extraction_outcome_observations.run_id", "extraction_outcome_observations.sample_id"],
        ),
        Index("ix_extraction_outcome_evidence_run_opening", "run_id", "opening_sample_id"),
        Index("ix_extraction_outcome_evidence_tenant", "tenant_id"),
    )


class OutcomeEvidenceMeaningReviewRecord(Base):
    __tablename__ = "extraction_outcome_evidence_reviews"
    id: Mapped[str] = mapped_column(primary_key=True)
    evidence_pin_id: Mapped[str] = mapped_column(
        ForeignKey("extraction_outcome_evidence_pins.id"), unique=True, nullable=False
    )
    run_id: Mapped[str] = mapped_column(String, nullable=False)
    opening_sample_id: Mapped[str] = mapped_column(String, nullable=False)
    tenant_id: Mapped[str] = mapped_column(String, nullable=False)
    # NULL means the historical payload label is not verified actor identity.
    reviewed_by_actor: Mapped[str | None] = mapped_column(String, nullable=True)
    created_at: Mapped[str]
    payload: Mapped[dict] = mapped_column(JSON)
    __table_args__ = (
        ForeignKeyConstraint(
            ["run_id", "opening_sample_id"],
            ["extraction_outcome_observations.run_id", "extraction_outcome_observations.sample_id"],
        ),
        Index("ix_extraction_outcome_review_run_opening", "run_id", "opening_sample_id"),
        Index("ix_extraction_outcome_review_tenant", "tenant_id"),
    )


Index(
    "uq_extraction_outcome_resolution_target",
    OutcomeRecord.run_id,
    OutcomeRecord.resolves_sample_id,
    unique=True,
)


@event.listens_for(OutcomeRecord, "before_update")
def _reject_outcome_update(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


@event.listens_for(OutcomeRecord, "before_delete")
def _reject_outcome_delete(_mapper, _connection, _target):
    raise ValueError("DecisionOutcome records are append-only")


@event.listens_for(OutcomeEvidencePinRecord, "before_update")
def _reject_evidence_pin_update(_mapper, _connection, _target):
    raise ValueError("Outcome evidence pins are append-only")


@event.listens_for(OutcomeEvidencePinRecord, "before_delete")
def _reject_evidence_pin_delete(_mapper, _connection, _target):
    raise ValueError("Outcome evidence pins are append-only")


@event.listens_for(OutcomeEvidenceMeaningReviewRecord, "before_update")
def _reject_evidence_meaning_review_update(_mapper, _connection, _target):
    raise ValueError("Outcome evidence meaning reviews are append-only")


@event.listens_for(OutcomeEvidenceMeaningReviewRecord, "before_delete")
def _reject_evidence_meaning_review_delete(_mapper, _connection, _target):
    raise ValueError("Outcome evidence meaning reviews are append-only")


def _checked_evidence_pin_payload(row: OutcomeEvidencePinRecord) -> dict:
    payload = dict(row.payload)
    if row.submitted_by_actor is not None and payload.get("submitted_by") != row.submitted_by_actor:
        raise HTTPException(409, "Evidence pin actor does not match its immutable payload")
    return payload


def _checked_evidence_review_payload(row: OutcomeEvidenceMeaningReviewRecord) -> dict:
    payload = dict(row.payload)
    if row.reviewed_by_actor is not None and payload.get("reviewer_id") != row.reviewed_by_actor:
        raise HTTPException(409, "Evidence review actor does not match its immutable payload")
    if payload.get("contract_version") == "1.5.0":
        requirement = payload.get("requirement_text")
        if not isinstance(requirement, str) or hashlib.sha256(requirement.encode("utf-8")).hexdigest() != payload.get("requirement_sha256"):
            raise HTTPException(409, "Evidence review requirement does not match its immutable digest")
    return payload


class OutcomeOrigin(Strict):
    kind: Literal["decision_case", "watchlist_observation", "agent_verifier_event"]
    id: Label


class Outcome(Strict):
    sample_id: UUID
    source: Label
    observer: Label
    environment: Literal["shadow", "production"]
    audited: int = Field(ge=1, le=1_000_000)
    unsupported: int = Field(ge=0)
    correction_minutes: float | None = Field(default=None, ge=0)
    condition_observed: bool = False
    origin_observation: OutcomeOrigin | None = None
    additional_evidence_required: Label | None = None
    resolves_sample_id: UUID | None = None
    resolution_evidence: Label | None = None
    note: Label

    @model_validator(mode="after")
    def validate_counts(self):
        if self.unsupported > self.audited:
            raise ValueError("Unsupported briefs cannot exceed audited briefs.")
        if (self.resolves_sample_id is None) != (self.resolution_evidence is None):
            raise ValueError("A resolution must name the reopened sample and its evidence.")
        if self.resolves_sample_id is not None and self.condition_observed:
            raise ValueError("A resolution cannot also assert that the reopening condition still holds.")
        return self


class OutcomeEvidencePin(Strict):
    evidence_id: UUID
    source_reference: Label
    source_revision: Label
    locator: Label
    excerpt: str = Field(min_length=1, max_length=20_000)
    independent_source_attested: Literal[True]
    independence_attestation: str = Field(min_length=10, max_length=2_000)


class OutcomeEvidenceMeaningReview(Strict):
    decision: Literal["accept_for_planning", "request_more_evidence", "reject"]
    rationale: str = Field(min_length=10, max_length=2_000)
    requirement_assessment: Annotated[
        str, StringConstraints(min_length=10, max_length=2_000, strip_whitespace=True),
    ]


class RevisedFabricPlanInput(Strict):
    seq_len: int = Field(default=2048, ge=1, le=262_144)
    batch_size: int = Field(default=8, ge=1, le=8_192)
    output_tokens: int = Field(default=128, ge=1, le=32_768)
    ttft_sla_ms: float = Field(default=3000.0, gt=0, allow_inf_nan=False)
    tpot_sla_ms: float = Field(default=50.0, gt=0, allow_inf_nan=False)
    rl_rollout_fraction: float = Field(default=0.25, ge=0, le=1, allow_inf_nan=False)
    reward_noise: float = Field(default=0.0, ge=0, le=1, allow_inf_nan=False)
    device_memory_gb: float = Field(gt=0, le=512, allow_inf_nan=False)


def snapshot(row):
    result = {**row.payload, "recorded_at": row.recorded_at, "reopen": row.reopen}
    result["recorded_by"] = row.recorded_by
    return result


def unresolved_reopening_ids(rows: list[OutcomeRecord]) -> set[str]:
    unresolved = {str(row.sample_id) for row in rows if row.reopen}
    for row in rows:
        target = row.resolves_sample_id
        if target is not None:
            unresolved.discard(str(target))
    return unresolved


def _resolve_origin(db, run: DecisionRun, origin: OutcomeOrigin | None, tenant_id: str) -> dict | None:
    if origin is None:
        return None
    if origin.kind == "decision_case":
        case = next(
            (item for item in run.evidence.get("rows", []) if item.get("id") == origin.id),
            None,
        )
        if case is None:
            raise HTTPException(422, "origin_observation does not identify a case in this DecisionRun")
        material = {"kind": origin.kind, "id": origin.id, "case": case}
    elif origin.kind == "watchlist_observation":
        observation = db.get(WatchlistObservationRecord, origin.id)
        if observation is None or (observation.tenant_id is not None and observation.tenant_id != tenant_id):
            raise HTTPException(422, "origin_observation does not identify a stored watchlist observation")
        material = {
            "kind": origin.kind,
            "id": observation.id,
            "signal_id": observation.signal_id,
            "proposed_status": observation.proposed_status,
            "observed_value": observation.observed_value,
            "unit": observation.unit,
            "source_url": observation.source_url,
            "evidence_sha256": hashlib.sha256(observation.evidence.encode("utf-8")).hexdigest(),
            "created_at": observation.created_at.isoformat() if observation.created_at else None,
        }
    else:
        agent_run_id = origin.id.split(":node:", 1)[0].removeprefix("agent-run:")
        agent_run = db.get(DepartmentRun, agent_run_id)
        if agent_run is not None and agent_run.tenant_id != tenant_id:
            agent_run = None
        if agent_run is not None:
            try:
                agent_events = verified_agent_run_events(db, agent_run)
            except ValueError as exc:
                raise HTTPException(409, "AgentOS verifier event history failed integrity verification") from exc
        else:
            agent_events = []
        alert = next(
            (
                event
                for event in agent_events
                if event.get("event_type") == "flywheel_alert"
                and (event.get("origin_observation") or {}).get("id") == origin.id
            ),
            None,
        ) if agent_run is not None else None
        explicitly_linked = any(
            event.get("event_type") == "decision_run_link"
            and event.get("decision_run_id") == run.id
            for event in agent_events
        )
        if alert is None or not explicitly_linked:
            raise HTTPException(
                422,
                "origin_observation does not identify a verifier alert explicitly linked to this DecisionRun",
            )
        resolved = agent_verifier_origin_snapshot(alert, run.id)
        original = next(
            (
                row
                for row in db.scalars(
                    select(OutcomeRecord).where(OutcomeRecord.run_id == run.id)
                )
                if (row.payload.get("origin_observation") or {}).get("id") == origin.id
            ),
            None,
        )
        if original is None:
            raise HTTPException(422, "No stored DecisionOutcome matches this AgentOS verifier event")
        if (original.payload.get("origin_observation") or {}).get("sha256") != resolved["sha256"]:
            raise HTTPException(409, "AgentOS verifier evidence changed since the original outcome was recorded")
        return resolved
    digest = hashlib.sha256(
        json.dumps(material, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    return {"kind": origin.kind, "id": origin.id, "sha256": digest}


@router.get("/{run_id}/outcomes")
def outcomes_endpoint(
    run_id: str,
    reviewer: str = Depends(authenticated_reviewer),
    db=Depends(session),
):
    return outcomes(run_id, db, atlas_principal_tenant(reviewer))


def outcomes(run_id: str, db, tenant_id: str | None = None):
    if tenant_id is not None:
        tenant_run(db, run_id, tenant_id)
    elif not db.get(DecisionRun, run_id):
        raise HTTPException(404, "Unknown comparison")
    rows = db.scalars(
        select(OutcomeRecord)
        .where(OutcomeRecord.run_id == run_id)
        .order_by(OutcomeRecord.recorded_at.desc())
    ).all()
    unresolved = unresolved_reopening_ids(rows)
    pin_query = select(OutcomeEvidencePinRecord).where(OutcomeEvidencePinRecord.run_id == run_id)
    if tenant_id is not None:
        pin_query = pin_query.where(OutcomeEvidencePinRecord.tenant_id == tenant_id)
    evidence_pins = []
    for row in db.scalars(pin_query.order_by(OutcomeEvidencePinRecord.created_at)):
        pin = _checked_evidence_pin_payload(row)
        pin["authenticated_submitter_id"] = row.submitted_by_actor
        review = db.scalar(
            select(OutcomeEvidenceMeaningReviewRecord).where(
                OutcomeEvidenceMeaningReviewRecord.evidence_pin_id == row.id,
                OutcomeEvidenceMeaningReviewRecord.tenant_id == row.tenant_id,
            )
        )
        if review is not None:
            review_payload = _checked_evidence_review_payload(review)
            review_payload["authenticated_reviewer_id"] = review.reviewed_by_actor
            pin["meaning_review"] = review_payload
        evidence_pins.append(pin)
    return {
        "needs_review": bool(unresolved),
        "unresolved_sample_ids": sorted(unresolved),
        "observations": [snapshot(row) for row in rows],
        "evidence_pins": evidence_pins,
    }


@router.post("/{run_id}/outcomes/{sample_id}/evidence-pins", status_code=201)
def pin_followup_evidence_endpoint(
    run_id: str,
    sample_id: str,
    body: OutcomeEvidencePin,
    reviewer: str = Depends(authenticated_reviewer),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    decision = tenant_run(db, run_id, tenant_id)
    if not decision.signed_review:
        raise HTTPException(409, "A signed decision is required before pinning follow-up evidence")
    opening = db.scalar(
        select(OutcomeRecord)
        .where(OutcomeRecord.run_id == run_id, OutcomeRecord.sample_id == sample_id)
        .with_for_update()
    )
    rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == run_id)))
    if opening is None or not opening.reopen or sample_id not in unresolved_reopening_ids(rows):
        raise HTTPException(409, "Follow-up evidence can only be pinned to an unresolved reopening")
    origin = opening.payload.get("origin_observation")
    if not isinstance(origin, dict):
        raise HTTPException(409, "The reopening has no pinned origin")
    resolved_origin = _resolve_origin(
        db,
        decision,
        OutcomeOrigin.model_validate({"kind": origin.get("kind"), "id": origin.get("id")}),
        tenant_id,
    )
    if resolved_origin != origin:
        raise HTTPException(409, "The reopening origin changed since it was recorded")
    created_at = datetime.now(timezone.utc).isoformat()
    decision_sha256 = hashlib.sha256(
        json.dumps({"evidence": decision.evidence, "review": decision.signed_review}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    opening_sha256 = hashlib.sha256(
        json.dumps(snapshot(opening), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    ).hexdigest()
    excerpt_sha256 = hashlib.sha256(body.excerpt.encode("utf-8")).hexdigest()
    payload = {
        "contract_type": "OutcomeEvidencePin",
        "contract_version": "1.3.0",
        "id": f"atlas:outcome-evidence:{body.evidence_id}",
        "created_at": created_at,
        "producer": {
            "system": "signal_desk",
            "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": "worktree",
        },
        "decision_run_id": run_id,
        "decision_snapshot_sha256": decision_sha256,
        "opening_sample_id": sample_id,
        "opening_sha256": opening_sha256,
        "origin_observation": origin,
        "source_reference": body.source_reference,
        "source_revision": body.source_revision,
        "locator": body.locator,
        "excerpt_sha256": excerpt_sha256,
        "independence_attestation": body.independence_attestation,
        "independent_source_attested": True,
        "submitted_by": reviewer,
        "status": "awaiting_meaning_review",
        "evidence_class": "operator_supplied",
        "claims_allowed": False,
        "human_review_required": True,
    }
    from ..services.agent_dag import _validate_platform_contract

    _validate_platform_contract(payload)
    existing = db.get(OutcomeEvidencePinRecord, payload["id"])
    if existing is not None:
        if existing.tenant_id != tenant_id:
            raise HTTPException(404, "Unknown evidence pin")
        if existing.submitted_by_actor is None:
            raise HTTPException(409, "This historical evidence pin has unknown actor identity; submit a new pin with a fresh evidence ID")
        saved_payload = _checked_evidence_pin_payload(existing)
        if existing.submitted_by_actor != reviewer:
            raise HTTPException(409, "An evidence pin identifier cannot be replayed by another principal")
        retry_payload = {key: value for key, value in payload.items() if key != "created_at"}
        saved_payload = {key: value for key, value in saved_payload.items() if key != "created_at"}
        if saved_payload != retry_payload:
            raise HTTPException(409, "This evidence pin identifier already refers to another source")
        saved_payload["created_at"] = existing.payload.get("created_at")
        saved_payload["authenticated_submitter_id"] = existing.submitted_by_actor
        return saved_payload
    db.add(OutcomeEvidencePinRecord(
        id=payload["id"], run_id=run_id, opening_sample_id=sample_id,
        tenant_id=tenant_id, submitted_by_actor=reviewer, created_at=created_at, payload=payload,
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        saved = db.get(OutcomeEvidencePinRecord, payload["id"])
        if saved is not None:
            if saved.tenant_id != tenant_id:
                raise HTTPException(404, "Unknown evidence pin") from exc
            if saved.submitted_by_actor is None or saved.submitted_by_actor != reviewer:
                raise HTTPException(409, "Evidence pin retry has unknown or different actor identity") from exc
            saved_payload = _checked_evidence_pin_payload(saved)
            retry_payload = {key: value for key, value in payload.items() if key != "created_at"}
            saved_payload = {key: value for key, value in saved_payload.items() if key != "created_at"}
            if saved_payload == retry_payload:
                saved_payload["created_at"] = saved.payload.get("created_at")
                saved_payload["authenticated_submitter_id"] = saved.submitted_by_actor
                return saved_payload
            raise HTTPException(409, "This evidence pin identifier already refers to another source") from exc
        raise HTTPException(409, "Evidence pin could not be appended; refresh and retry") from exc
    return {**payload, "authenticated_submitter_id": reviewer}


@router.post("/{run_id}/outcomes/{sample_id}/evidence-pins/{pin_id}/reviews", status_code=201)
def review_followup_evidence_endpoint(
    run_id: str, sample_id: str, pin_id: str, body: OutcomeEvidenceMeaningReview,
    reviewer: str = Depends(require_atlas_capability("evidence.review")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    decision = tenant_run(db, run_id, tenant_id)
    if not decision.signed_review:
        raise HTTPException(409, "A signed decision is required before reviewing evidence")
    pin_row = db.get(OutcomeEvidencePinRecord, pin_id)
    if pin_row is None or pin_row.tenant_id != tenant_id or pin_row.run_id != run_id or pin_row.opening_sample_id != sample_id:
        raise HTTPException(404, "Unknown evidence pin")
    pin = _checked_evidence_pin_payload(pin_row)
    if pin_row.submitted_by_actor is None:
        raise HTTPException(409, "Cannot establish independent review because this historical evidence pin's submitter identity is unknown")
    if reviewer == pin_row.submitted_by_actor:
        raise HTTPException(403, "A different reviewer must review the evidence pin")
    opening = db.get(OutcomeRecord, (run_id, sample_id))
    rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == run_id)))
    if opening is None or sample_id not in unresolved_reopening_ids(rows):
        raise HTTPException(409, "Evidence can only be reviewed for an unresolved reopening")
    requirement_text = opening.payload.get("additional_evidence_required")
    if not isinstance(requirement_text, str) or len(requirement_text.strip()) < 1:
        raise HTTPException(409, "This reopening has no recorded evidence requirement to compare")
    requirement_text = requirement_text.strip()
    requirement_sha = hashlib.sha256(requirement_text.encode("utf-8")).hexdigest()
    decision_sha = hashlib.sha256(json.dumps({"evidence": decision.evidence, "review": decision.signed_review}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    opening_sha = hashlib.sha256(json.dumps(snapshot(opening), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    origin = opening.payload.get("origin_observation")
    if not isinstance(origin, dict) or _resolve_origin(
        db, decision, OutcomeOrigin.model_validate({"kind": origin.get("kind"), "id": origin.get("id")}), tenant_id
    ) != origin:
        raise HTTPException(409, "The reopening origin changed since it was recorded")
    if (pin.get("decision_snapshot_sha256"), pin.get("opening_sha256"), pin.get("origin_observation")) != (decision_sha, opening_sha, origin):
        raise HTTPException(409, "Decision, reopening, or origin changed since this evidence was pinned")
    existing = db.scalar(select(OutcomeEvidenceMeaningReviewRecord).where(OutcomeEvidenceMeaningReviewRecord.evidence_pin_id == pin_id))
    if existing:
        saved = _checked_evidence_review_payload(existing)
        if existing.reviewed_by_actor is None:
            raise HTTPException(409, "This historical evidence review has unknown actor identity")
        if existing.tenant_id == tenant_id and existing.reviewed_by_actor == reviewer and saved.get("decision") == body.decision and saved.get("rationale") == body.rationale and saved.get("requirement_assessment") == body.requirement_assessment and saved.get("requirement_sha256") == requirement_sha:
            return {**saved, "authenticated_reviewer_id": existing.reviewed_by_actor}
        raise HTTPException(409, "This evidence pin already has an append-only Meaning Review")
    from ..services.agent_dag import _validate_platform_contract
    now = datetime.now(timezone.utc).isoformat()
    payload = {
        "contract_type": "OutcomeEvidenceReview", "contract_version": "1.5.0",
        "id": f"atlas:outcome-evidence-review:{uuid4()}", "created_at": now,
        "producer": {**pin["producer"], "revision": "worktree"},
        "evidence_pin_id": pin_id, "evidence_pin_sha256": hashlib.sha256(json.dumps(pin, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest(),
        "decision_run_id": run_id, "decision_snapshot_sha256": decision_sha,
        "opening_sample_id": sample_id, "opening_sha256": opening_sha,
        "origin_observation_sha256": origin["sha256"],
        "requirement_text": requirement_text, "requirement_sha256": requirement_sha,
        "requirement_assessment": body.requirement_assessment, "decision": body.decision,
        "rationale": body.rationale, "reviewer_id": reviewer, "claims_allowed": False,
        "execution_authorized": False, "fabric_plan_allowed": body.decision == "accept_for_planning",
        "plan_approval_required": True,
    }
    _validate_platform_contract(payload)
    db.add(OutcomeEvidenceMeaningReviewRecord(
        id=payload["id"], evidence_pin_id=pin_id, run_id=run_id,
        opening_sample_id=sample_id, tenant_id=tenant_id,
        reviewed_by_actor=reviewer, created_at=now, payload=payload,
    ))
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "A Meaning Review was concurrently recorded; refresh") from exc
    return {**payload, "authenticated_reviewer_id": reviewer}


@router.post("/{run_id}/outcomes/{sample_id}/evidence-pins/{pin_id}/fabric-plan", status_code=201)
def revised_fabric_plan_endpoint(
    run_id: str, sample_id: str, pin_id: str, body: RevisedFabricPlanInput,
    tasks: BackgroundTasks, reviewer: str = Depends(require_atlas_capability("agent.run")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    decision = tenant_run(db, run_id, tenant_id)
    pin_row = db.get(OutcomeEvidencePinRecord, pin_id)
    if pin_row is None or pin_row.tenant_id != tenant_id or pin_row.run_id != run_id or pin_row.opening_sample_id != sample_id:
        raise HTTPException(404, "Unknown evidence pin")
    pin = _checked_evidence_pin_payload(pin_row)
    if pin_row.submitted_by_actor is None:
        raise HTTPException(409, "Cannot plan from an evidence pin whose authenticated submitter is unknown")
    review_row = db.scalar(select(OutcomeEvidenceMeaningReviewRecord).where(OutcomeEvidenceMeaningReviewRecord.evidence_pin_id == pin_id, OutcomeEvidenceMeaningReviewRecord.tenant_id == tenant_id))
    if review_row is None or review_row.payload.get("decision") != "accept_for_planning":
        raise HTTPException(409, "An accepted independent Meaning Review is required before Fabric planning")
    review = _checked_evidence_review_payload(review_row)
    if review_row.reviewed_by_actor is None:
        raise HTTPException(409, "Cannot plan from an evidence review whose authenticated reviewer is unknown")
    opening = db.get(OutcomeRecord, (run_id, sample_id))
    recorded_requirement = opening.payload.get("additional_evidence_required") if opening else None
    if (
        review.get("contract_version") != "1.5.0"
        or not isinstance(recorded_requirement, str)
        or review.get("requirement_text") != recorded_requirement.strip()
        or review.get("requirement_sha256") != hashlib.sha256(recorded_requirement.strip().encode("utf-8")).hexdigest()
    ):
        raise HTTPException(409, "A current requirement comparison is required before Fabric planning")
    if review_row.reviewed_by_actor == pin_row.submitted_by_actor:
        raise HTTPException(409, "Evidence review is not independent of its authenticated submitter")
    rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == run_id)))
    if opening is None or sample_id not in unresolved_reopening_ids(rows):
        raise HTTPException(409, "Fabric planning requires an unresolved reopening")
    decision_sha = hashlib.sha256(json.dumps({"evidence": decision.evidence, "review": decision.signed_review}, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    opening_sha = hashlib.sha256(json.dumps(snapshot(opening), sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()
    if pin.get("decision_snapshot_sha256") != decision_sha or pin.get("opening_sha256") != opening_sha or review.get("evidence_pin_sha256") != hashlib.sha256(json.dumps(pin, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest():
        raise HTTPException(409, "Pinned decision or reopening changed after Meaning Review")
    origin = opening.payload.get("origin_observation")
    if not isinstance(origin, dict) or _resolve_origin(
        db, decision, OutcomeOrigin.model_validate({"kind": origin.get("kind"), "id": origin.get("id")}), tenant_id
    ) != origin:
        raise HTTPException(409, "The reopening origin changed since it was recorded")
    if review.get("decision_snapshot_sha256") != pin.get("decision_snapshot_sha256") or review.get("opening_sha256") != pin.get("opening_sha256") or review.get("origin_observation_sha256") != origin.get("sha256"):
        raise HTTPException(409, "Meaning Review does not match the pinned decision, opening, or origin")
    from ..services.outcome_replan_planner import build_revised_fabric_plan
    try:
        bundle = build_revised_fabric_plan(decision, opening, pin, review, body)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    from .agents import launch
    from ..schemas.agents import Launch
    run = launch(Launch(blueprint_id="roofline-plan-review", router_mode="local_replay", input_contract=bundle), tasks, db, reviewer)
    run_row = db.get(DepartmentRun, run["id"])
    run_row.events = [*(run_row.events or []), {"event_type": "outcome_evidence_fabric_plan", "evidence_pin_id": pin_id, "meaning_review_id": review["id"], "claims_allowed": False, "execution_authorized": False}]
    db.commit()
    return run


@router.post("/{run_id}/outcomes")
def observe_endpoint(run_id: str, body: Outcome, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    return observe(run_id, body, db, reviewer)


def observe(run_id: str, body: Outcome, db, reviewer: str | None = None):
    run = tenant_run(db, run_id, atlas_principal_tenant(reviewer)) if reviewer else db.get(DecisionRun, run_id)
    if not run:
        raise HTTPException(404, "Unknown comparison")
    if not run.signed_review:
        raise HTTPException(409, "A signed decision is required.")
    if body.environment == "production" and (
        run.signed_review["action"] != "pilot" or run.evidence["origin"] != "team"
    ):
        raise HTTPException(422, "Production outcomes require a signed team pilot.")
    cap = run.signed_review.get("max_unsupported_pct")
    reopens = body.condition_observed or (
        cap is not None and 100 * body.unsupported > cap * body.audited
    )
    existing = db.get(OutcomeRecord, (run_id, str(body.sample_id)))
    if existing is not None:
        payload = body.model_dump(mode="json")
        submitted_origin = body.origin_observation
        stored_origin = existing.payload.get("origin_observation")
        if (submitted_origin is None) != (stored_origin is None) or (
            submitted_origin is not None
            and (submitted_origin.kind != stored_origin.get("kind") or submitted_origin.id != stored_origin.get("id"))
        ):
            raise HTTPException(409, "This observation identifier already refers to another sample.")
        payload["origin_observation"] = stored_origin
        payload["recorded_by"] = reviewer or body.observer
        if existing.payload != payload:
            raise HTTPException(409, "This observation identifier already refers to another sample.")
        return snapshot(existing)
    tenant_id = atlas_principal_tenant(reviewer) if reviewer else "legacy"
    origin = _resolve_origin(db, run, body.origin_observation, tenant_id)
    if reopens and origin is None:
        raise HTTPException(422, "A reopened outcome must identify its originating observation")
    if reopens and body.additional_evidence_required is None:
        raise HTTPException(422, "A reopened outcome must state the additional evidence needed to resolve it")
    payload = body.model_dump(mode="json")
    payload["origin_observation"] = origin
    payload["recorded_by"] = reviewer or body.observer
    if body.resolves_sample_id is not None:
        target_id = str(body.resolves_sample_id)
        target = db.scalar(
            select(OutcomeRecord)
            .where(OutcomeRecord.run_id == run_id, OutcomeRecord.sample_id == target_id)
            .with_for_update()
        )
        if target is None or not target.reopen:
            raise HTTPException(422, "resolves_sample_id must identify a reopened outcome in this DecisionRun.")
        target_origin = target.payload.get("origin_observation")
        if origin is None or origin != target_origin:
            raise HTTPException(422, "A resolution must retain the original outcome's pinned origin.")
        existing_rows = list(db.scalars(select(OutcomeRecord).where(OutcomeRecord.run_id == run_id)))
        if target_id not in unresolved_reopening_ids(existing_rows):
            raise HTTPException(409, "This reopening already has a resolution event.")
        if reopens:
            raise HTTPException(422, "A resolution sample cannot reopen the same DecisionRun.")
    row = OutcomeRecord(
        run_id=run_id,
        sample_id=str(body.sample_id),
        tenant_id=tenant_id,
        recorded_by=reviewer,
        recorded_at=datetime.now(timezone.utc).isoformat(),
        payload=payload,
        reopen=reopens,
        resolves_sample_id=str(body.resolves_sample_id) if body.resolves_sample_id else None,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        row = db.get(OutcomeRecord, (run_id, str(body.sample_id)))
        if row is None or row.payload != payload:
            if body.resolves_sample_id is not None and db.scalars(
                select(OutcomeRecord).where(
                    OutcomeRecord.run_id == run_id,
                    OutcomeRecord.resolves_sample_id == str(body.resolves_sample_id),
                )
            ).first() is not None:
                raise HTTPException(409, "This reopening already has a resolution event.")
            raise HTTPException(
                409, "This observation identifier already refers to another sample."
            )
    return snapshot(row)
