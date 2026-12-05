"""Tenant-private review and evaluation of local AgentOS operational KPIs."""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, model_validator
from sqlalchemy import JSON, ForeignKey, String, UniqueConstraint, event, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Mapped, mapped_column

from ..db.models import DepartmentRun, PlatformContractRecord, WorkNodeRecord
from ..db.session import Base, session
from ..services.agent_dag import _producer_revision, _validate_platform_contract
from ..services.local_benchmark import verify_local_benchmark_contract
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability
from .agents import AgentPlanReviewDecisionRecord

router = APIRouter(prefix="/operations/local-kpis")


class LocalKpiRuleRecord(Base):
    __tablename__ = "local_kpi_rules"
    id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    authored_by: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)
    rule_sha256: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)


class LocalKpiRuleReviewRecord(Base):
    __tablename__ = "local_kpi_rule_reviews"
    __table_args__ = (UniqueConstraint("rule_id", name="uq_local_kpi_rule_review"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    rule_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_rules.id"), nullable=False, index=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    rule_sha256: Mapped[str] = mapped_column(String)
    decision: Mapped[str] = mapped_column(String)
    reviewer: Mapped[str] = mapped_column(String)
    rationale: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)


class LocalKpiOutcomeRecord(Base):
    __tablename__ = "local_kpi_outcomes"
    __table_args__ = (UniqueConstraint("tenant_id", "request_key", name="uq_local_kpi_outcome_request"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    rule_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_rules.id"), nullable=False, index=True)
    benchmark_id: Mapped[str] = mapped_column(ForeignKey("platform_contract_records.id"), nullable=False)
    request_key: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[str] = mapped_column(String)
    outcome_sha256: Mapped[str] = mapped_column(String)
    payload: Mapped[dict] = mapped_column(JSON)


class LocalKpiOutcomeReviewRecord(Base):
    __tablename__ = "local_kpi_outcome_reviews"
    __table_args__ = (UniqueConstraint("outcome_id", name="uq_local_kpi_outcome_review"),)
    id: Mapped[str] = mapped_column(String, primary_key=True)
    outcome_id: Mapped[str] = mapped_column(ForeignKey("local_kpi_outcomes.id"), nullable=False, index=True)
    tenant_id: Mapped[str] = mapped_column(String, index=True)
    outcome_sha256: Mapped[str] = mapped_column(String)
    decision: Mapped[str] = mapped_column(String)
    reviewer: Mapped[str] = mapped_column(String)
    rationale: Mapped[str] = mapped_column(String)
    created_at: Mapped[str] = mapped_column(String)


def _reject_update(_mapper, _connection, _target):
    raise ValueError("Local KPI rules, reviews, and outcomes are append-only")


def _reject_delete(_mapper, _connection, _target):
    raise ValueError("Local KPI rules, reviews, and outcomes are append-only")


for _model in (LocalKpiRuleRecord, LocalKpiRuleReviewRecord, LocalKpiOutcomeRecord, LocalKpiOutcomeReviewRecord):
    event.listen(_model, "before_update", _reject_update)
    event.listen(_model, "before_delete", _reject_delete)


class LocalKpiRuleInput(BaseModel):
    name: str = Field(min_length=3, max_length=120)
    target_max_ms: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    breach_above_ms: float = Field(gt=0, le=100_000, allow_inf_nan=False)
    rationale: str = Field(min_length=10, max_length=2000)

    @model_validator(mode="after")
    def ordered_thresholds(self):
        if self.breach_above_ms <= self.target_max_ms:
            raise ValueError("breach_above_ms must be greater than target_max_ms")
        return self


class LocalKpiRuleReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiEvaluateInput(BaseModel):
    benchmark_id: str = Field(min_length=1, max_length=200)
    request_key: str = Field(pattern="^[A-Za-z0-9][A-Za-z0-9._:-]{0,159}$")


class LocalKpiOutcomeReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept_for_internal_followup|request_revision|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


def _canonical_digest(value: dict) -> str:
    canonical = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _serialize_rule(rule: LocalKpiRuleRecord, review: LocalKpiRuleReviewRecord | None) -> dict:
    return {
        "id": rule.id, "tenant_id": rule.tenant_id, "authored_by": rule.authored_by,
        "created_at": rule.created_at, "rule_sha256": rule.rule_sha256,
        "review_status": review.decision if review else "awaiting_independent_review",
        "rule": rule.payload,
        "review": ({
            "id": review.id, "decision": review.decision, "reviewer": review.reviewer,
            "rationale": review.rationale, "rule_sha256": review.rule_sha256,
            "created_at": review.created_at,
        } if review else None),
    }


def _serialize_outcome(row: LocalKpiOutcomeRecord, review: LocalKpiOutcomeReviewRecord | None) -> dict:
    return {
        **row.payload, "review_status": review.decision if review else "candidate_unreviewed",
        "id": row.id, "outcome_sha256": row.outcome_sha256,
        "created_at": row.created_at,
        "review": ({
            "id": review.id, "decision": review.decision, "reviewer": review.reviewer,
            "rationale": review.rationale, "outcome_sha256": review.outcome_sha256,
            "created_at": review.created_at,
        } if review else None),
    }


def _followup_proposal_id(outcome_id: str) -> str:
    return f"agentos:local-kpi-followup:{outcome_id}"


def _followup_review_id(proposal_id: str) -> str:
    return f"{proposal_id}:review"


def _serialize_followup_proposal(proposal: PlatformContractRecord, review: PlatformContractRecord | None) -> dict:
    contract = proposal.contract_json
    return {
        **contract,
        "sha256": proposal.sha256,
        "review": ({**review.contract_json, "sha256": review.sha256} if review else None),
    }


def _verified_followup_outcome(db, proposal: PlatformContractRecord, tenant_id: str) -> LocalKpiOutcomeRecord:
    contract = proposal.contract_json
    try:
        _validate_platform_contract(contract)
    except Exception as exc:
        raise HTTPException(500, f"AgentOS follow-up proposal contract is invalid for {proposal.id}") from exc
    if _canonical_digest(contract) != proposal.sha256 or contract.get("id") != proposal.id:
        raise HTTPException(500, f"AgentOS follow-up proposal digest mismatch for {proposal.id}")
    outcome = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == contract.get("outcome_ref"),
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    outcome_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == contract.get("outcome_ref"),
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if (
        outcome is None or outcome_review is None
        or _canonical_digest(outcome.payload) != outcome.outcome_sha256
        or outcome_review.decision != "accept_for_internal_followup"
        or outcome_review.outcome_sha256 != outcome.outcome_sha256
        or outcome.payload.get("state") != "breach"
        or contract.get("source_run_id") != outcome.payload.get("run_id")
        or contract.get("outcome_sha256") != outcome.outcome_sha256
        or contract.get("rule_ref") != outcome.payload.get("rule_ref")
        or contract.get("rule_sha256") != outcome.payload.get("rule_sha256")
        or contract.get("benchmark_ref") != outcome.payload.get("benchmark_ref")
        or contract.get("benchmark_sha256") != outcome.payload.get("benchmark_sha256")
        or contract.get("authored_by") != outcome_review.reviewer
    ):
        raise HTTPException(409, "AgentOS follow-up proposal no longer matches its accepted, pinned KPI breach")
    rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
    rule_review = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == outcome.payload.get("rule_ref"),
        LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if (
        rule is None or rule.tenant_id != tenant_id or _canonical_digest(rule.payload) != rule.rule_sha256
        or rule.rule_sha256 != contract.get("rule_sha256")
        or rule_review is None or rule_review.decision != "accept"
        or rule_review.rule_sha256 != rule.rule_sha256
    ):
        raise HTTPException(409, "AgentOS follow-up proposal lost its accepted KPI rule link")
    benchmark, _ = _verified_local_benchmark(db, contract.get("benchmark_ref", ""), tenant_id)
    if benchmark.sha256 != contract.get("benchmark_sha256"):
        raise HTTPException(409, "AgentOS follow-up proposal lost its local benchmark link")
    return outcome


def _verified_local_benchmark(db, benchmark_id: str, tenant_id: str) -> tuple[PlatformContractRecord, dict]:
    benchmark = db.get(PlatformContractRecord, benchmark_id)
    if benchmark is None or benchmark.tenant_id != tenant_id or benchmark.contract_type != "LocalBenchmarkRun":
        raise HTTPException(404, "Unknown tenant-local benchmark")
    if _canonical_digest(benchmark.contract_json) != benchmark.sha256 or not verify_local_benchmark_contract(benchmark.contract_json):
        raise HTTPException(409, "Local benchmark failed its stored digest or sample integrity checks")
    contract = benchmark.contract_json
    run = db.scalar(select(DepartmentRun).where(
        DepartmentRun.id == contract.get("run_id"), DepartmentRun.tenant_id == tenant_id,
    ))
    decision = db.scalar(select(AgentPlanReviewDecisionRecord).where(
        AgentPlanReviewDecisionRecord.run_id == contract.get("run_id"),
        AgentPlanReviewDecisionRecord.tenant_id == tenant_id,
    ))
    if (
        run is None or run.status != "completed" or run.blueprint_id != "roofline-plan-review"
        or decision is None or decision.payload.get("decision") != "accept_for_local_simulation"
        or decision.payload.get("selected_candidate_id") != contract.get("selected_candidate_id")
        or decision.payload.get("plan_sha256") != contract.get("plan_sha256")
    ):
        raise HTTPException(409, "Benchmark is not tied to an independently approved candidate in this tenant")
    decision_contract = db.get(PlatformContractRecord, decision.payload.get("id"))
    if (
        decision_contract is None or decision_contract.tenant_id != tenant_id
        or decision_contract.contract_type != "AgentPlanReviewDecision"
        or _canonical_digest(decision_contract.contract_json) != decision_contract.sha256
        or decision_contract.contract_json != decision.payload
        or decision_contract.sha256 != _canonical_digest(decision.payload)
    ):
        raise HTTPException(409, "Plan decision contract failed its stored integrity check")
    return benchmark, contract


@router.get("")
def list_local_kpis(reviewer: str = Depends(require_atlas_capability("operations.read")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rules = list(db.scalars(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.tenant_id == tenant_id,
    ).order_by(LocalKpiRuleRecord.created_at, LocalKpiRuleRecord.id)))
    rule_reviews = {
        item.rule_id: item for item in db.scalars(select(LocalKpiRuleReviewRecord).where(
            LocalKpiRuleReviewRecord.tenant_id == tenant_id,
        ))
    }
    outcomes = list(db.scalars(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ).order_by(LocalKpiOutcomeRecord.created_at.desc(), LocalKpiOutcomeRecord.id.desc())))
    outcome_reviews = {
        item.outcome_id: item for item in db.scalars(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
        ))
    }
    for rule in rules:
        if _canonical_digest(rule.payload) != rule.rule_sha256:
            raise HTTPException(500, f"Local KPI rule integrity check failed for {rule.id}")
        review = rule_reviews.get(rule.id)
        if review and review.rule_sha256 != rule.rule_sha256:
            raise HTTPException(500, f"Local KPI rule review digest mismatch for {rule.id}")
    for outcome in outcomes:
        if _canonical_digest(outcome.payload) != outcome.outcome_sha256:
            raise HTTPException(500, f"Local KPI outcome integrity check failed for {outcome.id}")
        review = outcome_reviews.get(outcome.id)
        if review and review.outcome_sha256 != outcome.outcome_sha256:
            raise HTTPException(500, f"Local KPI outcome review digest mismatch for {outcome.id}")
    contracts = list(db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "LocalBenchmarkRun",
    ).order_by(PlatformContractRecord.created_at.desc(), PlatformContractRecord.id.desc()).limit(100)))
    benchmarks = []
    for row in contracts:
        if (
            _canonical_digest(row.contract_json) == row.sha256
            and verify_local_benchmark_contract(row.contract_json)
        ):
            benchmark = row.contract_json
            benchmarks.append({
                "id": row.id, "sha256": row.sha256,
                "run_id": benchmark["run_id"], "plan_ref": benchmark["plan_ref"],
                "selected_candidate_id": benchmark["selected_candidate_id"],
                "median_ms": benchmark["benchmark"]["median_ms"],
                "created_at": row.created_at.isoformat() if row.created_at else None,
            })
    followup_rows = list(db.scalars(select(PlatformContractRecord).where(
        PlatformContractRecord.tenant_id == tenant_id,
        PlatformContractRecord.contract_type == "AgentLocalKpiFollowupProposal",
    ).order_by(PlatformContractRecord.created_at.desc(), PlatformContractRecord.id.desc())))
    followup_proposals = []
    for proposal in followup_rows:
        outcome = _verified_followup_outcome(db, proposal, tenant_id)
        rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
        review = db.get(PlatformContractRecord, _followup_review_id(proposal.id))
        if review is not None:
            if (
                review.tenant_id != tenant_id or review.contract_type != "AgentLocalKpiFollowupReview"
                or _canonical_digest(review.contract_json) != review.sha256
                or review.contract_json.get("proposal_sha256") != proposal.sha256
                or review.contract_json.get("proposal_ref") != proposal.id
                or review.contract_json.get("outcome_ref") != proposal.contract_json.get("outcome_ref")
                or review.contract_json.get("outcome_sha256") != proposal.contract_json.get("outcome_sha256")
                or review.contract_json.get("reviewer_id") in {
                    proposal.contract_json.get("authored_by"),
                    outcome.payload.get("evaluator"), rule.authored_by,
                }
            ):
                raise HTTPException(500, f"Local KPI follow-up review integrity check failed for {proposal.id}")
            try:
                _validate_platform_contract(review.contract_json)
            except Exception as exc:
                raise HTTPException(500, f"Local KPI follow-up review contract is invalid for {proposal.id}") from exc
        followup_proposals.append(_serialize_followup_proposal(proposal, review))
    proposal_by_outcome = {item["outcome_ref"]: item for item in followup_proposals}
    runs = list(db.scalars(select(DepartmentRun).where(
        DepartmentRun.tenant_id == tenant_id,
        DepartmentRun.blueprint_id == "local-kpi-followup",
    ).order_by(DepartmentRun.created_at.desc())))
    for proposal in followup_proposals:
        run = next((candidate for candidate in runs if any(
            event.get("event_type") == "agent_local_kpi_followup"
            and event.get("proposal_ref") == proposal["id"]
            and event.get("proposal_sha256") == proposal["sha256"]
            for event in (candidate.events or [])
        )), None)
        proposal["agentos_run"] = None
        if run is not None:
            plan_record = db.get(PlatformContractRecord, f"agentos:local-kpi-followup-work-plan:{run.id}")
            human_gate = db.scalar(select(WorkNodeRecord).where(
                WorkNodeRecord.run_id == run.id, WorkNodeRecord.tenant_id == tenant_id,
                WorkNodeRecord.gate_type == "human",
            ))
            proposal["agentos_run"] = {
                "id": run.id, "status": run.status,
                "work_plan_sha256": plan_record.sha256 if plan_record else None,
                "human_gate_status": human_gate.status if human_gate else None,
            }
    return {
        "metric_scope": "tenant-private operational KPI; Fabric plan calculation only",
        "metric": "plan_evaluation_latency",
        "unit": "ms",
        "rules": [_serialize_rule(row, rule_reviews.get(row.id)) for row in rules],
        "benchmarks": benchmarks,
        "outcomes": [
            {**_serialize_outcome(row, outcome_reviews.get(row.id)),
             "follow_up_proposal": proposal_by_outcome.get(row.id)}
            for row in outcomes
        ],
        "follow_up_proposals": followup_proposals,
        "evidence_limits": [
            "Local planner timing is not target-model performance, hardware evidence, or a public Atlas KPI.",
            "Evaluations are private candidates and do not change a public watchlist status or claim.",
            "A breach remains pending human follow-up; this endpoint does not execute or deploy a plan.",
        ],
    }


