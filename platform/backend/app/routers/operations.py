"""Tenant-scoped operational summaries and explicit queue controls."""

import httpx
from fastapi import APIRouter, Depends
from fastapi.responses import Response

from ..db.session import session
from ..schemas.operations import (
    LabAuditPacketReview,
    LabAuditPacketUpload,
    LabReplayRequest,
)
from ..services.lab_jobs import set_lab_queue_mode_in_session
from ..services.operations_service import (
    MAX_LAB_AUDIT_EXPORT_EXECUTIONS,
    _audit_packet_row,
    _canonical_json,
    _delivery_event_is_intact,
    _iso,
    _lab_audit_link_material,
    _lab_audit_review_digest,
    _lab_disposition_archive_material,
    _lab_disposition_digest,
    _lab_disposition_material,
    _lab_worker_snapshot,
    _sha256_json,
    _utc,
    build_lab_audit_export,
    build_operations_summary,
    create_lab_audit_packet_record,
    get_lab_audit_packet_record,
    link_lab_audit_packet_to_disposition_record,
    list_lab_audit_packets_for_reviewer,
    replay_uncertain_lab_record,
    review_lab_audit_packet_record,
)
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability

router = APIRouter(prefix="/operations")


@router.get("/summary")
def operations_summary(reviewer: str = Depends(require_atlas_capability("operations.read")), db=Depends(session)):
    """Return tenant-scoped counts plus actor-scoped shared ledger counts, never raw event content."""
    return build_operations_summary(db, reviewer)


@router.get("/labs/audit-export")
def export_lab_audit(
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    """Download a bounded, tenant-owned lab attempt and replay disposition archive."""
    tenant_id = atlas_principal_tenant(reviewer)
    export = build_lab_audit_export(db, tenant_id, max_executions=MAX_LAB_AUDIT_EXPORT_EXECUTIONS)
    return Response(
        content=_canonical_json(export),
        media_type="application/json",
        headers={"Content-Disposition": f'attachment; filename="lab-audit-{export["manifest"]["payload_sha256"][:16]}.json"'},
    )


@router.post("/labs/drain")
def drain_lab_queue(
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Stop new lab claims and let currently leased sandboxes finish."""
    return set_lab_queue_mode_in_session(db, mode="draining", actor=reviewer)


@router.get("/labs/audit-packets")
def list_lab_audit_packets(
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    return list_lab_audit_packets_for_reviewer(db, reviewer)


@router.post("/labs/audit-packets", status_code=201)
def create_lab_audit_packet(
    body: LabAuditPacketUpload,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    return create_lab_audit_packet_record(db, body.archive, reviewer)


@router.get("/labs/audit-packets/{packet_id}/archive")
def download_lab_audit_packet_archive(
    packet_id: str,
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    row = get_lab_audit_packet_record(db, packet_id, tenant_id)
    return Response(content=row.archive_json, media_type="application/json", headers={
        "Content-Disposition": f'attachment; filename="verified-lab-audit-{row.payload_sha256[:16]}.json"',
    })


@router.post("/labs/audit-packets/{packet_id}/review")
def review_lab_audit_packet(
    packet_id: str,
    body: LabAuditPacketReview,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    return review_lab_audit_packet_record(db, packet_id, body.decision, body.rationale, reviewer)


@router.post("/labs/audit-packets/{packet_id}/dispositions/{source_execution_id}/link", status_code=201)
def link_lab_audit_packet_to_disposition(
    packet_id: str,
    source_execution_id: str,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    return link_lab_audit_packet_to_disposition_record(db, packet_id, source_execution_id, reviewer)


@router.post("/labs/resume")
def resume_lab_queue(
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Resume tenant-fair lab job claims after a controlled drain."""
    return set_lab_queue_mode_in_session(db, mode="serving", actor=reviewer)


@router.post("/labs/{execution_id}/replay", status_code=202)
def replay_uncertain_lab(
    execution_id: str,
    body: LabReplayRequest,
    reviewer: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    """Queue one audited replay after an operator acknowledges an unknown prior result."""
    return replay_uncertain_lab_record(db, execution_id, body.acknowledge_possible_duplicate, reviewer)
