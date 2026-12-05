import hashlib
import hmac
import json
import re
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit
from uuid import UUID, uuid4

from fastapi import APIRouter, Body, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from jsonschema import Draft202012Validator, FormatChecker, ValidationError
from pydantic import BaseModel, Field
from sqlalchemy import func, select, update as sql_update
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert
from sqlalchemy.exc import IntegrityError

from ..db.models import (
    ClaimAudit,
    DepartmentRun,
    HardwareEvidenceBundleRecord,
    HardwareEvidenceCandidateLinkRecord,
    HardwareEvidenceReviewRecord,
    GitHubWorkflowDeliveryRecord,
    LabDefinition,
    MeaningReviewRecord,
    PaperFinding,
    PublicationDeliveryEventRecord,
    PublicationOutboxRecord,
    RepoSource,
    ThemeRecord,
    PlatformContractRecord,
    WatchlistAgentRunLinkRecord,
    WatchlistObservationRecord,
    WatchlistPublicationOutboxRecord,
    WatchlistSignal,
    WatchlistStatusReviewRecord,
    WorkNodeRecord,
)
from ..db.session import ROOT, session
from ..config import settings
from ..schemas.atlas import (
    MeaningReviewInput,
    PublicationDeliveryEventInput,
    Update,
    WatchlistEvaluate,
    WatchlistProposalRequest,
)
from ..services.atlas_service import record
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability

router = APIRouter(prefix="/atlas")