@router.post("/rules", status_code=201)
def create_local_kpi_rule(body: LocalKpiRuleInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    now = datetime.now(timezone.utc).isoformat()
    rule_id = f"local-kpi-rule:{uuid4().hex}"
    rule = {
        "contract_type": "LocalKpiRule", "contract_version": "1.7.0",
        "id": rule_id, "created_at": now,
        "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id,
        "policy_id": "local-fabric-plan-latency-v1",
        "name": body.name.strip(),
        "metric": "plan_evaluation_latency",
        "scope": "fabric_plan_candidate_enumeration",
        "unit": "ms",
        "direction": "lower_is_better",
        "target_max_ms": body.target_max_ms,
        "breach_above_ms": body.breach_above_ms,
        "rationale": body.rationale.strip(),
        "authored_by": reviewer,
        "created_at": now,
        "claims_allowed": False,
    }
    _validate_platform_contract(rule)
    row = LocalKpiRuleRecord(
        id=rule_id, tenant_id=tenant_id,
        authored_by=reviewer, created_at=now, rule_sha256=_canonical_digest(rule), payload=rule,
    )
    db.add(row)
    db.commit()
    return _serialize_rule(row, None)


@router.post("/rules/{rule_id}/reviews", status_code=201)
def review_local_kpi_rule(rule_id: str, body: LocalKpiRuleReviewInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rule = db.scalar(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.id == rule_id, LocalKpiRuleRecord.tenant_id == tenant_id,
    ))
    if rule is None:
        raise HTTPException(404, "Unknown local KPI rule")
    if reviewer == rule.authored_by:
        raise HTTPException(403, "A different reviewer must approve the local KPI mapping")
    if _canonical_digest(rule.payload) != rule.rule_sha256:
        raise HTTPException(409, "Local KPI rule failed its stored digest check")
    existing = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == rule.id, LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if existing:
        if (
            existing.rule_sha256 == rule.rule_sha256
            and existing.reviewer == reviewer
            and existing.decision == body.decision
            and existing.rationale == body.rationale.strip()
        ):
            return _serialize_rule(rule, existing)
        raise HTTPException(409, "This local KPI rule already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review = LocalKpiRuleReviewRecord(
        id=f"local-kpi-rule-review:{uuid4().hex}", rule_id=rule.id, tenant_id=tenant_id,
        rule_sha256=rule.rule_sha256, decision=body.decision, reviewer=reviewer,
        rationale=body.rationale.strip(), created_at=now,
    )
    db.add(review)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI rule review conflicted; refresh and inspect the saved review") from exc
    return _serialize_rule(rule, review)


@router.post("/rules/{rule_id}/evaluate", status_code=201)
def evaluate_local_kpi_rule(rule_id: str, body: LocalKpiEvaluateInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    rule = db.scalar(select(LocalKpiRuleRecord).where(
        LocalKpiRuleRecord.id == rule_id, LocalKpiRuleRecord.tenant_id == tenant_id,
    ))
    if rule is None:
        raise HTTPException(404, "Unknown local KPI rule")
    review = db.scalar(select(LocalKpiRuleReviewRecord).where(
        LocalKpiRuleReviewRecord.rule_id == rule.id, LocalKpiRuleReviewRecord.tenant_id == tenant_id,
    ))
    if review is None or review.decision != "accept":
        raise HTTPException(409, "An independently accepted KPI mapping is required before evaluation")
    if reviewer == rule.authored_by:
        raise HTTPException(403, "The KPI rule author cannot run its evaluation")
    benchmark, contract = _verified_local_benchmark(db, body.benchmark_id, tenant_id)
    metric = contract["benchmark"]
    if (metric.get("metric"), metric.get("benchmark_scope"), metric.get("unit")) != (
        rule.payload["metric"], rule.payload["scope"], rule.payload["unit"],
    ):
        raise HTTPException(422, "Benchmark metric, scope, or unit does not match the reviewed KPI rule")
    existing = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.tenant_id == tenant_id,
        LocalKpiOutcomeRecord.request_key == body.request_key,
    ))
    if existing:
        if _canonical_digest(existing.payload) != existing.outcome_sha256:
            raise HTTPException(500, "Saved local KPI outcome failed its digest check")
        same = existing.rule_id == rule.id and existing.benchmark_id == benchmark.id
        if not same:
            raise HTTPException(409, "The evaluation request key was already used for another rule or benchmark")
        saved_review = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
            LocalKpiOutcomeReviewRecord.outcome_id == existing.id,
            LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
        ))
        return _serialize_outcome(existing, saved_review)

    value = metric["median_ms"]
    if not math.isfinite(value):
        raise HTTPException(409, "Benchmark median is not a finite value")
    target = rule.payload["target_max_ms"]
    breach = rule.payload["breach_above_ms"]
    state = "on_track" if value <= target else "watch" if value <= breach else "breach"
    now = datetime.now(timezone.utc).isoformat()
    outcome_id = f"local-kpi-outcome:{uuid4().hex}"
    payload = {
        "contract_type": "LocalKpiEvaluation", "contract_version": "1.7.0",
        "id": outcome_id, "created_at": now,
        "producer": {
            "system": "signal_desk", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id,
        "rule_ref": rule.id, "rule_sha256": rule.rule_sha256,
        "rule_review_ref": review.id,
        "benchmark_ref": benchmark.id, "benchmark_sha256": benchmark.sha256,
        "run_id": contract["run_id"], "plan_ref": contract["plan_ref"],
        "selected_candidate_id": contract["selected_candidate_id"],
        "metric": "plan_evaluation_latency", "scope": "fabric_plan_candidate_enumeration",
        "value": value, "unit": "ms", "target_max_ms": target,
        "breach_above_ms": breach, "state": state,
        "follow_up_state": "awaiting_human_followup" if state == "breach" else "none",
        "review_required": True, "evidence_class": "local_measured_unattested",
        "hardware_evidence": "unknown", "model_kpi_evidence": "unknown",
        "evaluator": reviewer, "request_key": body.request_key,
        "provider_calls": 0, "external_writes": 0,
        "execution_authorized": False, "deployment_authorized": False,
        "claims_allowed": False,
    }
    _validate_platform_contract(payload)
    outcome_sha256 = _canonical_digest(payload)
    row = LocalKpiOutcomeRecord(
        id=outcome_id, tenant_id=tenant_id, rule_id=rule.id, benchmark_id=benchmark.id,
        request_key=body.request_key, created_at=now, outcome_sha256=outcome_sha256,
        payload=payload,
    )
    db.add(row)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI evaluation conflicted; refresh and inspect the saved outcome") from exc
    return _serialize_outcome(row, None)


@router.post("/outcomes/{outcome_id}/reviews", status_code=201)
def review_local_kpi_outcome(outcome_id: str, body: LocalKpiOutcomeReviewInput, reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session)):
    tenant_id = atlas_principal_tenant(reviewer)
    outcome = db.scalar(select(LocalKpiOutcomeRecord).where(
        LocalKpiOutcomeRecord.id == outcome_id, LocalKpiOutcomeRecord.tenant_id == tenant_id,
    ))
    if outcome is None:
        raise HTTPException(404, "Unknown local KPI outcome")
    if reviewer == outcome.payload.get("evaluator"):
        raise HTTPException(403, "A different reviewer must review the KPI outcome")
    if body.decision == "accept_for_internal_followup" and outcome.payload.get("state") != "breach":
        raise HTTPException(422, "Only a verified KPI breach can be accepted for internal follow-up")
    if _canonical_digest(outcome.payload) != outcome.outcome_sha256:
        raise HTTPException(409, "Local KPI outcome failed its stored digest check")
    existing = db.scalar(select(LocalKpiOutcomeReviewRecord).where(
        LocalKpiOutcomeReviewRecord.outcome_id == outcome.id,
        LocalKpiOutcomeReviewRecord.tenant_id == tenant_id,
    ))
    if existing:
        if (
            existing.outcome_sha256 == outcome.outcome_sha256
            and existing.reviewer == reviewer
            and existing.decision == body.decision
            and existing.rationale == body.rationale.strip()
        ):
            proposal = db.get(PlatformContractRecord, _followup_proposal_id(outcome.id))
            if body.decision == "accept_for_internal_followup" and proposal is None:
                raise HTTPException(500, "Accepted local KPI breach is missing its durable follow-up proposal")
            return {
                **_serialize_outcome(outcome, existing),
                "follow_up_proposal": (
                    _serialize_followup_proposal(proposal, db.get(PlatformContractRecord, _followup_review_id(proposal.id)))
                    if proposal else None
                ),
            }
        raise HTTPException(409, "This local KPI outcome already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review = LocalKpiOutcomeReviewRecord(
        id=f"local-kpi-outcome-review:{uuid4().hex}", outcome_id=outcome.id,
        tenant_id=tenant_id, outcome_sha256=outcome.outcome_sha256,
        decision=body.decision, reviewer=reviewer, rationale=body.rationale.strip(), created_at=now,
    )
    db.add(review)
    proposal = None
    if body.decision == "accept_for_internal_followup":
        proposal_contract = {
            "contract_type": "AgentLocalKpiFollowupProposal", "contract_version": "1.8.0",
            "id": _followup_proposal_id(outcome.id), "created_at": now,
            "producer": {
                "system": "agentos", "version": "1.0.0",
                "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
                "revision": _producer_revision(),
            },
            "tenant_id": tenant_id, "source_run_id": outcome.payload["run_id"],
            "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
            "rule_ref": outcome.payload["rule_ref"], "rule_sha256": outcome.payload["rule_sha256"],
            "benchmark_ref": outcome.payload["benchmark_ref"], "benchmark_sha256": outcome.payload["benchmark_sha256"],
            "authored_by": reviewer,
            "objective": "Investigate the local Fabric planner latency breach with a fresh, bounded sample set.",
            "proposed_steps": [
                "repeat_five_sample_local_planner_benchmark",
                "compare_median_and_sample_spread_to_pinned_breach",
                "return_threshold_or_workflow_changes_for_operator_review",
            ],
            "state": "awaiting_independent_review", "review_required": True,
            "scope": "tenant_local_fabric_plan_candidate_enumeration_only",
            "evidence_class": "local_measured_unattested", "hardware_evidence": "unknown",
            "model_kpi_evidence": "unknown", "provider_calls": 0, "external_writes": 0,
            "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
        }
        _validate_platform_contract(proposal_contract)
        proposal = PlatformContractRecord(
            id=proposal_contract["id"], run_id=outcome.payload["run_id"], tenant_id=tenant_id,
            contract_type=proposal_contract["contract_type"],
            sha256=_canonical_digest(proposal_contract), contract_json=proposal_contract,
        )
        db.add(proposal)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Local KPI outcome review conflicted; refresh and inspect the saved outcome") from exc
    return {
        **_serialize_outcome(outcome, review),
        "follow_up_proposal": _serialize_followup_proposal(proposal, None) if proposal else None,
    }


