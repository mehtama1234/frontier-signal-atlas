"""Authenticated, append-only intake for verified hardware evidence bundles."""
from __future__ import annotations

import hashlib
import json
import math
import stat
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    HardwareEvidenceBundleRecord,
    HardwareEvidenceCandidateLinkRecord,
    HardwareEvidenceReviewRecord,
    WatchlistObservationRecord,
    WatchlistSignal,
)
from ..db.session import session
from ..services.hardware_bundle_verifier import verify_bundle
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability

router = APIRouter(prefix="/atlas/hardware-evidence")

MAX_ARCHIVE_BYTES = 32 * 1024 * 1024
MAX_UNPACKED_BYTES = 128 * 1024 * 1024
MAX_FILES = 4096
MAX_FILE_BYTES = 32 * 1024 * 1024
TOP_LEVEL_FILES = {"manifest.json", "measurements.json", "artifact-index.json"}


def _extract_bundle(archive_path: Path, destination: Path) -> None:
    """Safely extract only regular bundle files under a bounded scratch dir."""
    try:
        with zipfile.ZipFile(archive_path, "r") as archive:
            infos = archive.infolist()
            if len(infos) > MAX_FILES:
                raise HTTPException(413, "Measurement bundle contains too many archive entries")
            seen: set[str] = set()
            total_bytes = 0
            for info in infos:
                relative = info.filename
                path = PurePosixPath(relative)
                if (
                    not relative
                    or path.is_absolute()
                    or "\\" in relative
                    or any(part in ("", ".", "..") for part in path.parts)
                    or (len(path.parts) > 1 and path.parts[0] != "raw")
                    or (len(path.parts) == 1 and path.parts[0] not in TOP_LEVEL_FILES and not info.is_dir())
                ):
                    raise HTTPException(422, f"Unsafe or unsupported archive path: {relative!r}")
                normalized = path.as_posix().rstrip("/")
                if normalized in seen:
                    raise HTTPException(422, f"Duplicate archive path: {relative!r}")
                seen.add(normalized)
                mode = info.external_attr >> 16
                if stat.S_ISLNK(mode):
                    raise HTTPException(422, f"Archive symlinks are not allowed: {relative!r}")
                if info.flag_bits & 0x1:
                    raise HTTPException(422, "Encrypted zip entries are not supported")
                if info.is_dir():
                    if normalized != "raw":
                        raise HTTPException(422, f"Unexpected directory in bundle: {relative!r}")
                    (destination / normalized).mkdir(exist_ok=True)
                    continue
                if info.file_size > MAX_FILE_BYTES:
                    raise HTTPException(413, f"Bundle file exceeds the per-file limit: {relative!r}")
                total_bytes += info.file_size
                if total_bytes > MAX_UNPACKED_BYTES:
                    raise HTTPException(413, "Uncompressed measurement bundle exceeds the size limit")
                target = destination.joinpath(*path.parts)
                target.parent.mkdir(parents=True, exist_ok=True)
                copied = 0
                with archive.open(info, "r") as source, target.open("xb") as sink:
                    while chunk := source.read(1024 * 1024):
                        copied += len(chunk)
                        if copied > MAX_FILE_BYTES or copied > info.file_size:
                            raise HTTPException(413, f"Zip entry expanded beyond its declared size: {relative!r}")
                        sink.write(chunk)
                if copied != info.file_size:
                    raise HTTPException(422, f"Zip entry size does not match its header: {relative!r}")
    except zipfile.BadZipFile as exc:
        raise HTTPException(422, "Request body is not a valid zip archive") from exc


async def _write_bounded_request(request: Request, archive_path: Path) -> int:
    content_type = request.headers.get("content-type", "").split(";", 1)[0].strip().lower()
    if content_type not in {"application/zip", "application/x-zip-compressed"}:
        raise HTTPException(415, "Upload the bundle as application/zip")
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_ARCHIVE_BYTES:
                raise HTTPException(413, "Compressed measurement bundle exceeds the size limit")
        except ValueError as exc:
            raise HTTPException(400, "Invalid Content-Length") from exc
    total = 0
    with archive_path.open("xb") as target:
        async for chunk in request.stream():
            total += len(chunk)
            if total > MAX_ARCHIVE_BYTES:
                raise HTTPException(413, "Compressed measurement bundle exceeds the size limit")
            target.write(chunk)
    if total == 0:
        raise HTTPException(400, "Measurement bundle upload is empty")
    return total