GITHUB_WEBHOOK_LEASE_SECONDS = 30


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
def evidence_bundle(theme_id: str, reviewer: str = Depends(require_atlas_capability("evidence.read")), db=Depends(session)):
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
    source_packet = dict(source)
    source_packet.pop("review_status", None)
    source_packet.pop("claims_allowed", None)
    source_matches_reviewed_packet = bool(theme.mml_json) and source_packet == reviewed_packet
    tenant_id = atlas_principal_tenant(reviewer)
    latest_review = _latest_meaning_review(db, theme.id, tenant_id)
    accepted_review = (
        latest_review
        if latest_review and latest_review.decision == "accept" and latest_review.claims_allowed is True
        else None
    )
    reviewed = (
        source_matches_reviewed_packet
        and accepted_review is not None
        and (accepted_review.review_ledger_entry_json or {}).get("source_sha256") == source_sha256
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
            "inspection_scope": "complete_source_read",
            "access_class": "synthetic" if repo_source.source_type == "synthetic_test_fixture" else "public",
            "location": None, "observed_at": now,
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
def theme(id: str, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    t = db.get(ThemeRecord, id)
    if not t:
        raise HTTPException(404, "Unknown theme")
    labs = db.scalars(
        select(LabDefinition).where(
            LabDefinition.repo_id == t.repo_id,
            LabDefinition.topic.in_([t.title, t.slug]),
        )
    )
    return {**_theme_with_review_projection(t, db, atlas_principal_tenant(reviewer)), "labs": [record(x, ("file_path",)) for x in labs]}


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
def watchlist(reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    latest_status_by_signal = {}
    for review in db.scalars(
        select(WatchlistStatusReviewRecord)
        .where(WatchlistStatusReviewRecord.tenant_id == tenant_id)
        .order_by(
            WatchlistStatusReviewRecord.signal_id,
            WatchlistStatusReviewRecord.created_at.desc(),
            WatchlistStatusReviewRecord.id.desc(),
        )
    ):
        latest_status_by_signal.setdefault(review.signal_id, review.new_status)
    return [
        {**record(signal), "status": latest_status_by_signal.get(signal.id, signal.status)}
        for signal in db.scalars(select(WatchlistSignal).order_by(WatchlistSignal.id))
    ]


@router.patch("/watchlist/{id}")
def update(id: str, body: Update, reviewer: str = Depends(require_atlas_capability("candidate.status.review")), db=Depends(session)):
    signal = db.get(WatchlistSignal, id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    tenant_id = atlas_principal_tenant(reviewer)
    previous_review = db.scalar(
        select(WatchlistStatusReviewRecord)
        .where(
            WatchlistStatusReviewRecord.signal_id == id,
            WatchlistStatusReviewRecord.tenant_id == tenant_id,
        )
        .order_by(WatchlistStatusReviewRecord.created_at.desc(), WatchlistStatusReviewRecord.id.desc())
    )
    previous_status = previous_review.new_status if previous_review else signal.status
    if previous_status == body.status:
        return {**record(signal), "status": previous_status}
    db.add(WatchlistStatusReviewRecord(
        id=f"wlsr-{uuid4().hex[:16]}", signal_id=id,
        tenant_id=tenant_id, previous_status=previous_status,
        new_status=body.status, reviewer=reviewer,
    ))
    db.commit()
    return {**record(signal), "status": body.status}


def _serialize_watchlist_observation(
    row: WatchlistObservationRecord, db=None, *, tenant_id: str | None = None,
) -> dict:
    link = db.get(WatchlistAgentRunLinkRecord, row.id) if db is not None else None
    if link:
        run = db.get(DepartmentRun, link.agent_run_id)
        replay = db.get(DepartmentRun, link.agent_replay_run_id) if link.agent_replay_run_id else None
        if (
            tenant_id is None
            or run is None
            or run.tenant_id != tenant_id
            or (link.agent_replay_run_id is not None and (replay is None or replay.tenant_id != tenant_id))
        ):
            link = None
    linked_review = db.get(MeaningReviewRecord, link.meaning_review_id) if db is not None and link and link.meaning_review_id else None
    if linked_review is not None and linked_review.tenant_id != tenant_id:
        linked_review = None
    hardware_link = db.scalar(select(HardwareEvidenceCandidateLinkRecord).where(
        HardwareEvidenceCandidateLinkRecord.observation_id == row.id,
        HardwareEvidenceCandidateLinkRecord.tenant_id == tenant_id,
    )) if db is not None and tenant_id is not None else None
    hardware_bundle = db.get(HardwareEvidenceBundleRecord, hardware_link.bundle_id) if db is not None and hardware_link else None
    hardware_review = db.get(HardwareEvidenceReviewRecord, hardware_link.review_id) if db is not None and hardware_link else None
    if hardware_link and (
        tenant_id is None
        or hardware_link.tenant_id != tenant_id
        or hardware_bundle is None
        or hardware_bundle.tenant_id != tenant_id
        or hardware_review is None
        or hardware_review.tenant_id != tenant_id
    ):
        hardware_link = hardware_bundle = hardware_review = None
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
        "meaning_review_link": ({
            "review_id": link.meaning_review_id,
            "reviewer_id": linked_review.reviewer,
            "source_sha256": link.source_sha256,
            "decision": linked_review.decision,
            "review_status": linked_review.review_status,
            "claims_allowed": linked_review.claims_allowed,
            "reviewed_at": linked_review.created_at.isoformat() if linked_review.created_at else None,
        } if link and link.meaning_review_id else None),
        "agentos_run_link": ({
            "agent_run_id": link.agent_run_id,
            "agent_replay_run_id": link.agent_replay_run_id,
            "execution_plan_sha256": link.execution_plan_sha256,
            "decision_receipt_sha256": link.decision_receipt_sha256,
            "replay_input_sha256": link.replay_input_sha256,
            "replay_comparison_sha256": link.replay_comparison_sha256,
            "reviewer": link.reviewer,
            "created_at": link.created_at.isoformat() if link.created_at else None,
        } if link else None),
        "hardware_evidence_link": ({
            "bundle_id": hardware_link.bundle_id,
            "bundle_sha256": hardware_link.bundle_sha256,
            "verification_report_sha256": hardware_link.verification_report_sha256,
            "review_id": hardware_link.review_id,
            "reviewer_id": hardware_review.reviewer if hardware_review else None,
            "decision": hardware_review.decision if hardware_review else None,
            "evidence_class": hardware_link.evidence_class,
            "archive_sha256": hardware_bundle.archive_sha256 if hardware_bundle else None,
        } if hardware_link else None),
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


@router.get("/watchlist/{id}/observations")
def list_watchlist_observations(id: str, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    if not db.get(WatchlistSignal, id):
        raise HTTPException(404, "Unknown signal")
    query = (
        select(WatchlistObservationRecord)
        .where(
            WatchlistObservationRecord.signal_id == id,
            (WatchlistObservationRecord.tenant_id.is_(None)) | (WatchlistObservationRecord.tenant_id == tenant_id),
        )
        .order_by(WatchlistObservationRecord.created_at.desc(), WatchlistObservationRecord.id.desc())
    )
    return [_serialize_watchlist_observation(row, db, tenant_id=tenant_id) for row in db.scalars(query)]


@router.get("/watchlist/observations")
def list_recent_watchlist_observations(signal_id: str | None = None, observation_id: str | None = None, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    query = select(WatchlistObservationRecord)
    tenant_id = atlas_principal_tenant(reviewer)
    query = query.where((WatchlistObservationRecord.tenant_id.is_(None)) | (WatchlistObservationRecord.tenant_id == tenant_id))
    if signal_id is not None:
        if not db.get(WatchlistSignal, signal_id):
            raise HTTPException(404, "Unknown signal")
        query = query.where(WatchlistObservationRecord.signal_id == signal_id)
    if observation_id is not None:
        query = query.where(WatchlistObservationRecord.id == observation_id)
    query = query.order_by(WatchlistObservationRecord.created_at.desc(), WatchlistObservationRecord.id.desc()).limit(100)
    return [_serialize_watchlist_observation(row, db, tenant_id=tenant_id) for row in db.scalars(query)]


def _verified_agent_run_link(
    db, run_id: str, replay_run_id: str | None, meaning_review_id: str | None, signal: WatchlistSignal,
    tenant_id: str,
) -> dict:
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == run_id, DepartmentRun.tenant_id == tenant_id,
    ))
    if not run or run.status != "completed" or run.blueprint_id != "roofline-plan-review":
        raise HTTPException(422, "AgentOS link requires a completed roofline-plan-review run")
    nodes = list(db.scalars(select(WorkNodeRecord).where(
        WorkNodeRecord.run_id == run_id, WorkNodeRecord.tenant_id == tenant_id,
    )))
    summary = next((node.output_json for node in nodes if node.role == "record_plan_verification" and node.status == "passed"), None)
    if (
        not summary
        or summary.get("plan_review_state") != "verifiers_passed_pending_human_decision"
        or summary.get("claims_allowed") is not False
        or summary.get("execution_authorized") is not False
    ):
        raise HTTPException(422, "AgentOS run did not finish in the required review-pending state")

    review_link = {"meaning_review_id": None, "source_sha256": None}
    if meaning_review_id:
        review = db.get(MeaningReviewRecord, meaning_review_id)
        if not review or review.decision != "accept" or review.claims_allowed is not True:
            raise HTTPException(422, "Candidate source link requires an accepted Meaning Review")
        theme = db.get(ThemeRecord, review.theme_id)
        if not theme or theme.slug != signal.theme_slug:
            raise HTTPException(422, "Meaning Review must accept the source claim for this watchlist signal")
        if review.tenant_id != tenant_id:
            raise HTTPException(422, "Meaning Review belongs to another tenant")
        latest_review = _latest_meaning_review(db, theme.id, tenant_id)
        if latest_review is None or latest_review.id != review.id:
            raise HTTPException(409, "Meaning Review link is not the latest accepted review for this source")
        source_path = (ROOT / theme.repo_id / "mml" / f"{theme.slug}.json").resolve()
        if not source_path.is_relative_to(ROOT.resolve()):
            raise HTTPException(409, "Meaning Review source path escapes the configured repository root")
        try:
            source_bytes = source_path.read_bytes()
        except OSError as exc:
            raise HTTPException(409, "Meaning Review source is unavailable") from exc
        try:
            source_packet = json.loads(source_bytes)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise HTTPException(409, "Meaning Review source is not valid JSON") from exc
        reviewed_packet = dict(theme.mml_json or {})
        reviewed_packet.pop("review_status", None)
        reviewed_packet.pop("claims_allowed", None)
        source_packet = dict(source_packet)
        source_packet.pop("review_status", None)
        source_packet.pop("claims_allowed", None)
        if source_packet != reviewed_packet:
            raise HTTPException(409, "Meaning Review source bytes changed after the accepted review")
        source_sha256 = hashlib.sha256(source_bytes).hexdigest()
        if len(source_sha256) != 64:
            raise HTTPException(409, "Meaning Review source digest is invalid")
        pinned_source_sha256 = (review.review_ledger_entry_json or {}).get("source_sha256")
        if pinned_source_sha256 != source_sha256:
            raise HTTPException(409, "Meaning Review source SHA-256 changed after review")
        review_link = {"meaning_review_id": review.id, "source_sha256": source_sha256}

    contracts = list(db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.run_id == run_id, PlatformContractRecord.tenant_id == tenant_id,
    )))
    by_type = {contract.contract_type: contract for contract in contracts}
    execution = by_type.get("ExecutionPlan")
    receipt = by_type.get("DecisionReceipt")
    if not execution or not receipt:
        raise HTTPException(422, "AgentOS run is missing its ExecutionPlan or DecisionReceipt")
    digests = {}
    for contract in (execution, receipt):
        digest = hashlib.sha256(_canonical_json(contract.contract_json).encode("utf-8")).hexdigest()
        if digest != contract.sha256:
            raise HTTPException(409, f"AgentOS contract integrity check failed for {contract.id}")
        digests[contract.contract_type] = digest
    if (
        receipt.contract_json.get("claims_allowed") is not False
        or receipt.contract_json.get("extensions", {}).get("agentos", {}).get("execution_authorized") is not False
    ):
        raise HTTPException(422, "AgentOS receipt must remain non-promoting and non-executable")

    replay_input_sha256 = None
    replay_comparison_sha256 = None
    if replay_run_id:
        replay = db.scalar(select(DepartmentRun).where(
            DepartmentRun.id == replay_run_id, DepartmentRun.tenant_id == tenant_id,
        ))
        if not replay or replay.status != "completed" or replay.blueprint_id != run.blueprint_id:
            raise HTTPException(422, "AgentOS replay link requires a completed replay of the source workflow")
        replay_events = replay.events or []
        replay_of = next((event for event in replay_events if event.get("event_type") == "replay_of"), None)
        comparison = next((event for event in replay_events if event.get("event_type") == "replay_comparison"), None)
        if not replay_of or replay_of.get("source_run_id") != run.id or not comparison:
            raise HTTPException(422, "AgentOS replay must identify this source run and include a durable comparison")
        if not comparison.get("gate_results_match") or not comparison.get("outputs_match"):
            raise HTTPException(422, "AgentOS replay comparison did not match the source run")
        if comparison.get("input_sha256") != replay_of.get("input_sha256"):
            raise HTTPException(409, "AgentOS replay comparison input digest does not match its replay source")
        replay_input_sha256 = replay_of["input_sha256"]
        replay_comparison_sha256 = hashlib.sha256(_canonical_json(comparison).encode("utf-8")).hexdigest()
    return {
        "agent_run_id": run.id,
        "agent_replay_run_id": replay_run_id,
        "execution_plan_sha256": digests["ExecutionPlan"],
        "decision_receipt_sha256": digests["DecisionReceipt"],
        "replay_input_sha256": replay_input_sha256,
        "replay_comparison_sha256": replay_comparison_sha256,
        **review_link,
    }


def _watchlist_evidence_class(source_url: str) -> str:
    hostname = (urlsplit(source_url).hostname or "").lower().rstrip(".")
    return "synthetic" if hostname == "test" or hostname.endswith(".test") else "operator_supplied"


@router.post("/watchlist/evaluate")
def evaluate_watchlist(body: WatchlistEvaluate, reviewer: str = Depends(require_atlas_capability("candidate.author")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    signal = db.get(WatchlistSignal, body.signal_id)
    if not signal:
        raise HTTPException(404, "Unknown signal")
    if body.agent_replay_run_id and not body.agent_run_id:
        raise HTTPException(422, "agent_run_id is required when linking an AgentOS replay")
    if body.meaning_review_id and not body.agent_run_id:
        raise HTTPException(422, "agent_run_id is required when linking a reviewed source claim")
    run_link = _verified_agent_run_link(
        db, body.agent_run_id, body.agent_replay_run_id, body.meaning_review_id, signal, tenant_id
    ) if body.agent_run_id else None
    previous_status = signal.status
    observation = WatchlistObservationRecord(
        id=f"obs-{uuid4().hex}",
        # Every newly submitted observation belongs to its authenticated
        # principal's tenant, whether or not it also has an AgentOS link.
        # NULL remains reserved for historical shared-reference rows.
        tenant_id=tenant_id,
        signal_id=signal.id,
        proposed_status=body.status,
        observed_value=body.observed_value,
        unit=body.unit,
        evidence=body.evidence,
        evaluator=reviewer,
        source_url=str(body.source_url),
        notes=body.notes,
        review_status="candidate_unverified",
        evidence_class=_watchlist_evidence_class(str(body.source_url)),
    )
    db.add(observation)
    if run_link:
        db.add(WatchlistAgentRunLinkRecord(
            observation_id=observation.id,
            **run_link,
            reviewer=reviewer,
        ))
    db.commit()
    db.refresh(observation)
    return {
        **record(signal),
        "evaluation": {
            **_serialize_watchlist_observation(observation, db, tenant_id=tenant_id),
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


def _latest_meaning_review(db, theme_id: str, tenant_id: str = "legacy") -> MeaningReviewRecord | None:
    return db.scalar(
        select(MeaningReviewRecord)
        .where(MeaningReviewRecord.theme_id == theme_id, MeaningReviewRecord.tenant_id == tenant_id)
        .order_by(MeaningReviewRecord.created_at.desc(), MeaningReviewRecord.id.desc())
    )


def _theme_with_review_projection(theme: ThemeRecord, db, tenant_id: str = "legacy") -> dict:
    """Return source content with review state projected from immutable review events."""
    data = record(theme)
    if theme.mml_json is None:
        return data
    packet = dict(theme.mml_json)
    latest = _latest_meaning_review(db, theme.id, tenant_id)
    packet["review_status"] = latest.review_status if latest else "draft_awaiting_meaning_review"
    packet["claims_allowed"] = bool(
        latest and latest.decision == "accept" and latest.claims_allowed is True
    )
    data["mml_json"] = packet
    return data


@router.get("/reviews")
def list_reviews(theme_id: str | None = None, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    query = select(MeaningReviewRecord).where(MeaningReviewRecord.tenant_id == atlas_principal_tenant(reviewer)).order_by(MeaningReviewRecord.created_at.desc())
    if theme_id:
        query = query.where(MeaningReviewRecord.theme_id == theme_id)
    return [_serialize_review(x) for x in db.scalars(query)]


@router.post("/reviews")
def create_review(body: MeaningReviewInput, reviewer: str = Depends(require_atlas_capability("candidate.author")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    theme = db.get(ThemeRecord, body.theme_id)
    if not theme:
        raise HTTPException(404, "Unknown theme")

    review_status, self_grade, revisit_days = _DECISION_META[body.decision]
    claims_allowed = body.decision == "accept"
    now = datetime.now(timezone.utc)
    revisit = now + timedelta(days=revisit_days)
    source_path = (ROOT / theme.repo_id / "mml" / f"{theme.slug}.json").resolve()
    if not source_path.is_relative_to(ROOT.resolve()):
        raise HTTPException(409, "Meaning Review source path escapes the configured repository root")
    try:
        source_sha256 = hashlib.sha256(source_path.read_bytes()).hexdigest()
    except OSError as exc:
        raise HTTPException(409, "Meaning Review source is unavailable; refusing an unpinned review") from exc

    review_ledger_entry = {
        "packet_id": f"trend:{theme.slug}" if theme.slug else theme.id,
        "decision": body.decision,
        "self_grade": self_grade,
        "reviewer_note": body.rationale.strip()
        or f"Reviewed by {reviewer}",
        "timestamp_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "next_revisit_utc": revisit.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_sha256": source_sha256,
    }

    review = MeaningReviewRecord(
        id=f"rev-{uuid4().hex[:12]}",
        tenant_id=tenant_id,
        created_by=reviewer,
        theme_id=theme.id,
        decision=body.decision,
        reviewer=reviewer,
        rationale=body.rationale,
        disproof_verified=body.disproof_verified,
        review_status=review_status,
        claims_allowed=claims_allowed,
        review_ledger_entry_json=review_ledger_entry,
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


def _review_ledger_snapshot(db, tenant_id: str = "legacy"):
    rows = db.scalars(
        select(MeaningReviewRecord).where(MeaningReviewRecord.tenant_id == tenant_id).order_by(MeaningReviewRecord.created_at.asc(), MeaningReviewRecord.id.asc())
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
    if row.tenant_id != "legacy":
        record["tenant_id"] = row.tenant_id
    if row.created_by is not None:
        record["created_by"] = row.created_by
    record_sha256 = hashlib.sha256(_canonical_json(record).encode("utf-8")).hexdigest()
    if (
        payload_sha256 != row.payload_sha256
        or snapshot_sha256 != row.snapshot_sha256
        or record_sha256 != row.record_sha256
    ):
        raise HTTPException(500, f"Publication proposal integrity check failed for {row.id}")
    result = {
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
    if row.tenant_id != "legacy":
        result["tenant_id"] = row.tenant_id
    if row.created_by is not None:
        result["created_by"] = row.created_by
    return result


def _watchlist_proposal_payload(rows: list[WatchlistObservationRecord], db=None, *, tenant_id: str) -> dict:
    entries = []
    verified_hardware = {}
    verified_agent_runs = {}
    for row in rows:
        hardware_link = db.scalar(select(HardwareEvidenceCandidateLinkRecord).where(
            HardwareEvidenceCandidateLinkRecord.observation_id == row.id,
            HardwareEvidenceCandidateLinkRecord.tenant_id == tenant_id,
        )) if db is not None else None
        hardware_bundle = db.get(HardwareEvidenceBundleRecord, hardware_link.bundle_id) if hardware_link else None
        hardware_review = db.get(HardwareEvidenceReviewRecord, hardware_link.review_id) if hardware_link else None
        if hardware_link and hardware_bundle and hardware_review and (
            hardware_bundle.tenant_id == tenant_id
            and hardware_review.tenant_id == tenant_id
            and hardware_review.bundle_id == hardware_bundle.id
            and hardware_review.decision == "accept"
            and hardware_review.bundle_sha256 == hardware_link.bundle_sha256
            and hardware_review.verification_report_sha256 == hardware_link.verification_report_sha256
            and hardware_bundle.bundle_sha256 == hardware_link.bundle_sha256
            and hardware_bundle.verification_report_sha256 == hardware_link.verification_report_sha256
        ):
            verified_hardware[row.id] = (hardware_link, hardware_bundle, hardware_review)

        agent_link = db.get(WatchlistAgentRunLinkRecord, row.id) if db is not None else None
        agent_run = db.get(DepartmentRun, agent_link.agent_run_id) if agent_link else None
        replay_run = db.get(DepartmentRun, agent_link.agent_replay_run_id) if agent_link and agent_link.agent_replay_run_id else None
        if agent_link and agent_run and agent_run.tenant_id == tenant_id and (
            agent_link.agent_replay_run_id is None or (replay_run and replay_run.tenant_id == tenant_id)
        ):
            linked_meaning = db.get(MeaningReviewRecord, agent_link.meaning_review_id) if agent_link.meaning_review_id else None
            if linked_meaning is not None and linked_meaning.tenant_id != tenant_id:
                linked_meaning = None
            verified_agent_runs[row.id] = (agent_link, linked_meaning)

    has_hardware_evidence = bool(verified_hardware)
    for row in rows:
        hardware_link, hardware_bundle, hardware_review = verified_hardware.get(row.id, (None, None, None))
        if (not row.source_url or not row.source_url.startswith("https://")) and not hardware_link:
            raise HTTPException(422, f"Observation {row.id} needs an HTTPS source URL or verified hardware evidence link before publication")
        created_at = row.created_at
        if created_at and created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        link, linked_review = verified_agent_runs.get(row.id, (None, None))
        entry = {
            "observation_id": row.id,
            "signal_id": row.signal_id,
            "proposed_status": row.proposed_status,
            "observed_value": row.observed_value,
            "unit": row.unit,
            "source_url": row.source_url,
            "evidence_sha256": hashlib.sha256(row.evidence.encode("utf-8")).hexdigest(),
            "evaluator": row.evaluator,
            "recorded_at": created_at.isoformat() if created_at else None,
            "review_status": "candidate_for_human_review",
            "evidence_class": row.evidence_class,
            "meaning_review_link": ({
                "review_id": link.meaning_review_id,
                "reviewer_id": linked_review.reviewer,
                "source_sha256": link.source_sha256,
                "decision": linked_review.decision,
                "review_status": linked_review.review_status,
                "claims_allowed": linked_review.claims_allowed,
                "reviewed_at": linked_review.created_at.isoformat() if linked_review.created_at else None,
            } if link and link.meaning_review_id else None),
            "agentos_run_link": ({
                "agent_run_id": link.agent_run_id,
                "agent_replay_run_id": link.agent_replay_run_id,
                "execution_plan_sha256": link.execution_plan_sha256,
                "decision_receipt_sha256": link.decision_receipt_sha256,
                "replay_input_sha256": link.replay_input_sha256,
                "replay_comparison_sha256": link.replay_comparison_sha256,
            } if link else None),
        }
        if has_hardware_evidence:
            entry["hardware_evidence_link"] = ({
                "bundle_id": hardware_link.bundle_id,
                "bundle_sha256": hardware_link.bundle_sha256,
                "archive_sha256": hardware_bundle.archive_sha256,
                "verification_report_sha256": hardware_link.verification_report_sha256,
                "verification_status": hardware_bundle.verification_report_json.get("verification_status"),
                "review_id": hardware_review.id,
                "reviewer_id": hardware_review.reviewer,
                "decision": hardware_review.decision,
                "evidence_class": hardware_link.evidence_class,
                "host_attestation": hardware_bundle.host_attestation,
            } if hardware_link else None)
        entries.append(entry)
    return {
        "version": "1.2" if has_hardware_evidence else "1.1",
        "policy": {
            "promotion": "Candidates do not change canonical watchlist truth status; a human must review and merge any data change.",
            "raw_evidence": "Evidence text and operator notes remain in the database; only SHA-256 digests are exported.",
            "attribution": "Evaluator and hardware reviewer IDs are mapped from provisioned bearer credentials and do not establish natural-person identity.",
            **({"hardware_evidence": "Hardware bundle and verification report digests are linked to an accepted authenticated measurement review; integrity validation and review do not promote claims or prove host identity."} if has_hardware_evidence else {}),
        },
        "entries": entries,
    }


def _serialize_watchlist_proposal(row: WatchlistPublicationOutboxRecord) -> dict:
    payload_sha256 = hashlib.sha256(_canonical_json(row.payload_json).encode("utf-8")).hexdigest()
    snapshot = {
        "base_revision": row.base_revision,
        "observation_ids": row.observation_ids,
        "payload": row.payload_json,
    }
    snapshot_sha256 = hashlib.sha256(_canonical_json(snapshot).encode("utf-8")).hexdigest()
    created_at = row.created_at
    if created_at and created_at.tzinfo is None:
        created_at = created_at.replace(tzinfo=timezone.utc)
    record_material = {
        "id": row.id,
        "request_key": row.request_key,
        "snapshot_sha256": row.snapshot_sha256,
        "payload_sha256": row.payload_sha256,
        "base_revision": row.base_revision,
        "observation_ids": row.observation_ids,
        "payload": row.payload_json,
        "status": row.status,
        "created_at": created_at.isoformat() if created_at else None,
    }
    if row.tenant_id != "legacy":
        record_material["tenant_id"] = row.tenant_id
    if row.created_by is not None:
        record_material["created_by"] = row.created_by
    record_sha256 = hashlib.sha256(_canonical_json(record_material).encode("utf-8")).hexdigest()
    if (
        payload_sha256 != row.payload_sha256
        or snapshot_sha256 != row.snapshot_sha256
        or record_sha256 != row.record_sha256
    ):
        raise HTTPException(500, f"Watchlist publication proposal integrity check failed for {row.id}")
    return {
        **record_material,
        "artifact_type": "watchlist_observation_candidates",
        "source_observation_ids": row.observation_ids,
        "record_sha256": row.record_sha256,
        "created_by": row.created_by,
    }


def _serialize_delivery_events(db, proposal_type: str, proposal_id: str, tenant_id: str | None = None) -> list[dict]:
    query = select(PublicationDeliveryEventRecord)
    if tenant_id is not None:
        query = query.where(PublicationDeliveryEventRecord.tenant_id == tenant_id)
    rows = list(db.scalars(
        query
        .where(
            PublicationDeliveryEventRecord.proposal_type == proposal_type,
            PublicationDeliveryEventRecord.proposal_id == proposal_id,
        )
        .order_by(PublicationDeliveryEventRecord.created_at, PublicationDeliveryEventRecord.id)
    ))
    result = []
    for row in rows:
        created_at = row.created_at
        if created_at and created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=timezone.utc)
        material = {
            "proposal_type": row.proposal_type,
            "proposal_id": row.proposal_id,
            "event": row.event_json,
            "created_at": created_at.isoformat() if created_at else None,
        }
        if row.tenant_id != "legacy":
            material["tenant_id"] = row.tenant_id
        if row.recorded_by is not None:
            material["recorded_by"] = row.recorded_by
        digest = hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest()
        if digest != row.event_sha256:
            raise HTTPException(500, f"Publication delivery event integrity check failed for {row.id}")
        result.append({
            "id": row.id,
            "proposal_type": row.proposal_type,
            "proposal_id": row.proposal_id,
            "event_sha256": row.event_sha256,
            "event": row.event_json,
            "created_at": created_at.isoformat() if created_at else None,
            "recorded_by": row.recorded_by,
        })
    return result


@router.post("/publication/{artifact_type}/{proposal_id}/events")
def append_publication_delivery_event(
    artifact_type: str,
    proposal_id: str,
    body: PublicationDeliveryEventInput,
    reviewer: str = Depends(require_atlas_capability("candidate.publish")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    if artifact_type == "review_ledger":
        proposal = db.get(PublicationOutboxRecord, proposal_id)
    elif artifact_type == "watchlist_observation_candidates":
        proposal = db.get(WatchlistPublicationOutboxRecord, proposal_id)
    else:
        raise HTTPException(422, "Unsupported publication artifact type")
    if proposal is None:
        raise HTTPException(404, "Unknown publication proposal")
    if proposal.tenant_id != tenant_id:
        raise HTTPException(404, "Unknown publication proposal")
    snapshot = _serialize_publication_proposal(proposal) if artifact_type == "review_ledger" else _serialize_watchlist_proposal(proposal)
    if body.snapshot_sha256 != snapshot["snapshot_sha256"] or body.base_revision != proposal.base_revision:
        raise HTTPException(409, "Publisher report does not match the frozen proposal snapshot and base revision")
    if body.status == "published" and (body.commit is None or body.pull_request_url is None):
        raise HTTPException(422, "Published reports require a commit and pull request URL")
    if body.pull_request_url and (body.pull_request_url.scheme != "https" or body.pull_request_url.host != "github.com"):
        raise HTTPException(422, "Pull request URL must use https://github.com")
    allowed_prefixes = ("site/",)
    allowed_artifact = "data/review-ledger.json" if artifact_type == "review_ledger" else "data/watchlist-observation-candidates.json"
    for path in body.changed_paths:
        parts = path.split("/")
        if path.startswith("/") or ".." in parts or (path != allowed_artifact and not path.startswith(allowed_prefixes)):
            raise HTTPException(422, "Publisher report contains a path outside the selected Atlas artifact and site/")
    if not set(body.artifact_sha256).issubset(set(body.changed_paths)):
        raise HTTPException(422, "Artifact hashes must refer to reported changed paths")
    if any(not re.fullmatch(r"[0-9a-f]{64}", digest) for digest in body.artifact_sha256.values()):
        raise HTTPException(422, "Artifact hashes must be lowercase SHA-256 digests")
    if body.ci_status != "not_observed" and not body.ci_observed_at:
        raise HTTPException(422, "A CI observation timestamp is required when CI status is reported")
    if body.ci_observed_at and body.ci_observed_at.tzinfo is None:
        raise HTTPException(422, "CI observation timestamps must include a timezone")

    event_json = {
        **body.model_dump(mode="json"),
        "observation": "operator_reported_publisher_result",
    }
    existing = db.scalar(select(PublicationDeliveryEventRecord).where(
        PublicationDeliveryEventRecord.report_key == body.report_key,
        PublicationDeliveryEventRecord.tenant_id == tenant_id,
    ))
    if existing:
        if (existing.proposal_type != artifact_type or existing.proposal_id != proposal_id
                or existing.event_json != event_json or existing.recorded_by != reviewer):
            raise HTTPException(409, "Publisher report key was already used for a different event")
        return next(event for event in _serialize_delivery_events(db, artifact_type, proposal_id, tenant_id) if event["id"] == existing.id)
    created_at = datetime.now(timezone.utc)
    material = {
        "proposal_type": artifact_type,
        "proposal_id": proposal_id,
        "event": event_json,
        "created_at": created_at.isoformat(),
    }
    if tenant_id != "legacy":
        material["tenant_id"] = tenant_id
    material["recorded_by"] = reviewer
    event_sha256 = hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest()
    row = PublicationDeliveryEventRecord(
        id=str(uuid4()), proposal_type=artifact_type, proposal_id=proposal_id,
        tenant_id=tenant_id, recorded_by=reviewer, report_key=body.report_key,
        event_sha256=event_sha256, event_json=event_json,
        created_at=created_at,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Concurrent publisher report conflict") from exc
    return next(event for event in _serialize_delivery_events(db, artifact_type, proposal_id, tenant_id) if event["id"] == row.id)


def _claim_github_workflow_delivery(
    db, delivery_id: str, payload_sha256: str,
) -> tuple[str, object | None, int | None]:
    """Persist one authenticated delivery claim; serialize duplicate claims across workers."""
    now = time.time()
    dialect = db.get_bind().dialect.name
    insert = postgres_insert if dialect == "postgresql" else sqlite_insert if dialect == "sqlite" else None
    if insert is None:
        raise RuntimeError(f"GitHub webhook leases are unsupported for database dialect {dialect}")
    result = db.execute(insert(GitHubWorkflowDeliveryRecord).values(
        id=delivery_id,
        payload_sha256=payload_sha256,
        status="processing",
        attempts=1,
        lease_expires_at=now + GITHUB_WEBHOOK_LEASE_SECONDS,
        response_status=None,
        response_json=None,
        created_at=now,
        updated_at=now,
    ).on_conflict_do_nothing(index_elements=[GitHubWorkflowDeliveryRecord.id]).returning(
        GitHubWorkflowDeliveryRecord.id,
    ))
    # RETURNING distinguishes an inserted receipt from ON CONFLICT DO NOTHING
    # without relying on DBAPI-specific rowcount behavior.
    if result.scalar_one_or_none() is not None:
        db.commit()
        return "claimed", None, 1

    query = select(GitHubWorkflowDeliveryRecord).where(GitHubWorkflowDeliveryRecord.id == delivery_id)
    if dialect == "postgresql":
        query = query.with_for_update()
    delivery = db.scalar(query)
    if delivery is None:
        db.rollback()
        return "retry", None, None
    if delivery.payload_sha256 != payload_sha256:
        db.rollback()
        return "conflict", None, None
    if delivery.status in {"completed", "rejected"}:
        replay = (delivery.response_status or 202, delivery.response_json or {"accepted": True, "recorded": 0})
        db.rollback()
        return "replay", replay, None
    if delivery.lease_expires_at is not None and delivery.lease_expires_at > now:
        db.rollback()
        return "processing", None, None

    delivery.status = "processing"
    delivery.attempts += 1
    delivery.lease_expires_at = now + GITHUB_WEBHOOK_LEASE_SECONDS
    delivery.updated_at = now
    claim_version = delivery.attempts
    db.commit()
    return "claimed", None, claim_version


def _finish_github_workflow_delivery(
    db, delivery_id: str, claim_version: int, *, status: str, response_status: int, response_json: dict,
) -> None:
    result = db.execute(sql_update(GitHubWorkflowDeliveryRecord).where(
        GitHubWorkflowDeliveryRecord.id == delivery_id,
        GitHubWorkflowDeliveryRecord.attempts == claim_version,
        GitHubWorkflowDeliveryRecord.status == "processing",
    ).values(
        status=status, lease_expires_at=None, response_status=response_status,
        response_json=response_json, updated_at=time.time(),
    ))
    if not result.rowcount:
        db.rollback()
        raise RuntimeError("GitHub webhook delivery lease was reclaimed before completion")
    db.commit()


@router.post("/webhooks/github/workflow-run", status_code=202)
async def github_workflow_run_webhook(request: Request, db=Depends(session)):
    """Append CI status with a durable delivery lease and atomic idempotent completion."""
    secret = settings.github_webhook_secret
    if not secret:
        raise HTTPException(503, "GitHub webhook ingestion is not configured")
    if request.headers.get("x-github-event") != "workflow_run":
        raise HTTPException(400, "Expected a workflow_run webhook")
    raw_buffer = bytearray()
    async for chunk in request.stream():
        raw_buffer.extend(chunk)
        if len(raw_buffer) > 1024 * 1024:
            raise HTTPException(413, "GitHub webhook payload exceeds 1 MiB")
    raw_body = bytes(raw_buffer)
    supplied_signature = request.headers.get("x-hub-signature-256", "")
    expected_signature = "sha256=" + hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(supplied_signature, expected_signature):
        raise HTTPException(401, "Invalid GitHub webhook signature")
    delivery_header = request.headers.get("x-github-delivery", "")
    try:
        delivery_id = str(UUID(delivery_header))
    except (ValueError, AttributeError) as exc:
        raise HTTPException(400, "A valid X-GitHub-Delivery UUID is required") from exc
    payload_sha256 = hashlib.sha256(raw_body).hexdigest()
    try:
        payload = json.loads(raw_body)
    except (json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise HTTPException(400, "Webhook payload must be valid JSON") from exc
    if not isinstance(payload, dict):
        raise HTTPException(400, "Webhook payload must be a JSON object")
    repository = payload.get("repository")
    if not isinstance(repository, dict):
        raise HTTPException(400, "Webhook payload is missing a repository object")
    if repository.get("full_name") != settings.github_webhook_repository:
        raise HTTPException(403, "Webhook repository is not allowlisted")
    workflow = payload.get("workflow_run")
    if not isinstance(workflow, dict):
        raise HTTPException(400, "Webhook payload is missing a workflow_run object")
    if workflow.get("status") != "completed":
        return {"accepted": True, "recorded": 0, "reason": "workflow_not_completed"}
    if workflow.get("event") != "pull_request":
        return {"accepted": True, "recorded": 0, "reason": "workflow_not_triggered_by_pull_request"}
    run_id = workflow.get("id")
    head_sha = workflow.get("head_sha")
    if not isinstance(run_id, int) or not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40,64}", head_sha):
        raise HTTPException(400, "Completed workflow_run is missing a valid run ID or head SHA")
    observed_at = workflow.get("updated_at") or workflow.get("run_started_at")
    try:
        observed_datetime = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
    except (AttributeError, ValueError) as exc:
        raise HTTPException(400, "Completed workflow_run is missing a valid observation timestamp") from exc
    if observed_datetime.tzinfo is None:
        raise HTTPException(400, "Workflow observation timestamp must include a timezone")

    pull_requests = workflow.get("pull_requests")
    if not isinstance(pull_requests, list) or not pull_requests:
        return {"accepted": True, "recorded": 0, "reason": "workflow_not_attached_to_pull_request"}
    run_repository = workflow.get("head_repository")
    if not isinstance(run_repository, dict):
        raise HTTPException(400, "Workflow head repository is missing")
    if run_repository.get("full_name") != settings.github_webhook_repository:
        raise HTTPException(403, "Workflow head repository is not allowlisted")

    claim, replay, claim_version = _claim_github_workflow_delivery(db, delivery_id, payload_sha256)
    if claim == "conflict":
        raise HTTPException(409, "GitHub delivery ID was already used for a different payload")
    if claim == "retry":
        raise HTTPException(503, "GitHub delivery claim could not be loaded; retry the webhook")
    if claim == "processing":
        return JSONResponse(
            {"accepted": False, "recorded": 0, "processing": True},
            status_code=503,
            headers={"Retry-After": "5"},
        )
    if claim == "replay":
        response_status, response_json = replay
        return JSONResponse(response_json, status_code=response_status)

    pull_refs = []
    for pull in pull_requests:
        number = pull.get("number") if isinstance(pull, dict) else None
        base = pull.get("base") if isinstance(pull, dict) else None
        base_repo = base.get("repo") if isinstance(base, dict) else None
        base_repository = base_repo.get("full_name") if isinstance(base_repo, dict) else None
        if isinstance(number, int) and number > 0 and base_repository == settings.github_webhook_repository:
            pull_head = pull.get("head")
            pull_refs.append((number, pull_head.get("sha") if isinstance(pull_head, dict) else None))
    conclusion = workflow.get("conclusion")
    ci_status = "success" if conclusion == "success" else "failure"
    recorded = 0
    try:
        for proposal_type in ("review_ledger", "watchlist_observation_candidates"):
            proposal_model = PublicationOutboxRecord if proposal_type == "review_ledger" else WatchlistPublicationOutboxRecord
            event_rows = list(db.scalars(select(PublicationDeliveryEventRecord).where(
                PublicationDeliveryEventRecord.proposal_type == proposal_type
            )))
            for prior in event_rows:
                publication = prior.event_json
                if publication.get("status") != "published" or not publication.get("pull_request_url"):
                    continue
                pr_url = str(publication["pull_request_url"]).rstrip("/")
                number = next((num for num, _sha in pull_refs if pr_url.endswith(f"/pull/{num}")), None)
                if number is None:
                    continue
                matching_pr_heads = [sha for num, sha in pull_refs if num == number and sha]
                if matching_pr_heads and head_sha not in matching_pr_heads:
                    continue
                if publication.get("commit") != head_sha:
                    continue
                proposal = db.get(proposal_model, prior.proposal_id)
                if proposal is None:
                    continue
                current_snapshot = _serialize_publication_proposal(proposal) if proposal_type == "review_ledger" else _serialize_watchlist_proposal(proposal)
                if publication.get("snapshot_sha256") != current_snapshot.get("snapshot_sha256"):
                    continue
                report_key = f"github-workflow-run:{run_id}:{proposal_type}:{proposal.id}"
                event_json = {
                    "source": "github_signed_webhook",
                    "observation": "github_hmac_authenticated_workflow_run",
                    "report_key": report_key,
                    "snapshot_sha256": proposal.snapshot_sha256,
                    "base_revision": proposal.base_revision,
                    "ci_status": ci_status,
                    "ci_conclusion": conclusion,
                    "ci_observed_at": observed_datetime.isoformat(),
                    "repository": settings.github_webhook_repository,
                    "pull_request_url": pr_url,
                    "workflow_run_id": run_id,
                    "workflow_name": workflow.get("name"),
                    "workflow_url": workflow.get("html_url"),
                    "head_sha": head_sha,
                }
                event_tenant_id = getattr(proposal, "tenant_id", "legacy")
                existing = db.scalar(select(PublicationDeliveryEventRecord).where(
                    PublicationDeliveryEventRecord.report_key == report_key,
                    PublicationDeliveryEventRecord.tenant_id == event_tenant_id,
                ))
                if existing:
                    if existing.proposal_type != proposal_type or existing.proposal_id != proposal.id or existing.event_json != event_json:
                        raise HTTPException(409, "Workflow run ID conflicts with an existing CI event")
                    continue
                created_at = datetime.now(timezone.utc)
                material = {"proposal_type": proposal_type, "proposal_id": proposal.id, "event": event_json, "created_at": created_at.isoformat()}
                if event_tenant_id != "legacy":
                    material["tenant_id"] = event_tenant_id
                db.add(PublicationDeliveryEventRecord(
                    id=str(uuid4()), proposal_type=proposal_type, proposal_id=proposal.id,
                    tenant_id=event_tenant_id,
                    report_key=report_key,
                    event_sha256=hashlib.sha256(_canonical_json(material).encode("utf-8")).hexdigest(),
                    event_json=event_json, created_at=created_at,
                ))
                recorded += 1
        result = {"accepted": True, "recorded": recorded, "ci_status": ci_status, "workflow_run_id": run_id}
        completed = db.execute(sql_update(GitHubWorkflowDeliveryRecord).where(
            GitHubWorkflowDeliveryRecord.id == delivery_id,
            GitHubWorkflowDeliveryRecord.attempts == claim_version,
            GitHubWorkflowDeliveryRecord.status == "processing",
        ).values(
            status="completed", lease_expires_at=None, response_status=202,
            response_json=result, updated_at=time.time(),
        ))
        if not completed.rowcount:
            raise RuntimeError("GitHub webhook delivery lease was reclaimed before completion")
        db.commit()  # Event append and completed receipt commit together.
    except HTTPException as exc:
        db.rollback()
        if 400 <= exc.status_code < 500:
            _finish_github_workflow_delivery(
                db, delivery_id, claim_version, status="rejected", response_status=exc.status_code,
                response_json={"detail": exc.detail},
            )
        raise
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Concurrent GitHub CI event conflict") from exc
    return JSONResponse(result, status_code=202)


@router.get("/publication/{artifact_type}/{proposal_id}/events")
def list_publication_delivery_events(artifact_type: str, proposal_id: str, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    if artifact_type == "review_ledger":
        known = db.get(PublicationOutboxRecord, proposal_id)
    elif artifact_type == "watchlist_observation_candidates":
        known = db.get(WatchlistPublicationOutboxRecord, proposal_id)
    else:
        raise HTTPException(422, "Unsupported publication artifact type")
    if known is None:
        raise HTTPException(404, "Unknown publication proposal")
    if known.tenant_id != atlas_principal_tenant(reviewer):
        raise HTTPException(404, "Unknown publication proposal")
    return _serialize_delivery_events(db, artifact_type, proposal_id, atlas_principal_tenant(reviewer))
@router.post("/reviews/export-ledger")
def export_review_ledger(
    body: ExportLedgerRequest | None = Body(default=None),
    output_path: str | None = None,
    write_disk: bool = False,
    reviewer: str = Depends(require_atlas_capability("candidate.read")),
    db=Depends(session),
):
    requested_path = body.output_path if body is not None and body.output_path is not None else output_path
    requested_write = (body.write_disk if body is not None else False) or write_disk
    if requested_path is not None or requested_write:
        raise HTTPException(
            409,
            "HTTP ledger export is read-only; materialize a reviewed proposal through the local Git workflow.",
        )

    payload, _rows = _review_ledger_snapshot(db, atlas_principal_tenant(reviewer))
    errors = _validate_ledger_payload(payload)
    if errors:
        raise HTTPException(422, f"Invalid review ledger export: {'; '.join(errors)}")

    return payload


@router.post("/reviews/proposals")
def create_review_ledger_proposal(body: LedgerProposalRequest | None = Body(default=None), reviewer: str = Depends(require_atlas_capability("candidate.publish")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    payload, reviews = _review_ledger_snapshot(db, tenant_id)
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

    existing_key = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.tenant_id == tenant_id, PublicationOutboxRecord.request_key == request_key))
    if existing_key:
        if existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different review snapshot")
        return _serialize_publication_proposal(existing_key)
    existing_snapshot = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.tenant_id == tenant_id, PublicationOutboxRecord.snapshot_sha256 == snapshot_sha256))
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
    if tenant_id != "legacy":
        record_material["tenant_id"] = tenant_id
    record_material["created_by"] = reviewer
    proposal = PublicationOutboxRecord(
        id=proposal_id,
        tenant_id=tenant_id,
        created_by=reviewer,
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
        existing_key = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.tenant_id == tenant_id, PublicationOutboxRecord.request_key == request_key))
        if existing_key and existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different review snapshot")
        existing = existing_key or db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.tenant_id == tenant_id, PublicationOutboxRecord.snapshot_sha256 == snapshot_sha256))
        if existing:
            return _serialize_publication_proposal(existing)
        raise HTTPException(409, "Concurrent publication proposal conflict")
    db.refresh(proposal)
    return _serialize_publication_proposal(proposal)


@router.get("/reviews/proposals")
def list_review_ledger_proposals(limit: int = 20, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    if not 1 <= limit <= 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    query = select(PublicationOutboxRecord).where(PublicationOutboxRecord.tenant_id == atlas_principal_tenant(reviewer)).order_by(PublicationOutboxRecord.created_at.desc()).limit(limit)
    return [_serialize_publication_proposal(row) for row in db.scalars(query)]


@router.get("/reviews/proposals/{proposal_id}")
def get_review_ledger_proposal(proposal_id: str, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    proposal = db.scalar(select(PublicationOutboxRecord).where(PublicationOutboxRecord.id == proposal_id, PublicationOutboxRecord.tenant_id == atlas_principal_tenant(reviewer)))
    if not proposal:
        raise HTTPException(404, "Unknown publication proposal")
    return _serialize_publication_proposal(proposal)


@router.post("/watchlist/observations/proposals")
def create_watchlist_observation_proposal(
    body: WatchlistProposalRequest,
    _publisher: str = Depends(require_atlas_capability("candidate.publish")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(_publisher)
    requested_ids = body.observation_ids
    if len(set(requested_ids)) != len(requested_ids):
        raise HTTPException(422, "observation_ids must be unique")
    observation_ids = sorted(requested_ids)
    rows = list(db.scalars(
        select(WatchlistObservationRecord)
        .where(
            WatchlistObservationRecord.id.in_(observation_ids),
            (WatchlistObservationRecord.tenant_id.is_(None)) | (WatchlistObservationRecord.tenant_id == tenant_id),
        )
        .order_by(WatchlistObservationRecord.created_at, WatchlistObservationRecord.id)
    ))
    if len(rows) != len(observation_ids):
        known = {row.id for row in rows}
        missing = sorted(set(observation_ids) - known)
        raise HTTPException(404, f"Unknown watchlist observations: {', '.join(missing)}")

    base_revision = _current_atlas_revision()
    payload = _watchlist_proposal_payload(rows, db, tenant_id=tenant_id)
    payload_sha256 = hashlib.sha256(_canonical_json(payload).encode("utf-8")).hexdigest()
    snapshot = {
        "base_revision": base_revision,
        "observation_ids": observation_ids,
        "payload": payload,
    }
    snapshot_sha256 = hashlib.sha256(_canonical_json(snapshot).encode("utf-8")).hexdigest()
    supplied_key = body.idempotency_key.strip() if body.idempotency_key else None
    if body.idempotency_key is not None and not supplied_key:
        raise HTTPException(422, "idempotency_key must contain a non-whitespace character")
    request_key = supplied_key or f"watchlist-candidates:{snapshot_sha256}"

    existing_key = db.scalar(select(WatchlistPublicationOutboxRecord).where(
        WatchlistPublicationOutboxRecord.request_key == request_key,
        WatchlistPublicationOutboxRecord.tenant_id == tenant_id,
    ))
    if existing_key:
        if existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different observation snapshot")
        return _serialize_watchlist_proposal(existing_key)
    existing_snapshot = db.scalar(select(WatchlistPublicationOutboxRecord).where(
        WatchlistPublicationOutboxRecord.snapshot_sha256 == snapshot_sha256,
        WatchlistPublicationOutboxRecord.tenant_id == tenant_id,
    ))
    if existing_snapshot:
        return _serialize_watchlist_proposal(existing_snapshot)

    proposal_id = f"wpub-{uuid4().hex}"
    created_at = datetime.now(timezone.utc)
    record_material = {
        "id": proposal_id,
        "request_key": request_key,
        "snapshot_sha256": snapshot_sha256,
        "payload_sha256": payload_sha256,
        "base_revision": base_revision,
        "observation_ids": observation_ids,
        "payload": payload,
        "status": "queued_for_local_pr",
        "created_at": created_at.isoformat(),
    }
    if tenant_id != "legacy":
        record_material["tenant_id"] = tenant_id
    record_material["created_by"] = _publisher
    proposal = WatchlistPublicationOutboxRecord(
        id=proposal_id,
        tenant_id=tenant_id,
        created_by=_publisher,
        request_key=request_key,
        snapshot_sha256=snapshot_sha256,
        payload_sha256=payload_sha256,
        record_sha256=hashlib.sha256(_canonical_json(record_material).encode("utf-8")).hexdigest(),
        base_revision=base_revision,
        observation_ids=observation_ids,
        payload_json=payload,
        status="queued_for_local_pr",
        created_at=created_at,
    )
    db.add(proposal)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        existing_key = db.scalar(select(WatchlistPublicationOutboxRecord).where(
            WatchlistPublicationOutboxRecord.request_key == request_key,
            WatchlistPublicationOutboxRecord.tenant_id == tenant_id,
        ))
        if existing_key and existing_key.snapshot_sha256 != snapshot_sha256:
            raise HTTPException(409, "Idempotency key was already used for a different observation snapshot")
        existing = existing_key or db.scalar(select(WatchlistPublicationOutboxRecord).where(
            WatchlistPublicationOutboxRecord.snapshot_sha256 == snapshot_sha256,
            WatchlistPublicationOutboxRecord.tenant_id == tenant_id,
        ))
        if existing:
            return _serialize_watchlist_proposal(existing)
        raise HTTPException(409, "Concurrent watchlist proposal conflict")
    db.refresh(proposal)
    return _serialize_watchlist_proposal(proposal)


@router.get("/watchlist/observations/proposals")
def list_watchlist_observation_proposals(limit: int = 20, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    if not 1 <= limit <= 100:
        raise HTTPException(422, "limit must be between 1 and 100")
    query = select(WatchlistPublicationOutboxRecord).where(WatchlistPublicationOutboxRecord.tenant_id == atlas_principal_tenant(reviewer)).order_by(
        WatchlistPublicationOutboxRecord.created_at.desc(),
        WatchlistPublicationOutboxRecord.id.desc(),
    ).limit(limit)
    return [_serialize_watchlist_proposal(row) for row in db.scalars(query)]


@router.get("/watchlist/observations/proposals/{proposal_id}")
def get_watchlist_observation_proposal(proposal_id: str, reviewer: str = Depends(require_atlas_capability("candidate.read")), db=Depends(session)):
    proposal = db.scalar(select(WatchlistPublicationOutboxRecord).where(
        WatchlistPublicationOutboxRecord.id == proposal_id,
        WatchlistPublicationOutboxRecord.tenant_id == atlas_principal_tenant(reviewer),
    ))
    if not proposal:
        raise HTTPException(404, "Unknown watchlist publication proposal")
    return _serialize_watchlist_proposal(proposal)


