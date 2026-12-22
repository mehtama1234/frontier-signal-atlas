import hashlib
import json
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import HTTPException
from sqlalchemy import select, update as sql_update
from sqlalchemy.dialects.postgresql import insert as postgres_insert
from sqlalchemy.dialects.sqlite import insert as sqlite_insert

from ..db.models import (
    DepartmentRun,
    GitHubWorkflowDeliveryRecord,
    HardwareEvidenceBundleRecord,
    HardwareEvidenceCandidateLinkRecord,
    HardwareEvidenceReviewRecord,
    MeaningReviewRecord,
    PlatformContractRecord,
    PublicationDeliveryEventRecord,
    PublicationOutboxRecord,
    ThemeRecord,
    WatchlistAgentRunLinkRecord,
    WatchlistObservationRecord,
    WatchlistPublicationOutboxRecord,
    WatchlistSignal,
    WorkNodeRecord,
)
from ..db.session import ROOT

GITHUB_WEBHOOK_LEASE_SECONDS = 30

_DECISION_META = {
    "accept": ("accepted_after_meaning_review", "strong", 45),
    "revise": ("needs_revision", "partial", 14),
    "reject": ("rejected", "misconception", 3),
}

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


def record(row, omit=()):
    return {
        c.name: getattr(row, c.name)
        for c in row.__table__.columns
        if c.name not in omit
    }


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


def _canonical_json(value: dict) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _watchlist_evidence_class(source_url: str) -> str:
    hostname = (urlsplit(source_url).hostname or "").lower().rstrip(".")
    return "synthetic" if hostname == "test" or hostname.endswith(".test") else "operator_supplied"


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
            "theme_id": linked_review.theme_id,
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


def _latest_meaning_review(db, theme_id: str) -> MeaningReviewRecord | None:
    return db.scalar(
        select(MeaningReviewRecord)
        .where(MeaningReviewRecord.theme_id == theme_id)
        .order_by(MeaningReviewRecord.created_at.desc(), MeaningReviewRecord.id.desc())
    )


def _verified_agent_run_link(
    db, run_id: str, replay_run_id: str | None, meaning_review_id: str | None, signal: WatchlistSignal,
    tenant_id: str, *, root: Path = ROOT,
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
        latest_review = _latest_meaning_review(db, theme.id)
        if latest_review is None or latest_review.id != review.id:
            raise HTTPException(409, "Meaning Review link is not the latest accepted review for this source")
        source_path = (root / theme.repo_id / "mml" / f"{theme.slug}.json").resolve()
        if not source_path.is_relative_to(root.resolve()):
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


def _serialize_review(row: MeaningReviewRecord) -> dict:
    data = record(row, omit=("review_ledger_entry_json",))
    data["created_at"] = row.created_at.isoformat() if row.created_at else None
    data["review_ledger_entry"] = row.review_ledger_entry_json
    return data


def _theme_with_review_projection(theme: ThemeRecord, db) -> dict:
    """Return source content with review state projected from immutable review events."""
    data = record(theme)
    if theme.mml_json is None:
        return data
    packet = dict(theme.mml_json)
    latest = _latest_meaning_review(db, theme.id)
    packet["review_status"] = latest.review_status if latest else "draft_awaiting_meaning_review"
    packet["claims_allowed"] = bool(
        latest and latest.decision == "accept" and latest.claims_allowed is True
    )
    data["mml_json"] = packet
    return data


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


def _review_ledger_snapshot(db):
    rows = db.scalars(
        select(MeaningReviewRecord).order_by(MeaningReviewRecord.created_at.asc(), MeaningReviewRecord.id.asc())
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
    record_material = {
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
    if row.created_by is not None:
        record_material["created_by"] = row.created_by
    record_sha256 = hashlib.sha256(_canonical_json(record_material).encode("utf-8")).hexdigest()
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
            verified_agent_runs[row.id] = (agent_link, db.get(MeaningReviewRecord, agent_link.meaning_review_id) if agent_link.meaning_review_id else None)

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
