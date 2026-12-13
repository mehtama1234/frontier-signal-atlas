"""Pydantic input schemas for tenant-private local KPI routes."""
from __future__ import annotations

from pydantic import BaseModel, Field, model_validator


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
    decision: str = Field(pattern="^(accept_for_internal_followup|accept_as_resolved|request_revision|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanDecisionInput(BaseModel):
    decision: str = Field(pattern="^(accept_replan|request_more_evidence|reject)$")
    comparison: str = Field(min_length=20, max_length=2000)
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricPlanInput(BaseModel):
    seq_len: int = Field(default=2048, ge=1, le=262144)
    batch_size: int = Field(default=8, ge=1, le=8192)
    output_tokens: int = Field(default=128, ge=1, le=32768)
    ttft_sla_ms: float = Field(default=3000.0, gt=0, allow_inf_nan=False)
    tpot_sla_ms: float = Field(default=50.0, gt=0, allow_inf_nan=False)
    rl_rollout_fraction: float = Field(default=0.25, ge=0, le=1, allow_inf_nan=False)
    reward_noise: float = Field(default=0.0, ge=0, le=1, allow_inf_nan=False)
    device_memory_gb: float = Field(default=80.0, gt=0, le=512, allow_inf_nan=False)


class LocalKpiReplanFabricPlanReviewInput(BaseModel):
    decision: str = Field(pattern="^(accept_plan_meaning|request_revision|reject)$")
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricSimulationAuthorizationInput(BaseModel):
    selected_candidate_id: str = Field(min_length=1, max_length=160)
    rationale: str = Field(min_length=10, max_length=2000)


class LocalKpiReplanFabricMeasurementAuthorizationInput(BaseModel):
    rationale: str = Field(min_length=10, max_length=2000)