@router.post("/follow-ups/{proposal_id}/reviews", status_code=201)
def review_local_kpi_followup(
    proposal_id: str, body: LocalKpiOutcomeReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")), db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    proposal = db.get(PlatformContractRecord, proposal_id)
    if proposal is None or proposal.tenant_id != tenant_id or proposal.contract_type != "AgentLocalKpiFollowupProposal":
        raise HTTPException(404, "Unknown tenant-local AgentOS follow-up proposal")
    if _canonical_digest(proposal.contract_json) != proposal.sha256:
        raise HTTPException(409, "AgentOS follow-up proposal failed its stored digest check")
    outcome = _verified_followup_outcome(db, proposal, tenant_id)
    rule = db.get(LocalKpiRuleRecord, outcome.payload.get("rule_ref"))
    if reviewer in {proposal.contract_json.get("authored_by"), outcome.payload.get("evaluator"), rule.authored_by}:
        raise HTTPException(403, "A different reviewer must review the AgentOS follow-up proposal")
    review_id = _followup_review_id(proposal.id)
    existing = db.get(PlatformContractRecord, review_id)
    if existing is not None:
        saved = existing.contract_json
        if (
            existing.tenant_id == tenant_id and existing.contract_type == "AgentLocalKpiFollowupReview"
            and _canonical_digest(saved) == existing.sha256
            and saved.get("proposal_sha256") == proposal.sha256
            and saved.get("reviewer_id") == reviewer
            and saved.get("decision") == body.decision
            and saved.get("rationale") == body.rationale.strip()
        ):
            return _serialize_followup_proposal(proposal, existing)
        raise HTTPException(409, "This AgentOS follow-up proposal already has an append-only review")
    now = datetime.now(timezone.utc).isoformat()
    review_contract = {
        "contract_type": "AgentLocalKpiFollowupReview", "contract_version": "1.8.0",
        "id": review_id, "created_at": now,
        "producer": {
            "system": "agentos", "version": "1.0.0",
            "repository": "https://github.com/mehtama1234/frontier-signal-atlas",
            "revision": _producer_revision(),
        },
        "tenant_id": tenant_id, "proposal_ref": proposal.id, "proposal_sha256": proposal.sha256,
        "outcome_ref": outcome.id, "outcome_sha256": outcome.outcome_sha256,
        "decision": body.decision, "rationale": body.rationale.strip(), "reviewer_id": reviewer,
        "execution_authorized": False, "deployment_authorized": False, "claims_allowed": False,
    }
    _validate_platform_contract(review_contract)
    review = PlatformContractRecord(
        id=review_id, run_id=proposal.run_id, tenant_id=tenant_id,
        contract_type=review_contract["contract_type"],
        sha256=_canonical_digest(review_contract), contract_json=review_contract,
    )
    db.add(review)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "AgentOS follow-up review conflicted; refresh and inspect the saved review") from exc
    return _serialize_followup_proposal(proposal, review)
