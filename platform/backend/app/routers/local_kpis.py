"""Tenant-private review and evaluation of local AgentOS operational KPIs."""
from __future__ import annotations

import hashlib  # noqa: F401
import json  # noqa: F401
import logging
import math  # noqa: F401
import time  # noqa: F401
from datetime import datetime, timezone  # noqa: F401
from uuid import NAMESPACE_URL, uuid4, uuid5  # noqa: F401

from fastapi import APIRouter, Depends, HTTPException  # noqa: F401
from pydantic import BaseModel, Field
from sqlalchemy import select  # noqa: F401
from sqlalchemy.exc import IntegrityError  # noqa: F401

from ..db.local_kpis_models import (  # noqa: F401
    LOCAL_KPI_INTERPRETATION_POLICY_V1,
    LocalKpiLabProvenanceLinkRecord,
    LocalKpiOutcomeRecord,
    LocalKpiOutcomeReviewRecord,
    LocalKpiRuleRecord,
    LocalKpiRuleReviewRecord,
    _reject_delete,
    _reject_update,
)
from ..db.models import (  # noqa: F401
    AgentRunJobRecord,
    DepartmentRun,
    LabAuditReviewDecisionRecord,
    LabAuditReviewPacketRecord,
    PlatformContractRecord,
    WorkNodeRecord,
    verified_agent_run_event_records,
    verified_agent_run_events,
)
from ..db.session import session
from ..schemas.agents import LocalKpiMeasurementAuthorizationInput
from ..schemas.fabric import ClusterPlanRequest  # noqa: F401
from ..schemas.local_kpis import (
    LocalKpiEvaluateInput,
    LocalKpiOutcomeReviewInput,
    LocalKpiReplanDecisionInput,
    LocalKpiReplanFabricMeasurementAuthorizationInput,
    LocalKpiReplanFabricPlanInput,
    LocalKpiReplanFabricPlanReviewInput,
    LocalKpiReplanFabricSimulationAuthorizationInput,
    LocalKpiRuleInput,
    LocalKpiRuleReviewInput,
)
from ..services.agent_dag import (  # noqa: F401
    _current_local_kpi_followup_context,
    _producer_revision,
    _validate_platform_contract,
)
from ..services.fabric_router import plan_cluster  # noqa: F401
from ..services.lab_audit_verifier import verify as verify_lab_audit  # noqa: F401
from ..services.local_benchmark import benchmark_plan_evaluation, verify_local_benchmark_contract  # noqa: F401
from ..services.local_kpis_replan_service import (
    authorize_and_measure_local_kpi_replan_fabric_service,
    authorize_and_run_local_kpi_replan_fabric_simulation_service,
    create_local_kpi_replan_fabric_plan_service,
    review_local_kpi_replan_decision_service,
    review_local_kpi_replan_fabric_plan_service,
)
from ..services.local_kpis_service import (  # noqa: F401
    _canonical_digest,
    _classify_local_kpi_value,
    _followup_measurement_records,
    _followup_proposal_id,
    _followup_resolution_id,
    _followup_review_id,
    _local_kpi_outcome_integrity_valid,
    _outcome_reopening_id,
    _outcome_replan_decision_id,
    _record_reopening_for_accepted_breach,
    _reopening_for_trigger,
    _replan_fabric_measurement_auth_id,
    _replan_fabric_measurement_id,
    _replan_fabric_measurement_summary_id,
    _replan_fabric_plan_id,
    _replan_fabric_review_id,
    _replan_fabric_simulation_auth_id,
    _replan_fabric_simulation_id,
    _replayed_replan_fabric_scenario,
    _require_verified_outcome_evaluator,
    _serialize_followup_proposal,
    _serialize_outcome,
    _serialize_rule,
    _verified_followup_outcome,
    _verified_followup_resolution,
    _verified_kpi_interpretation,
    _verified_kpi_outcome_reopening,
    _verified_local_benchmark,
    _verified_local_kpi_replan_decision,
    _verified_local_kpi_replan_fabric_plan,
    _verified_local_kpi_replan_simulation,
    _verified_repeat_measurement_for_outcome,
    authorize_and_measure_local_kpi_followup_service,
    create_local_kpi_rule_service,
    evaluate_local_kpi_rule_service,
    link_lab_packet_to_local_kpi_outcome_service,
    list_local_kpis_service,
    review_local_kpi_followup_service,
    review_local_kpi_outcome_service,
    review_local_kpi_rule_service,
)
from ..services.reviewer_auth import atlas_principal_tenant, require_atlas_capability
from .agents import AgentPlanReviewDecisionRecord  # noqa: F401

