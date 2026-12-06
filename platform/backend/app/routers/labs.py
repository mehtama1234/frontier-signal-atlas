from pathlib import Path
from datetime import datetime, timedelta, timezone
import hashlib
import json
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    LabAuditDispositionLinkRecord, LabAuditReviewDecisionRecord, LabAuditReviewPacketRecord,
    LabDefinition, LabExecutionDispositionRecord, LabExecutionEvent,
    LabExecutionJobRecord, LabExecutionRecord,
)
from ..db.session import ROOT, session
from ..services.atlas_service import record
from ..services.lab_jobs import enqueue_lab_job
from ..services.lab_runner import sweep
from ..services.lab_audit_verifier import verify as verify_lab_audit
from ..services.reviewer_auth import atlas_principal_tenant, authenticated_reviewer, require_atlas_capability

router = APIRouter(prefix="/labs")


class LabDispositionRequest(BaseModel):
    outcome: Literal["replay_result_accepted", "replay_result_rejected", "prior_outcome_remains_unknown"]
    rationale: str = Field(min_length=8, max_length=1000)


def _metrics_digest(record):
    if record is None:
        return None
    canonical = json.dumps(record.metrics_json, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _canonical_digest(value) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _audit_disposition_link_view(db, link: LabAuditDispositionLinkRecord) -> dict:
    packet = db.get(LabAuditReviewPacketRecord, link.packet_id)
    review = db.get(LabAuditReviewDecisionRecord, link.review_decision_id)
    disposition = db.get(LabExecutionDispositionRecord, link.disposition_id)
    source_job = db.get(LabExecutionJobRecord, link.source_execution_id)
    replay_job = db.get(LabExecutionJobRecord, link.replay_execution_id)
    disposition_material = ({key: getattr(disposition, key) for key in (
        "id", "source_execution_id", "replay_execution_id", "tenant_id", "created_by",
        "created_at", "outcome", "rationale", "source_metrics_sha256", "replay_metrics_sha256",
    )} if disposition else {})
    review_material = ({key: getattr(review, key) for key in (
        "id", "packet_id", "tenant_id", "reviewer", "decision", "rationale",
        "packet_sha256", "report_sha256", "created_at",
    )} if review else {})
    link_material = {key: getattr(link, key) for key in (
        "id", "tenant_id", "packet_id", "disposition_id", "source_execution_id",
        "replay_execution_id", "linked_by", "created_at", "packet_sha256", "report_sha256",
        "review_decision_id", "review_decision_sha256", "disposition_sha256",
    )}
    archive_valid = False
    if packet:
        try:
            archive = json.loads(packet.archive_json)
            current_report = verify_lab_audit(archive)
            expected_disposition = dict(disposition_material)
            expected_disposition.pop("tenant_id", None)
            entries = archive.get("payload", {}).get("entries", [])
            archived_ids = {entry.get("execution_id") for entry in entries if isinstance(entry, dict)}
            archive_valid = bool(
                current_report.get("valid") is True
                and current_report == packet.report_json
                and _canonical_digest(packet.report_json) == packet.report_sha256
                and hashlib.sha256(packet.archive_json.encode("utf-8")).hexdigest() == packet.archive_sha256
                and archive.get("manifest", {}).get("payload_sha256") == packet.payload_sha256
                and archive.get("manifest", {}).get("manifest_sha256") == packet.manifest_sha256
                and {link.source_execution_id, link.replay_execution_id}.issubset(archived_ids)
                and expected_disposition in [entry.get("disposition") for entry in entries if isinstance(entry, dict)]
            )
        except (json.JSONDecodeError, TypeError, ValueError):
            archive_valid = False
    integrity_valid = bool(
        packet and review and disposition and archive_valid
        and packet.tenant_id == link.tenant_id
        and packet.evidence_class == "deterministic_local_lab_simulation"
        and packet.archive_sha256 == link.packet_sha256
        and packet.report_sha256 == link.report_sha256
        and review.tenant_id == link.tenant_id
        and review.decision == "accept_for_internal_review"
        and review.reviewer != packet.uploaded_by
        and review.packet_sha256 == packet.archive_sha256
        and review.report_sha256 == packet.report_sha256
        and _canonical_digest(review_material) == link.review_decision_sha256
        and disposition.tenant_id == link.tenant_id
        and disposition.source_execution_id == link.source_execution_id
        and disposition.replay_execution_id == link.replay_execution_id
        and source_job and source_job.tenant_id == link.tenant_id
        and replay_job and replay_job.tenant_id == link.tenant_id
        and replay_job.replay_of_execution_id == source_job.id
        and _canonical_digest(disposition_material) == link.disposition_sha256
        and _canonical_digest(link_material) == link.link_sha256
    )
    return {
        "link_id": link.id, "packet_id": link.packet_id,
        "packet_sha256": link.packet_sha256, "payload_sha256": packet.payload_sha256 if packet else None,
        "manifest_sha256": packet.manifest_sha256 if packet else None,
        "review_decision_id": link.review_decision_id,
        "reviewer": review.reviewer if review else None,
        "review_decision_sha256": link.review_decision_sha256,
        "disposition_id": link.disposition_id,
        "disposition_sha256": link.disposition_sha256,
        "link_sha256": link.link_sha256, "integrity_valid": integrity_valid,
        "evidence_class": packet.evidence_class if packet else None,
        "review_href": f"/operations#lab-audit-packet-{link.packet_id}",
    }


@router.get("")
def labs(reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    latest_by_lab = {}
    for execution in db.scalars(
        select(LabExecutionRecord)
        .where(LabExecutionRecord.tenant_id == tenant_id)
        .order_by(LabExecutionRecord.created_at.desc(), LabExecutionRecord.id.desc())
    ):
        latest_by_lab.setdefault(execution.lab_id, execution)
    result = []
    for lab in db.scalars(select(LabDefinition).order_by(LabDefinition.id)):
        latest = latest_by_lab.get(lab.id)
        result.append({
            **record(lab, ("file_path", "last_metrics_json", "last_takeaway")),
            "last_metrics_json": latest.metrics_json if latest else None,
            "last_takeaway": latest.takeaway if latest else None,
            "last_execution_at": latest.created_at if latest else None,
            "last_execution_by": latest.created_by if latest else None,
        })
    return result


@router.get("/runs")
def lab_runs(reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    """Return recent tenant-owned lab attempts with their immutable lifecycle events."""
    tenant_id = atlas_principal_tenant(reviewer)
    rows = db.scalars(
        select(LabExecutionEvent)
        .where(LabExecutionEvent.tenant_id == tenant_id)
        .order_by(LabExecutionEvent.created_at.desc(), LabExecutionEvent.id.desc())
        .limit(300)
    )
    grouped = {}
    for row in rows:
        item = grouped.setdefault(row.execution_id, {
            "execution_id": row.execution_id,
            "lab_id": row.lab_id,
            "created_by": row.created_by,
            "events": [],
        })
        item["events"].append({"status": row.status, "at": row.created_at, "reason": row.reason})
    active_lease_ids = set(db.scalars(
        select(LabExecutionJobRecord.id).where(
            LabExecutionJobRecord.tenant_id == tenant_id,
            LabExecutionJobRecord.status == "running",
            LabExecutionJobRecord.lease_expires_at > datetime.now(timezone.utc).timestamp(),
        )
    ))
    cutoff = datetime.now(timezone.utc) - timedelta(seconds=30)
    result = []
    for item in grouped.values():
        latest = item["events"][0]
        item["status"] = latest["status"]
        item["reason"] = latest["reason"]
        if latest["status"] == "running":
            started = datetime.fromisoformat(latest["at"])
            if started < cutoff and item["execution_id"] not in active_lease_ids:
                item["status"] = "interrupted"
                item["reason"] = "Worker stopped before recording a terminal event"
        item["events"].reverse()
        result.append(item)
    jobs = list(db.scalars(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.tenant_id == tenant_id,
    ).order_by(LabExecutionJobRecord.created_at.desc())))
    jobs_by_id = {job.id: job for job in jobs}
    results = {row.id: row for row in db.scalars(select(LabExecutionRecord).where(
        LabExecutionRecord.tenant_id == tenant_id,
    ))}
    dispositions = {row.source_execution_id: row for row in db.scalars(select(LabExecutionDispositionRecord).where(
        LabExecutionDispositionRecord.tenant_id == tenant_id,
    ))}
    audit_links = {}
    for link in db.scalars(select(LabAuditDispositionLinkRecord).where(
        LabAuditDispositionLinkRecord.tenant_id == tenant_id,
    ).order_by(LabAuditDispositionLinkRecord.created_at.desc(), LabAuditDispositionLinkRecord.id).limit(10)):
        audit_links.setdefault(link.source_execution_id, []).append(_audit_disposition_link_view(db, link))
    children = {}
    for job in jobs:
        if job.replay_of_execution_id:
            children.setdefault(job.replay_of_execution_id, []).append(job)
    for item in result:
        job = jobs_by_id.get(item["execution_id"])
        evidence = results.get(item["execution_id"])
        item.update({
            "attempts": job.attempts if job else None,
            "recovery_state": job.recovery_state if job else None,
            "replay_of_execution_id": job.replay_of_execution_id if job else None,
            "result": ({"metrics": evidence.metrics_json, "takeaway": evidence.takeaway,
                        "evidence_class": "deterministic_local_lab_simulation"} if evidence else None),
            "replay_children": [
                {"execution_id": child.id, "status": child.status, "attempts": child.attempts,
                 "recovery_state": child.recovery_state}
                for child in sorted(children.get(item["execution_id"], []), key=lambda child: child.created_at)
            ],
        })
        disposition = dispositions.get(item["execution_id"])
        item["disposition"] = ({
            "id": disposition.id, "replay_execution_id": disposition.replay_execution_id,
            "outcome": disposition.outcome, "rationale": disposition.rationale,
            "created_by": disposition.created_by, "created_at": disposition.created_at,
            "source_metrics_sha256": disposition.source_metrics_sha256,
            "replay_metrics_sha256": disposition.replay_metrics_sha256,
        } if disposition else None)
        item["audit_packet_links"] = audit_links.get(item["execution_id"], [])
    return result


@router.post("/{execution_id}/disposition", status_code=status.HTTP_201_CREATED)
def record_lab_disposition(
    execution_id: str,
    body: LabDispositionRequest,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Record one immutable operator conclusion for a terminal uncertain replay pair."""
    tenant_id = atlas_principal_tenant(reviewer)
    source = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.id == execution_id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ).with_for_update())
    if source is None:
        raise HTTPException(404, "Unknown tenant-owned source execution")
    if source.recovery_state != "terminal_outcome_unknown":
        raise HTTPException(409, "Only an execution with a terminal unknown outcome can be resolved")
    replay = db.scalar(select(LabExecutionJobRecord).where(
        LabExecutionJobRecord.replay_of_execution_id == source.id,
        LabExecutionJobRecord.tenant_id == tenant_id,
    ))
    if replay is None:
        raise HTTPException(409, "No tenant-owned replay is linked to this execution")
    if replay.status not in {"completed", "failed", "rejected", "timed_out"}:
        raise HTTPException(409, "Wait for the linked replay to reach a terminal state before resolving it")
    source_result = db.get(LabExecutionRecord, source.id)
    replay_result = db.get(LabExecutionRecord, replay.id)
    rationale = body.rationale.strip()
    if len(rationale) < 8:
        raise HTTPException(422, "Rationale must contain at least 8 non-whitespace characters")
    if body.outcome == "replay_result_accepted" and replay_result is None:
        raise HTTPException(422, "A replay result must be recorded before it can be accepted")
    row = LabExecutionDispositionRecord(
        id=str(uuid4()), source_execution_id=source.id, replay_execution_id=replay.id,
        tenant_id=tenant_id, created_by=reviewer, created_at=datetime.now(timezone.utc).isoformat(),
        outcome=body.outcome, rationale=rationale,
        source_metrics_sha256=_metrics_digest(source_result),
        replay_metrics_sha256=_metrics_digest(replay_result),
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "A final disposition has already been recorded for this execution") from exc
    return {
        "id": row.id, "source_execution_id": row.source_execution_id,
        "replay_execution_id": row.replay_execution_id, "outcome": row.outcome,
        "rationale": row.rationale, "created_by": row.created_by,
        "created_at": row.created_at,
        "source_metrics_sha256": row.source_metrics_sha256,
        "replay_metrics_sha256": row.replay_metrics_sha256,
    }


@router.post("/{repo_id}/{lab_id}/run", status_code=status.HTTP_202_ACCEPTED)
def run(repo_id: str, lab_id: str, reviewer: str = Depends(authenticated_reviewer), db=Depends(session)):
    lab = db.get(LabDefinition, f"{repo_id}:{lab_id}")
    if not lab:
        raise HTTPException(404, "Unknown lab")
    path = Path(lab.file_path).resolve()
    if path != ROOT / repo_id / "labs" / (lab_id + ".py") or not path.is_file():
        raise HTTPException(404, "Missing source")
    job = enqueue_lab_job(db, lab=lab, tenant_id=atlas_principal_tenant(reviewer), actor=reviewer)
    return {"execution_id": job.id, "status": "queued", "created_at": job.created_at,
            "created_by": reviewer, "evidence_class": "deterministic_local_lab_simulation"}


router.add_api_route("/phase-sweep", sweep, methods=["POST"])