def _report_digest(report: dict) -> tuple[str, bytes]:
    rendered = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(rendered).hexdigest(), rendered


def _bundle_response(row: HardwareEvidenceBundleRecord, db) -> dict:
    report_bytes = json.dumps(
        row.verification_report_json, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    if hashlib.sha256(report_bytes).hexdigest() != row.verification_report_sha256:
        raise HTTPException(500, "Stored hardware verification report digest mismatch")
    if row.verification_report_json.get("bundle_sha256") != row.bundle_sha256:
        raise HTTPException(500, "Stored hardware bundle digest mismatch")
    if row.verification_report_json.get("evidence_claim") != row.evidence_class:
        raise HTTPException(500, "Stored hardware evidence class mismatch")
    reviews = db.scalars(
        select(HardwareEvidenceReviewRecord)
        .where(HardwareEvidenceReviewRecord.bundle_id == row.id)
        .order_by(HardwareEvidenceReviewRecord.created_at, HardwareEvidenceReviewRecord.id)
    ).all()
    return {
        "id": row.id,
        "bundle_sha256": row.bundle_sha256,
        "archive_sha256": row.archive_sha256,
        "verification_report_sha256": row.verification_report_sha256,
        "verification_report": row.verification_report_json,
        "evidence_class": row.evidence_class,
        "host_attestation": row.host_attestation,
        "uploaded_by": row.uploaded_by,
        "review_status": reviews[-1].decision if reviews else "awaiting_review",
        "reviews": [
            {
                "id": review.id,
                "bundle_sha256": review.bundle_sha256,
                "verification_report_sha256": review.verification_report_sha256,
                "decision": review.decision,
                "reviewer": review.reviewer,
                "rationale": review.rationale,
                "created_at": review.created_at.isoformat() if review.created_at else None,
            }
            for review in reviews
        ],
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


def _reverify_stored_archive(row: HardwareEvidenceBundleRecord) -> dict:
    """Recheck stored bytes before deriving a candidate from their metrics."""
    if hashlib.sha256(row.archive_bytes).hexdigest() != row.archive_sha256:
        raise HTTPException(500, "Stored hardware bundle archive digest mismatch")
    with tempfile.TemporaryDirectory(prefix="atlas-hardware-candidate-") as temporary:
        scratch = Path(temporary)
        archive_path = scratch / "bundle.zip"
        archive_path.write_bytes(row.archive_bytes)
        bundle_dir = scratch / "bundle"
        bundle_dir.mkdir()
        _extract_bundle(archive_path, bundle_dir)
        report = verify_bundle(bundle_dir)
        report_sha256, _ = _report_digest(report)
        if (
            report.get("verification_status") != "integrity_valid"
            or report.get("bundle_sha256") != row.bundle_sha256
            or report_sha256 != row.verification_report_sha256
        ):
            raise HTTPException(500, "Stored hardware evidence no longer matches its verified digests")
        try:
            return json.loads((bundle_dir / "measurements.json").read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise HTTPException(500, "Stored measurement data cannot be read") from exc


@router.post("")
async def intake_bundle(
    request: Request,
    reviewer: str = Depends(require_atlas_capability("evidence.submit")),
    db=Depends(session),
):
    """Verify and durably retain a zip bundle; never promotes a claim."""
    with tempfile.TemporaryDirectory(prefix="atlas-hardware-intake-") as temporary:
        scratch = Path(temporary)
        archive_path = scratch / "bundle.zip"
        await _write_bounded_request(request, archive_path)
        bundle_dir = scratch / "bundle"
        bundle_dir.mkdir()
        _extract_bundle(archive_path, bundle_dir)
        report = verify_bundle(bundle_dir)
        if report["verification_status"] != "integrity_valid":
            raise HTTPException(422, detail={"message": "Measurement bundle failed integrity verification", "report": report})
        report_sha256, _report_bytes = _report_digest(report)
        bundle_sha256 = report["bundle_sha256"]
        tenant_id = atlas_principal_tenant(reviewer)
        existing = db.scalar(
            select(HardwareEvidenceBundleRecord).where(
                HardwareEvidenceBundleRecord.bundle_sha256 == bundle_sha256,
                HardwareEvidenceBundleRecord.tenant_id == tenant_id,
            )
        )
        if existing:
            response = _bundle_response(existing, db)
            response["idempotent_replay"] = True
            response["claims_allowed"] = False
            return response
        manifest = json.loads((bundle_dir / "manifest.json").read_text(encoding="utf-8"))
        archive_bytes = archive_path.read_bytes()
        row = HardwareEvidenceBundleRecord(
            id=f"hw-evidence-{uuid4().hex[:16]}",
            tenant_id=tenant_id,
            bundle_sha256=bundle_sha256,
            archive_sha256=hashlib.sha256(archive_bytes).hexdigest(),
            verification_report_sha256=report_sha256,
            verification_report_json=report,
            evidence_class=report["evidence_claim"],
            host_attestation=manifest.get("host_attestation", "unknown"),
            uploaded_by=reviewer,
            archive_bytes=archive_bytes,
            created_at=datetime.now(timezone.utc),
        )
        db.add(row)
        idempotent_replay = False
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            existing = db.scalar(
                select(HardwareEvidenceBundleRecord).where(
                    HardwareEvidenceBundleRecord.bundle_sha256 == bundle_sha256,
                    HardwareEvidenceBundleRecord.tenant_id == tenant_id,
                )
            )
            if existing is None:
                raise
            row = existing
            idempotent_replay = True
        db.refresh(row)
        response = _bundle_response(row, db)
        response["idempotent_replay"] = idempotent_replay
        response["claims_allowed"] = False
        return response


@router.get("")
def list_bundles(reviewer: str = Depends(require_atlas_capability("evidence.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rows = db.scalars(
        select(HardwareEvidenceBundleRecord).where(HardwareEvidenceBundleRecord.tenant_id == tenant_id).order_by(
            HardwareEvidenceBundleRecord.created_at.desc(), HardwareEvidenceBundleRecord.id
        ).limit(100)
    ).all()
    return [_bundle_response(row, db) for row in rows]


@router.get("/{bundle_id}")
def get_bundle(bundle_id: str, reviewer: str = Depends(require_atlas_capability("evidence.read")), db=Depends(session)):
    row = db.scalar(select(HardwareEvidenceBundleRecord).where(
        HardwareEvidenceBundleRecord.id == bundle_id,
        HardwareEvidenceBundleRecord.tenant_id == atlas_principal_tenant(reviewer),
    ))
    if row is None:
        raise HTTPException(404, "Unknown hardware evidence bundle")
    return _bundle_response(row, db)


@router.get("/{bundle_id}/archive")
def download_bundle(bundle_id: str, reviewer: str = Depends(require_atlas_capability("evidence.read")), db=Depends(session)):
    row = db.scalar(select(HardwareEvidenceBundleRecord).where(
        HardwareEvidenceBundleRecord.id == bundle_id,
        HardwareEvidenceBundleRecord.tenant_id == atlas_principal_tenant(reviewer),
    ))
    if row is None:
        raise HTTPException(404, "Unknown hardware evidence bundle")
    if hashlib.sha256(row.archive_bytes).hexdigest() != row.archive_sha256:
        raise HTTPException(500, "Stored hardware bundle archive digest mismatch")
    return Response(
        content=row.archive_bytes,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{row.archive_sha256}.zip"'},
    )


class HardwareEvidenceReviewInput(BaseModel):
    bundle_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    verification_report_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    decision: Literal["accept", "revise", "reject"]
    rationale: str = Field(min_length=1, max_length=4000)


class HardwareEvidenceCandidateInput(BaseModel):
    signal_id: str = Field(min_length=1, max_length=200)
    proposed_status: Literal["watching", "confirmed", "falsified", "inconclusive"]
    condition: Literal["baseline", "speculative"]
    metric: Literal[
        "mean_elapsed_s", "quality_passes", "quality_failures", "successes", "failures", "attempts"
    ]
    rationale: str = Field(min_length=1, max_length=2000)
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=200)


def _hardware_candidate_response(observation, link, bundle, review, *, idempotent_replay: bool) -> dict:
    return {
        "id": observation.id,
        "signal_id": observation.signal_id,
        "proposed_status": observation.proposed_status,
        "observed_value": observation.observed_value,
        "unit": observation.unit,
        "review_status": observation.review_status,
        "canonical_status_changed": False,
        "idempotent_replay": idempotent_replay,
        "hardware_evidence_link": {
            "bundle_id": link.bundle_id,
            "bundle_sha256": link.bundle_sha256,
            "verification_report_sha256": link.verification_report_sha256,
            "review_id": link.review_id,
            "reviewer_id": review.reviewer,
            "decision": review.decision,
            "evidence_class": link.evidence_class,
        },
    }


@router.post("/{bundle_id}/reviews")
def review_bundle(
    bundle_id: str,
    body: HardwareEvidenceReviewInput,
    reviewer: str = Depends(require_atlas_capability("evidence.review")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    row = db.scalar(select(HardwareEvidenceBundleRecord).where(
        HardwareEvidenceBundleRecord.id == bundle_id, HardwareEvidenceBundleRecord.tenant_id == tenant_id,
    ))
    if row is None:
        raise HTTPException(404, "Unknown hardware evidence bundle")
    if body.bundle_sha256 != row.bundle_sha256 or body.verification_report_sha256 != row.verification_report_sha256:
        raise HTTPException(409, "Review must bind to the exact stored bundle and verification report digests")
    if reviewer == row.uploaded_by:
        raise HTTPException(409, "The uploading reviewer cannot independently review the same evidence bundle")
    review = HardwareEvidenceReviewRecord(
        id=f"hw-review-{uuid4().hex[:16]}",
        tenant_id=tenant_id,
        bundle_id=row.id,
        bundle_sha256=row.bundle_sha256,
        verification_report_sha256=row.verification_report_sha256,
        decision=body.decision,
        reviewer=reviewer,
        rationale=body.rationale.strip(),
        created_at=datetime.now(timezone.utc),
    )
    if not review.rationale:
        raise HTTPException(422, "Review rationale must contain non-whitespace text")
    db.add(review)
    db.commit()
    db.refresh(review)
    return {
        "id": review.id,
        "bundle_id": row.id,
        "bundle_sha256": review.bundle_sha256,
        "verification_report_sha256": review.verification_report_sha256,
        "decision": review.decision,
        "reviewer": review.reviewer,
        "rationale": review.rationale,
        "claims_allowed": False,
        "watchlist_status_changed": False,
        "created_at": review.created_at.isoformat() if review.created_at else None,
    }


@router.post("/{bundle_id}/watchlist-candidates")
def create_watchlist_candidate(
    bundle_id: str,
    body: HardwareEvidenceCandidateInput,
    reviewer: str = Depends(require_atlas_capability("candidate.author")),
    db=Depends(session),
):
    """Create an unpromoted candidate from a reviewed bundle summary metric."""
    tenant_id = atlas_principal_tenant(reviewer)
    bundle = db.scalar(select(HardwareEvidenceBundleRecord).where(
        HardwareEvidenceBundleRecord.id == bundle_id, HardwareEvidenceBundleRecord.tenant_id == tenant_id,
    ))
    if bundle is None:
        raise HTTPException(404, "Unknown hardware evidence bundle")
    signal = db.get(WatchlistSignal, body.signal_id)
    if signal is None:
        raise HTTPException(404, "Unknown watchlist signal")
    review = db.scalar(
        select(HardwareEvidenceReviewRecord)
        .where(HardwareEvidenceReviewRecord.bundle_id == bundle_id, HardwareEvidenceReviewRecord.tenant_id == tenant_id)
        .order_by(HardwareEvidenceReviewRecord.created_at.desc(), HardwareEvidenceReviewRecord.id.desc())
        .limit(1)
    )
    if review is None or review.decision != "accept":
        raise HTTPException(409, "The latest independent measurement review must accept this bundle first")
    if review.bundle_sha256 != bundle.bundle_sha256 or review.verification_report_sha256 != bundle.verification_report_sha256:
        raise HTTPException(409, "The accepted review no longer matches the stored bundle and report digests")
    measurements = _reverify_stored_archive(bundle)
    condition_summary = (measurements.get("summary") or {}).get(body.condition)
    if not isinstance(condition_summary, dict):
        raise HTTPException(422, f"Measurement summary has no {body.condition} condition")
    value = condition_summary.get(body.metric)
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise HTTPException(422, f"Measurement summary has no finite {body.metric} value for {body.condition}")
    unit = "seconds" if body.metric == "mean_elapsed_s" else "count"
    evidence = (
        f"Reviewed measurement bundle {bundle.id}: {body.condition}.{body.metric}={value} {unit}; "
        f"bundle_sha256={bundle.bundle_sha256}; "
        f"verification_report_sha256={bundle.verification_report_sha256}; "
        f"evidence_class={bundle.evidence_class}."
    )
    observation = WatchlistObservationRecord(
        id=f"obs-{uuid4().hex}",
        tenant_id=tenant_id,
        signal_id=signal.id,
        proposed_status=body.proposed_status,
        observed_value=float(value),
        unit=unit,
        evidence=evidence,
        evaluator=reviewer,
        source_url=None,
        notes=body.rationale.strip(),
        review_status="candidate_unverified",
        evidence_class=bundle.evidence_class,
    )
    if not observation.notes:
        raise HTTPException(422, "Candidate rationale must contain non-whitespace text")
    request_material = {
        "bundle_id": bundle.id,
        "signal_id": body.signal_id,
        "proposed_status": body.proposed_status,
        "condition": body.condition,
        "metric": body.metric,
        "rationale": observation.notes,
        "reviewer": reviewer,
    }
    request_sha256 = hashlib.sha256(
        json.dumps(request_material, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    supplied_key = body.idempotency_key.strip() if body.idempotency_key else None
    if body.idempotency_key is not None and not supplied_key:
        raise HTTPException(422, "idempotency_key must contain a non-whitespace character")
    request_key = hashlib.sha256(
        f"{bundle.id}\0{reviewer}\0{supplied_key or request_sha256}".encode("utf-8")
    ).hexdigest()
    existing_link = db.scalar(
        select(HardwareEvidenceCandidateLinkRecord).where(
            HardwareEvidenceCandidateLinkRecord.request_key == request_key,
            HardwareEvidenceCandidateLinkRecord.tenant_id == tenant_id,
        )
    )
    if existing_link is not None:
        if existing_link.request_sha256 != request_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different candidate")
        existing_observation = db.get(WatchlistObservationRecord, existing_link.observation_id)
        existing_bundle = db.get(HardwareEvidenceBundleRecord, existing_link.bundle_id)
        existing_review = db.get(HardwareEvidenceReviewRecord, existing_link.review_id)
        if not all((existing_observation, existing_bundle, existing_review)):
            raise HTTPException(500, "Stored hardware candidate provenance is incomplete")
        return _hardware_candidate_response(
            existing_observation, existing_link, existing_bundle, existing_review,
            idempotent_replay=True,
        )
    db.add(observation)
    candidate_link = HardwareEvidenceCandidateLinkRecord(
        observation_id=observation.id,
        tenant_id=tenant_id,
        bundle_id=bundle.id,
        review_id=review.id,
        bundle_sha256=bundle.bundle_sha256,
        verification_report_sha256=bundle.verification_report_sha256,
        evidence_class=bundle.evidence_class,
        linked_by=reviewer,
        request_key=request_key,
        request_sha256=request_sha256,
        created_at=datetime.now(timezone.utc),
    )
    db.add(candidate_link)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_link = db.scalar(
            select(HardwareEvidenceCandidateLinkRecord).where(
                HardwareEvidenceCandidateLinkRecord.request_key == request_key,
                HardwareEvidenceCandidateLinkRecord.tenant_id == tenant_id,
            )
        )
        if existing_link is None or existing_link.request_sha256 != request_sha256:
            raise HTTPException(409, "Concurrent hardware candidate idempotency conflict")
        existing_observation = db.get(WatchlistObservationRecord, existing_link.observation_id)
        existing_bundle = db.get(HardwareEvidenceBundleRecord, existing_link.bundle_id)
        existing_review = db.get(HardwareEvidenceReviewRecord, existing_link.review_id)
        if not all((existing_observation, existing_bundle, existing_review)):
            raise HTTPException(500, "Stored hardware candidate provenance is incomplete")
        return _hardware_candidate_response(
            existing_observation, existing_link, existing_bundle, existing_review,
            idempotent_replay=True,
        )
    db.refresh(observation)
    return _hardware_candidate_response(
        observation, candidate_link, bundle, review, idempotent_replay=False,
    )
