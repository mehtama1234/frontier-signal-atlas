import hashlib
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, Body, Depends, Header, HTTPException
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from pydantic import BaseModel, Field
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    ClaimAudit,
    LabDefinition,
    MeaningReviewRecord,
    PaperFinding,
    PublicationOutboxEvent,
    PublicationOutboxRecord,
    RepoSource,
    ThemeRecord,
    WatchlistObservationRecord,
    WatchlistSignal,
    WatchlistStatusReviewRecord,
)
from ..db.session import ROOT, session
from ..schemas.atlas import (
    GitHubChecksVerifiedEvent,
    MeaningReviewInput,
    PublicationChecksReportedEvent,
    PublicationOutboxEventInput,
    PublicationReportedEvent,
    Update,
    WatchlistEvaluate,
)
from ..services.atlas_service import record
from ..services.github_checks import GitHubChecksUnavailable, fetch_verified_pull_request_checks, repository_from_origin
from ..services.identity import Principal, require_principal

router = APIRouter(prefix="/atlas")


def _watchlist_principal(authorization: str | None, scope: str, roles: tuple[str, ...]) -> Principal:
    return require_principal(authorization, scope, allowed_roles=roles)


def _contract_schema() -> dict:
    path = Path(__file__).resolve().parents[4] / "contracts/platform/v1/schema.json"
    return json.loads(path.read_text(encoding="utf-8"))