router = APIRouter(prefix="/operations/local-kpis")
logger = logging.getLogger(__name__)


class LocalKpiLabProvenanceInput(BaseModel):
    packet_id: str = Field(min_length=1, max_length=200)


@router.post("/follow-ups/{proposal_id}/replan-decisions", status_code=201)
def review_local_kpi_replan_decision(
    proposal_id: str,
    body: LocalKpiReplanDecisionInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return review_local_kpi_replan_decision_service(db, proposal_id, body, reviewer, tenant_id)


@router.post("/follow-ups/{proposal_id}/replan-fabric-plans", status_code=201)
def create_local_kpi_replan_fabric_plan(
    proposal_id: str,
    body: LocalKpiReplanFabricPlanInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return create_local_kpi_replan_fabric_plan_service(db, proposal_id, body, reviewer, tenant_id)


@router.post("/follow-ups/{proposal_id}/replan-fabric-plan-reviews", status_code=201)
def review_local_kpi_replan_fabric_plan(
    proposal_id: str,
    body: LocalKpiReplanFabricPlanReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return review_local_kpi_replan_fabric_plan_service(db, proposal_id, body, reviewer, tenant_id)


@router.post("/follow-ups/{proposal_id}/replan-fabric-simulations", status_code=201)
def authorize_and_run_local_kpi_replan_fabric_simulation(
    proposal_id: str,
    body: LocalKpiReplanFabricSimulationAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return authorize_and_run_local_kpi_replan_fabric_simulation_service(db, proposal_id, body, reviewer, tenant_id)


@router.post("/follow-ups/{proposal_id}/replan-fabric-measurements", status_code=201)
def authorize_and_measure_local_kpi_replan_fabric(
    proposal_id: str,
    body: LocalKpiReplanFabricMeasurementAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    """Measure the local planner only after a separate, digest-pinned reviewer authorization."""
    tenant_id = atlas_principal_tenant(reviewer)
    return authorize_and_measure_local_kpi_replan_fabric_service(
        db, proposal_id, body, reviewer, tenant_id, benchmark_fn=benchmark_plan_evaluation,
    )


@router.post("/follow-ups/{proposal_id}/measurements", status_code=201)
def authorize_and_measure_local_kpi_followup(
    proposal_id: str,
    body: LocalKpiMeasurementAuthorizationInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    """Record a distinct measurement authorization, then run the five-sample local adapter once."""
    tenant_id = atlas_principal_tenant(reviewer)
    return authorize_and_measure_local_kpi_followup_service(
        db, proposal_id, body, reviewer, tenant_id, benchmark_fn=benchmark_plan_evaluation,
    )


@router.get("")
def list_local_kpis(
    reviewer: str = Depends(require_atlas_capability("operations.read")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return list_local_kpis_service(db, tenant_id)


@router.post("/outcomes/{outcome_id}/lab-provenance-links", status_code=201)
def link_lab_packet_to_local_kpi_outcome(
    outcome_id: str,
    body: LocalKpiLabProvenanceInput,
    actor: str = Depends(require_atlas_capability("operations.manage")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(actor)
    return link_lab_packet_to_local_kpi_outcome_service(db, outcome_id, body.packet_id, actor, tenant_id)


@router.post("/rules", status_code=201)
def create_local_kpi_rule(
    body: LocalKpiRuleInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return create_local_kpi_rule_service(db, body, reviewer, tenant_id)


@router.post("/rules/{rule_id}/reviews", status_code=201)
def review_local_kpi_rule(
    rule_id: str,
    body: LocalKpiRuleReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return review_local_kpi_rule_service(db, rule_id, body, reviewer, tenant_id)


@router.post("/rules/{rule_id}/evaluate", status_code=201)
def evaluate_local_kpi_rule(
    rule_id: str,
    body: LocalKpiEvaluateInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return evaluate_local_kpi_rule_service(db, rule_id, body, reviewer, tenant_id)


@router.post("/outcomes/{outcome_id}/reviews", status_code=201)
def review_local_kpi_outcome(
    outcome_id: str,
    body: LocalKpiOutcomeReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return review_local_kpi_outcome_service(db, outcome_id, body, reviewer, tenant_id)


@router.post("/follow-ups/{proposal_id}/reviews", status_code=201)
def review_local_kpi_followup(
    proposal_id: str,
    body: LocalKpiOutcomeReviewInput,
    reviewer: str = Depends(require_atlas_capability("agent.approve")),
    db=Depends(session),
):
    tenant_id = atlas_principal_tenant(reviewer)
    return review_local_kpi_followup_service(db, proposal_id, body, reviewer, tenant_id)