def _file_revision(path: Path, contents: bytes, repo_root: Path) -> tuple[str, str]:
    """Identify the commit containing these exact bytes, or pin a dirty worktree snapshot."""
    try:
        relative = path.resolve().relative_to(repo_root.resolve()).as_posix()
        dirty = subprocess.run(
            ["git", "status", "--porcelain", "--untracked-files=all", "--", relative],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip()
        digest = hashlib.sha256(contents).hexdigest()
        if dirty:
            return f"worktree:{digest}", "worktree"
        commit = subprocess.run(
            ["git", "log", "-1", "--format=%H", "--", relative],
            cwd=repo_root,
            check=True,
            capture_output=True,
            text=True,
            timeout=2,
        ).stdout.strip().lower()
        if len(commit) not in {40, 64} or any(char not in "0123456789abcdef" for char in commit):
            return "unknown", "unknown"
        committed = subprocess.run(
            ["git", "show", f"{commit}:{relative}"],
            cwd=repo_root,
            check=True,
            capture_output=True,
            timeout=2,
        ).stdout
        if hashlib.sha256(committed).hexdigest() != digest:
            return f"worktree:{digest}", "worktree"
        return commit, "git_commit"
    except (OSError, ValueError, subprocess.SubprocessError):
        return "unknown", "unknown"


@router.get("/contracts/evidence-bundles/{theme_id}")
def evidence_bundle(theme_id: str, db=Depends(session)):
    """Export a source-pinned Atlas packet through the shared read-only contract."""
    theme = db.get(ThemeRecord, theme_id)
    if not theme:
        raise HTTPException(404, "Unknown theme")
    source_path = (ROOT / theme.repo_id / "mml" / f"{theme.slug}.json").resolve()
    if not source_path.is_relative_to(ROOT.resolve()):
        raise HTTPException(409, "MML source path escapes the configured repository root")
    try:
        source_bytes = source_path.read_bytes()
    except OSError as exc:
        raise HTTPException(409, "Pinned MML source is unavailable; refusing to export unpinned evidence") from exc
    try:
        source = json.loads(source_bytes)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(409, "Pinned MML source is not valid JSON") from exc

    source_sha256 = hashlib.sha256(source_bytes).hexdigest()
    source_revision, source_revision_kind = _file_revision(source_path, source_bytes, source_path.parent.parent)
    producer_path = Path(__file__).resolve()
    producer_revision, _ = _file_revision(producer_path, producer_path.read_bytes(), producer_path.parents[4])
    source_id = "source:" + hashlib.sha256(str(source_path).encode()).hexdigest()[:24]
    claim_text = str(source.get("layer_1_plain_answer") or source.get("title") or "").strip()
    disproof = str(source.get("why_ladder", {}).get("disproof_test") or "").strip()
    limit = source.get("why_ladder", {}).get("fundamental_limit") or theme.fundamental_limit
    valid_limits = {"information", "waiting_or_movement", "feedback_or_delay", "sample_support", "boundary_constraint", "incentive_or_proxy_gap"}
    if not claim_text or not disproof or limit not in valid_limits:
        raise HTTPException(409, "MML packet lacks a claim, valid fundamental limit, or concrete disproof test")

    reviewed_packet = dict(theme.mml_json or {})
    reviewed_packet.pop("review_status", None)
    reviewed_packet.pop("claims_allowed", None)
    source_matches_reviewed_packet = bool(theme.mml_json) and source == reviewed_packet
    accepted_review = db.scalar(
        select(MeaningReviewRecord)
        .where(MeaningReviewRecord.theme_id == theme.id, MeaningReviewRecord.decision == "accept", MeaningReviewRecord.claims_allowed.is_(True), MeaningReviewRecord.owner_tenant_id.is_not(None), MeaningReviewRecord.created_by_subject.is_not(None))
        .order_by(MeaningReviewRecord.created_at.desc())
    )
    reviewed = (
        source_matches_reviewed_packet
        and accepted_review is not None
        and theme.mml_json.get("claims_allowed") is True
    )
    now = datetime.now(timezone.utc).isoformat()
    repo_source = db.get(RepoSource, theme.repo_id)
    if repo_source is None:
        raise HTTPException(409, "Source repository metadata is unavailable")
    repository = repo_source.repo_url
    bundle = {
        "contract_type": "EvidenceBundle", "contract_version": "1.0.0",
        "id": "evidence:" + hashlib.sha256((theme.id + source_sha256).encode()).hexdigest()[:32],
        "created_at": now,
        "producer": {"system": "atlas", "version": "1.0.0", "repository": "https://github.com/mehtama1234/frontier-signal-atlas", "revision": producer_revision},
        "sources": [{
            "source_id": source_id, "repository": repository, "revision": source_revision, "revision_kind": source_revision_kind,
            "source_ref": f"{theme.repo_id}/mml/{theme.slug}.json", "sha256": source_sha256,
            "inspection_scope": "complete_source_read", "access_class": "public", "location": None, "observed_at": now,
        }],
        "claims": [{
            "claim_id": "claim:" + hashlib.sha256(theme.id.encode()).hexdigest()[:24],
            "text": claim_text, "support_source_ids": [source_id], "counter_source_ids": [],
            "fundamental_limits": [limit], "disproof_test": disproof,
            "review_status": "accepted" if reviewed else "draft_awaiting_meaning_review",
            "claims_allowed": bool(reviewed),
            "review_ref": accepted_review.id if reviewed else None,
        }],
    }
    try:
        Draft202012Validator(_contract_schema(), format_checker=FormatChecker()).validate(bundle)
    except ValidationError as exc:
        raise HTTPException(409, f"Atlas packet does not satisfy shared EvidenceBundle contract: {exc.message}") from exc
    return bundle


@router.get("/overview")
def overview(db=Depends(session)):
    models = dict(
        repos=RepoSource,
        themes=ThemeRecord,
        papers=PaperFinding,
        claims=ClaimAudit,
        labs=LabDefinition,
        watchlist=WatchlistSignal,
    )
    counts = {
        k + "_count": db.scalar(select(func.count()).select_from(m))
        for k, m in models.items()
    }
    dist = db.execute(
        select(ThemeRecord.fundamental_limit, func.count())
        .where(ThemeRecord.fundamental_limit.is_not(None))
        .group_by(ThemeRecord.fundamental_limit)
    )
    return {**counts, "limit_distribution": dict(dist.all())}


@router.get("/themes")
def themes(
    limit: str | None = None,
    repo_id: str | None = None,
    q: str | None = None,
    db=Depends(session),
):
    query = select(ThemeRecord).order_by(ThemeRecord.id)
    if limit:
        query = query.where(ThemeRecord.fundamental_limit == limit)
    if repo_id:
        query = query.where(ThemeRecord.repo_id == repo_id)
    if q:
        query = query.where(ThemeRecord.title.icontains(q, autoescape=True))
    return [record(x, ("mml_json", "deep_survey_md")) for x in db.scalars(query)]


@router.get("/themes/{id}")
def theme(id: str, db=Depends(session)):
    t = db.get(ThemeRecord, id)
    if not t:
        raise HTTPException(404, "Unknown theme")
    labs = db.scalars(
        select(LabDefinition).where(
            LabDefinition.repo_id == t.repo_id,
            LabDefinition.topic.in_([t.title, t.slug]),
        )
    )
    return {**record(t), "labs": [record(x, ("file_path",)) for x in labs]}


@router.get("/papers")
def papers(
    limit: str | None = None,
    lens: str | None = None,
    repo_id: str | None = None,
    db=Depends(session),
):
    query = select(PaperFinding).order_by(PaperFinding.id)
    for col, value in [
        (PaperFinding.fundamental_limit, limit),
        (PaperFinding.lens, lens),
        (PaperFinding.repo_id, repo_id),
    ]:
        if value:
            query = query.where(col == value)
    return [record(x) for x in db.scalars(query)]


@router.get("/claims")
def claims(db=Depends(session)):
    return [record(x) for x in db.scalars(select(ClaimAudit).order_by(ClaimAudit.id))]


@router.get("/watchlist")
def watchlist(db=Depends(session)):
    return [
        record(x)
        for x in db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
    ]


@router.patch("/watchlist/{id}")
def update(
    id: str,
    body: Update,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _watchlist_principal(authorization, "watchlist:review", ("reviewer",))
    signal = db.get(WatchlistSignal, id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    previous_status = signal.status
    if previous_status == body.status:
        return record(signal)
    review = WatchlistStatusReviewRecord(
        id=f"status-{uuid4().hex}",
        signal_id=signal.id,
        previous_status=previous_status,
        proposed_status=body.status,
        rationale=body.rationale,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
    )
    signal.status = body.status
    db.add(review)
    db.commit()
    return record(signal)


@router.get("/watchlist/{id}/status-history")
def list_watchlist_status_history(
    id: str,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    _watchlist_principal(authorization, "watchlist:review", ("reviewer",))
    if not db.get(WatchlistSignal, id):
        raise HTTPException(404, "Unknown signal")
    rows = db.scalars(
        select(WatchlistStatusReviewRecord)
        .where(WatchlistStatusReviewRecord.signal_id == id)
        .order_by(WatchlistStatusReviewRecord.created_at, WatchlistStatusReviewRecord.id)
    )
    return [
        {
            "id": row.id,
            "signal_id": row.signal_id,
            "previous_status": row.previous_status,
            "status": row.proposed_status,
            "rationale": row.rationale,
            "reviewer_subject": row.created_by_subject,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


def _serialize_watchlist_observation(row: WatchlistObservationRecord) -> dict:
    return {
        "id": row.id,
        "signal_id": row.signal_id,
        "proposed_status": row.proposed_status,
        "observed_value": row.observed_value,
        "unit": row.unit,
        "observed_metric": f"{row.observed_value:g} {row.unit}",
        "evidence": row.evidence,
        "evaluator": row.evaluator,
        "source_url": row.source_url,
        "notes": row.notes,
        "review_status": row.review_status,
        "evidence_class": row.evidence_class,
        "created_by_subject": row.created_by_subject,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


@router.get("/watchlist/{id}/observations")
def list_watchlist_observations(
    id: str,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _watchlist_principal(authorization, "watchlist:read", ("operator", "reviewer"))
    if not db.get(WatchlistSignal, id):
        raise HTTPException(404, "Unknown signal")
    query = (
        select(WatchlistObservationRecord)
        .where(
            WatchlistObservationRecord.signal_id == id,
            WatchlistObservationRecord.owner_tenant_id == principal.tenant_id,
        )
        .order_by(WatchlistObservationRecord.created_at.desc(), WatchlistObservationRecord.id.desc())
    )
    return [_serialize_watchlist_observation(row) for row in db.scalars(query)]


@router.get("/watchlist/observations")
def list_recent_watchlist_observations(
    signal_id: str | None = None,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _watchlist_principal(authorization, "watchlist:read", ("operator", "reviewer"))
    query = select(WatchlistObservationRecord).where(
        WatchlistObservationRecord.owner_tenant_id == principal.tenant_id
    )
    if signal_id is not None:
        if not db.get(WatchlistSignal, signal_id):
            raise HTTPException(404, "Unknown signal")
        query = query.where(WatchlistObservationRecord.signal_id == signal_id)
    query = query.order_by(WatchlistObservationRecord.created_at.desc(), WatchlistObservationRecord.id.desc()).limit(100)
    return [_serialize_watchlist_observation(row) for row in db.scalars(query)]


@router.post("/watchlist/evaluate")
def evaluate_watchlist(
    body: WatchlistEvaluate,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _watchlist_principal(authorization, "watchlist:observe", ("operator",))
    signal = db.get(WatchlistSignal, body.signal_id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    previous_status = signal.status
    observation = WatchlistObservationRecord(
        id=f"obs-{uuid4().hex}",
        signal_id=signal.id,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
        proposed_status=body.status,
        observed_value=body.observed_value,
        unit=body.unit,
        evidence=body.evidence,
        evaluator=principal.subject,
        source_url=str(body.source_url),
        notes=body.notes,
        review_status="candidate_unverified",
        evidence_class="operator_supplied",
    )
    db.add(observation)
    db.commit()
    db.refresh(observation)
    return {
        **record(signal),
        "evaluation": {
            **_serialize_watchlist_observation(observation),
            "previous_status": previous_status,
        },
    }


_DECISION_META = {
    "accept": ("accepted_after_meaning_review", "strong", 45),
    "revise": ("needs_revision", "partial", 14),
    "reject": ("rejected", "misconception", 3),
}


def _serialize_review(row: MeaningReviewRecord) -> dict:
    data = record(row, omit=("review_ledger_entry_json",))
    data["created_at"] = row.created_at.isoformat() if row.created_at else None
    data["review_ledger_entry"] = row.review_ledger_entry_json
    return data


@router.get("/reviews")
def list_reviews(theme_id: str | None = None, authorization: str | None = Header(default=None), db=Depends(session)):
    _watchlist_principal(authorization, "atlas:meaning-review:read", ("atlas_curator",))
    query = select(MeaningReviewRecord).where(MeaningReviewRecord.owner_tenant_id.is_not(None), MeaningReviewRecord.created_by_subject.is_not(None)).order_by(MeaningReviewRecord.created_at.desc())
    if theme_id:
        query = query.where(MeaningReviewRecord.theme_id == theme_id)
    return [_serialize_review(x) for x in db.scalars(query)]


@router.post("/reviews")
def create_review(body: MeaningReviewInput, authorization: str | None = Header(default=None), db=Depends(session)):
    principal = _watchlist_principal(authorization, "atlas:meaning-review:record", ("atlas_curator",))
    theme = db.get(ThemeRecord, body.theme_id)
    if not theme:
        raise HTTPException(404, "Unknown theme")

    review_status, self_grade, revisit_days = _DECISION_META[body.decision]
    claims_allowed = body.decision == "accept"
    now = datetime.now(timezone.utc)
    revisit = now + timedelta(days=revisit_days)

    review_ledger_entry = {
        "packet_id": f"trend:{theme.slug}" if theme.slug else theme.id,
        "decision": body.decision,
        "self_grade": self_grade,
        "reviewer_note": body.rationale.strip(),
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "next_revisit_utc": revisit.strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    updated_mml = dict(theme.mml_json or {})
    updated_mml["review_status"] = review_status
    updated_mml["claims_allowed"] = claims_allowed
    theme.mml_json = updated_mml

    review = MeaningReviewRecord(
        id=f"rev-{uuid4().hex[:12]}",
        theme_id=theme.id,
        decision=body.decision,
        reviewer=principal.subject,
        rationale=body.rationale,
        disproof_verified=body.disproof_verified,
        review_status=review_status,
        claims_allowed=claims_allowed,
        review_ledger_entry_json=review_ledger_entry,
        owner_tenant_id=principal.tenant_id,
        created_by_subject=principal.subject,
        created_at=now,
    )
    db.add(review)
    db.commit()
    db.refresh(review)
    return _serialize_review(review)


_LEDGER_POLICY = {
    "revisit_days": {
        "strong": 45,
        "partial": 14,
        "misconception": 3,
    },
    "promotion_rule": "Only an explicit human 'accept' entry sets claims_allowed=true on a packet.",
}

_VALID_DECISIONS = {"accept", "revise", "reject"}
_VALID_GRADES = {"strong", "partial", "misconception"}
_PUBLICATION_VALIDATORS = {
    "scripts/review_ledger.py validate",
    "scripts/trend_gate.py validate-all",
    "scripts/signal_cli.py validate",
    "scripts/bet_gate.py validate-all",
    "scripts/build_site.py",
    "scripts/validate_site.py",
}


class ExportLedgerRequest(BaseModel):
    output_path: str | None = None
    write_disk: bool = False


class LedgerProposalRequest(BaseModel):
    idempotency_key: str | None = Field(default=None, min_length=1, max_length=200)


def _validate_ledger_payload(payload: dict) -> list[str]:
    errors: list[str] = []
    if not isinstance(payload.get("entries"), list):
        errors.append("entries must be a list")
        return errors
    for i, e in enumerate(payload["entries"]):
        if e.get("decision") not in _VALID_DECISIONS:
            errors.append(f"entries[{i}].decision invalid: {e.get('decision')}")
        if e.get("self_grade") not in _VALID_GRADES:
            errors.append(f"entries[{i}].self_grade invalid: {e.get('self_grade')}")
        for req in ["packet_id", "reviewer_note", "timestamp_utc", "next_revisit_utc"]:
            if not str(e.get(req, "")).strip():
                errors.append(f"entries[{i}].{req} required")
    return errors


def _canonical_json(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _review_ledger_snapshot(db):
    rows = db.scalars(
        select(MeaningReviewRecord).where(MeaningReviewRecord.owner_tenant_id.is_not(None), MeaningReviewRecord.created_by_subject.is_not(None)).order_by(MeaningReviewRecord.created_at.asc(), MeaningReviewRecord.id.asc())
    ).all()
    entries = []
    for row in rows:
        if row.review_ledger_entry_json:
            entries.append(dict(row.review_ledger_entry_json))
        else:
            _, self_grade, revisit_days = _DECISION_META[row.decision]
            created = row.created_at or datetime.now(timezone.utc)
            revisit = created + timedelta(days=revisit_days)
            entries.append({
                "packet_id": row.theme_id,
                "decision": row.decision,
                "self_grade": self_grade,
                "reviewer_note": row.rationale.strip() or f"Reviewed by {row.reviewer.strip() or 'reviewer'}",
                "timestamp_utc": created.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "next_revisit_utc": revisit.strftime("%Y-%m-%dT%H:%M:%SZ"),
            })
    return {"version": "1.0", "policy": _LEDGER_POLICY, "entries": entries}, rows


def _current_atlas_revision() -> str:
    repo_root = Path(__file__).resolve().parents[4]
    try:
        revision = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=repo_root, capture_output=True,
            check=True, text=True, timeout=3,
        ).stdout.strip()
    except (OSError, subprocess.SubprocessError) as exc:
        raise HTTPException(409, "Cannot create a publication proposal without a known Git base revision") from exc
    if len(revision) not in {40, 64} or any(char not in "0123456789abcdef" for char in revision):
        raise HTTPException(409, "Git returned an invalid base revision")
    return revision


def _serialize_publication_proposal(row: PublicationOutboxRecord) -> dict:
    payload_sha256 = hashlib.sha256(_canonical_json(row.payload_json).encode("utf-8")).hexdigest()
    snapshot = {"base_revision": row.base_revision, "review_ids": row.review_ids, "payload": row.payload_json}
    snapshot_sha256 = hashlib.sha256(_canonical_json(snapshot).encode("utf-8")).hexdigest()
    created_at = row.created_at
    if created_at and created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    record = {
        "id": row.id,
        "request_key": row.request_key,
        "snapshot_sha256": row.snapshot_sha256,
        "payload_sha256": row.payload_sha256,
        "base_revision": row.base_revision,
        "review_ids": row.review_ids,
        "payload": row.payload_json,
        "status": row.status,
        "created_at": created_at.isoformat() if created_at else None,
    }
    record_sha256 = hashlib.sha256(_canonical_json(record).encode("utf-8")).hexdigest()
    if (
        payload_sha256 != row.payload_sha256
        or snapshot_sha256 != row.snapshot_sha256
        or record_sha256 != row.record_sha256
    ):
        raise HTTPException(500, f"Publication proposal integrity check failed for {row.id}")
    return {
        "id": row.id,
        "request_key": row.request_key,
        "snapshot_sha256": row.snapshot_sha256,
        "payload_sha256": row.payload_sha256,
        "record_sha256": row.record_sha256,
        "base_revision": row.base_revision,
        "source_review_ids": row.review_ids,
        "status": row.status,
        "created_at": created_at.isoformat() if created_at else None,
        "payload": row.payload_json,
    }


def _publication_event_material(row: PublicationOutboxEvent) -> dict:
    created_at = row.created_at
    if created_at and created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    return {
        "id": row.id,
        "proposal_id": row.proposal_id,
        "idempotency_key": row.idempotency_key,
        "event_type": row.event_type,
        "actor_tenant_id": row.actor_tenant_id,
        "actor_subject": row.actor_subject,
        "evidence_class": row.evidence_class,
        "details": row.details_json,
        "created_at": created_at.isoformat() if created_at else None,
    }


def _serialize_publication_event(row: PublicationOutboxEvent) -> dict:
    material = _publication_event_material(row)
    expected = hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest()
    if expected != row.event_sha256:
        raise HTTPException(500, f"Publication event integrity check failed for {row.id}")
    return {**material, "event_sha256": row.event_sha256}


@router.post("/reviews/export-ledger")
def export_review_ledger(
    body: ExportLedgerRequest | None = Body(default=None),
    output_path: str | None = None,
    write_disk: bool = False,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    _watchlist_principal(authorization, "atlas:meaning-review:read", ("atlas_curator",))
    requested_path = body.output_path if body is not None and body.output_path is not None else output_path
    requested_write = (body.write_disk if body is not None else False) or write_disk
    if requested_path is not None or requested_write:
        raise HTTPException(
            409,
            "HTTP ledger export is read-only; materialize a reviewed proposal through the local Git workflow.",
        )

    payload, _rows = _review_ledger_snapshot(db)
    errors = _validate_ledger_payload(payload)
    if errors:
        raise HTTPException(422, f"Invalid review ledger export: {'; '.join(errors)}")

    return payload


@router.post("/reviews/proposals")
def create_review_ledger_proposal(body: LedgerProposalRequest | None = Body(default=None), authorization: str | None = Header(default=None), db=Depends(session)):
    _watchlist_principal(authorization, "atlas:meaning-review:propose", ("atlas_curator",))
    payload, reviews = _review_ledger_snapshot(db)
    errors = _validate_ledger_payload(payload)
    if errors:
        raise HTTPException(422, f"Invalid review ledger proposal: {'; '.join(errors)}")
    if not reviews:
        raise HTTPException(409, "No review entries are available for a publication proposal")

    base_revision = _current_atlas_revision()
    review_ids = [row.id for row in reviews]
    payload_sha256 = hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()
    snapshot = {"base_revision": base_revision, "review_ids": review_ids, "payload": payload}
    snapshot_sha256 = hashlib.sha256(_canonical_json(snapshot).encode("utf-8")).hexdigest()
    supplied_key = body.idempotency_key.strip() if body and body.idempotency_key else None
    if body and body.idempotency_key is not None and not supplied_key:
        raise HTTPException(422, "idempotency_key must contain a non-whitespace character")
    request_key = supplied_key or f"review-ledger:{snapshot_sha256}"

    existing_key = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.request_key == request_key))
    if existing_key:
        if existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different review snapshot")
        return _serialize_publication_proposal(existing_key)
    existing_snapshot = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.snapshot_sha256 == snapshot_sha256))
    if existing_snapshot:
        return _serialize_publication_proposal(existing_snapshot)

    proposal_id = f"pub-{uuid4().hex}"
    created_at = datetime.now(timezone.utc)
    record_material = {
        "id": proposal_id,
        "request_key": request_key,
        "snapshot_sha256": snapshot_sha256,
        "payload_sha256": payload_sha256,
        "base_revision": base_revision,
        "review_ids": review_ids,
        "payload": payload,
        "status": "queued_for_local_pr",
        "created_at": created_at.isoformat(),
    }
    proposal = PublicationOutboxRecord(
        id=proposal_id,
        request_key=request_key,
        snapshot_sha256=snapshot_sha256,
        payload_sha256=payload_sha256,
        record_sha256=hashlib.sha256(_canonical_json(record_material).encode("utf-8")).hexdigest(),
        base_revision=base_revision,
        review_ids=review_ids,
        payload_json=payload,
        status="queued_for_local_pr",
        created_at=created_at,
    )
    db.add(proposal)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_key = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.request_key == request_key))
        if existing_key and existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different review snapshot")
        existing = existing_key or db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.snapshot_sha256 == snapshot_sha256))
        if existing:
            return _serialize_publication_proposal(existing)
        raise HTTPException(409, "Concurrent publication proposal conflict")
    db.refresh(proposal)
    return _serialize_publication_proposal(proposal)


@router.get("/reviews/proposals")
def list_review_ledger_proposals(limit: int = 20, authorization: str | None = Header(default=None), db=Depends(session)):
    _watchlist_principal(authorization, "atlas:meaning-review:read", ("atlas_curator",))
    if not 1 <= limit <= 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    query = select(PublicationOutboxRecord).order_by(PublicationOutboxRecord.created_at.desc()).limit(limit)
    return [_serialize_publication_proposal(row) for row in db.scalars(query)]


@router.get("/reviews/proposals/{proposal_id}")
def get_review_ledger_proposal(proposal_id: str, authorization: str | None = Header(default=None), db=Depends(session)):
    _watchlist_principal(authorization, "atlas:meaning-review:read", ("atlas_curator",))
    proposal = db.get(PublicationOutboxRecord, proposal_id)
    if not proposal:
        raise HTTPException(404, "Unknown publication proposal")
    return _serialize_publication_proposal(proposal)


@router.post("/reviews/proposals/{proposal_id}/events")
def report_review_ledger_publication_event(
    proposal_id: str,
    body: PublicationOutboxEventInput,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    principal = _watchlist_principal(authorization, "atlas:meaning-review:propose", ("atlas_curator",))
    proposal = db.get(PublicationOutboxRecord, proposal_id)
    if proposal is None:
        raise HTTPException(404, "Unknown publication proposal")

    details = body.model_dump(mode="json", exclude={"idempotency_key"})
    evidence_class = "operator_reported"
    if isinstance(body, PublicationReportedEvent):
        if body.base_revision != proposal.base_revision:
            raise HTTPException(409, "Reported publication base does not match the frozen proposal")
        expected_branch = f"proposals/review-ledger-{proposal.snapshot_sha256[:12]}"
        if body.branch != expected_branch:
            raise HTTPException(422, "Reported branch does not match the deterministic proposal branch")
        if body.published != (body.pull_request_url is not None):
            raise HTTPException(422, "A published result requires a pull request URL; a local validation result must omit it")
        reported_validators = {check.name for check in body.validation_checks}
        if (
            len(body.validation_checks) != len(_PUBLICATION_VALIDATORS)
            or reported_validators != _PUBLICATION_VALIDATORS
            or any(check.conclusion != "success" for check in body.validation_checks)
        ):
            raise HTTPException(422, "Publication requires the complete local validator set to pass")
        if body.published and body.commit == body.base_revision:
            raise HTTPException(422, "A published proposal must advance beyond its recorded base")
        unexpected = [
            path for path in body.changed_paths
            if path != "data/review-ledger.json" and not path.startswith("site/")
        ]
        if unexpected:
            raise HTTPException(422, "Reported changes include paths outside the ledger and generated site")
    elif isinstance(body, PublicationChecksReportedEvent):
        publication = db.scalar(
            select(PublicationOutboxEvent)
            .where(
                PublicationOutboxEvent.proposal_id == proposal_id,
                PublicationOutboxEvent.event_type == "publication_reported",
            )
            .order_by(PublicationOutboxEvent.created_at.desc(), PublicationOutboxEvent.id.desc())
        )
        if publication is None:
            raise HTTPException(409, "Record the validated publication before reporting its CI checks")
        published = publication.details_json
        if (
            not published.get("published")
            or str(body.pull_request_url) != published.get("pull_request_url")
            or body.head_sha != published.get("commit")
        ):
            raise HTTPException(409, "Reported checks do not match a published proposal revision")
        conclusions = [check.conclusion for check in body.checks]
        if body.conclusion == "success" and any(value not in {"success", "skipped"} for value in conclusions):
            raise HTTPException(422, "Successful check summary contains a non-success check")
        if body.conclusion == "failure" and "failure" not in conclusions:
            raise HTTPException(422, "Failed check summary must include a failed check")
        if body.conclusion == "pending" and "pending" not in conclusions:
            raise HTTPException(422, "Pending check summary must include a pending check")
        if body.conclusion == "pending" and "failure" in conclusions:
            raise HTTPException(422, "A pending check summary cannot hide a failed check")
    else:
        existing = db.scalar(
            select(PublicationOutboxEvent).where(
                PublicationOutboxEvent.proposal_id == proposal_id,
                PublicationOutboxEvent.idempotency_key == body.idempotency_key,
            )
        )
        if existing is not None:
            if (
                existing.event_type != body.event_type
                or existing.actor_subject != principal.subject
                or existing.actor_tenant_id != principal.tenant_id
            ):
                raise HTTPException(409, "Publication event idempotency key was used for different content")
            return _serialize_publication_event(existing)
        publication = db.scalar(
            select(PublicationOutboxEvent)
            .where(
                PublicationOutboxEvent.proposal_id == proposal_id,
                PublicationOutboxEvent.event_type == "publication_reported",
            )
            .order_by(PublicationOutboxEvent.created_at.desc(), PublicationOutboxEvent.id.desc())
        )
        if publication is None:
            raise HTTPException(409, "Record the validated publication before verifying its GitHub checks")
        publication = _serialize_publication_event(publication)
        reported = publication["details"]
        if not reported.get("published") or not reported.get("pull_request_url"):
            raise HTTPException(409, "Publication event does not contain an opened pull request")
        try:
            repo_root = Path(__file__).resolve().parents[4]
            origin = subprocess.run(
                ["git", "remote", "get-url", "origin"], cwd=repo_root,
                capture_output=True, check=True, text=True, timeout=2,
            ).stdout.strip()
            expected_repository = repository_from_origin(origin)
            details = fetch_verified_pull_request_checks(
                pull_request_url=reported["pull_request_url"],
                expected_repository=expected_repository,
                expected_base_sha=reported["base_revision"],
                expected_head_sha=reported["commit"],
                expected_branch=reported["branch"],
            )
        except GitHubChecksUnavailable as exc:
            raise HTTPException(503, str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from exc
        except (OSError, subprocess.SubprocessError) as exc:
            raise HTTPException(503, "Cannot resolve Atlas GitHub origin for check verification") from exc
        details["event_type"] = body.event_type
        evidence_class = "github_api_verified"

    existing = db.scalar(
        select(PublicationOutboxEvent).where(
            PublicationOutboxEvent.proposal_id == proposal_id,
            PublicationOutboxEvent.idempotency_key == body.idempotency_key,
        )
    )
    if existing is not None:
        if (
            existing.event_type != body.event_type
            or existing.details_json != details
            or existing.actor_subject != principal.subject
            or existing.actor_tenant_id != principal.tenant_id
        ):
            raise HTTPException(409, "Publication event idempotency key was used for different content")
        return _serialize_publication_event(existing)

    now = datetime.now(timezone.utc)
    event_row = PublicationOutboxEvent(
        id=f"pubevt-{uuid4().hex}", proposal_id=proposal_id,
        idempotency_key=body.idempotency_key, event_type=body.event_type,
        actor_tenant_id=principal.tenant_id, actor_subject=principal.subject,
        evidence_class=evidence_class, details_json=details, created_at=now,
        event_sha256="",
    )
    event_row.event_sha256 = hashlib.sha256(
        _canonical_json(_publication_event_material(event_row)).encode("utf-8")
    ).hexdigest()
    db.add(event_row)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing = db.scalar(
            select(PublicationOutboxEvent).where(
                PublicationOutboxEvent.proposal_id == proposal_id,
                PublicationOutboxEvent.idempotency_key == body.idempotency_key,
            )
        )
        if existing is None:
            raise HTTPException(409, "Concurrent publication event conflict")
        if (
            existing.event_type != body.event_type
            or existing.details_json != details
            or existing.actor_subject != principal.subject
            or existing.actor_tenant_id != principal.tenant_id
        ):
            raise HTTPException(409, "Publication event idempotency key was used for different content")
        return _serialize_publication_event(existing)
    db.refresh(event_row)
    return _serialize_publication_event(event_row)


@router.get("/reviews/proposals/{proposal_id}/events")
def list_review_ledger_publication_events(
    proposal_id: str,
    authorization: str | None = Header(default=None),
    db=Depends(session),
):
    _watchlist_principal(authorization, "atlas:meaning-review:read", ("atlas_curator",))
    if db.get(PublicationOutboxRecord, proposal_id) is None:
        raise HTTPException(404, "Unknown publication proposal")
    rows = db.scalars(
        select(PublicationOutboxEvent)
        .where(PublicationOutboxEvent.proposal_id == proposal_id)
        .order_by(PublicationOutboxEvent.created_at.asc(), PublicationOutboxEvent.id.asc())
    )
    return [_serialize_publication_event(row) for row in rows]


