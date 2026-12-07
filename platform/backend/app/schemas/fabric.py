from typing import Literal

from pydantic import BaseModel, Field


class Workload(BaseModel):
    batch_size: int = Field(default=8, ge=1, le=8192)
    seq_len: int = Field(default=2048, ge=1, le=262144)
    kv_compression: Literal["mha", "gqa", "mla"] = "gqa"
    precision: Literal["bf16", "fp8"] = "bf16"
    disaggregate: bool = True
    eagle3_enabled: bool = True


class KL(BaseModel):
    beta: float = Field(default=0.55, ge=0.01, le=5)
    kl_steps: list[float] = Field(min_length=1, max_length=1000)
    reward_noise: float = Field(default=0, ge=0, le=1)


class SpeculativeWorkload(BaseModel):
    draft_model: Literal["0.5B", "1.5B"] = "0.5B"
    target_model: Literal["7B"] = "7B"
    draft_k: int = Field(default=4, ge=1, le=32)
    acceptance_alpha: float = Field(default=0.7, ge=0.0, le=0.99)
    prompt_tokens: int = Field(default=508, ge=1, le=262144)
    output_tokens: int = Field(default=128, ge=1, le=32768)
    kv_prefix_share: float = Field(default=0.5, ge=0.0, le=0.95)
    precision: Literal["q4_k_m", "bf16", "fp8"] = "q4_k_m"


class AgentOSBudgetPolicyRequest(BaseModel):
    """Explicit operator policy; Fabric simulation values do not set these limits."""
    workflow_ref: Literal["research-paper-to-mml"]
    router_mode: Literal["llamacpp_http", "openai_compat"]
    max_provider_calls_per_run: int = Field(ge=1, le=4)
    provider_request_timeout_seconds: int = Field(default=10, ge=1, le=10)
    max_run_wall_time_seconds: int = Field(default=120, ge=1, le=300)


class ClusterPlanRequest(BaseModel):
    seq_len: int = Field(default=2048, ge=1, le=262144)
    batch_size: int = Field(default=8, ge=1, le=8192)
    output_tokens: int = Field(default=128, ge=1, le=32768)
    ttft_sla_ms: float = Field(default=3000.0, gt=0)
    tpot_sla_ms: float = Field(default=50.0, gt=0)
    rl_rollout_fraction: float = Field(default=0.25, ge=0.0, le=1.0)
    reward_noise: float = Field(default=0.0, ge=0.0, le=1.0)
    agent_os_budget_policy: AgentOSBudgetPolicyRequest | None = None


class PlanReviewContractRequest(BaseModel):
    theme_id: str = Field(min_length=1, max_length=256)
    batch_size: int = Field(default=8, ge=1, le=8192)
    seq_len: int = Field(default=2048, ge=1, le=262144)
    kv_compression: Literal["mha", "gqa", "mla"] = "gqa"
    precision: Literal["bf16", "fp8"] = "bf16"
    disaggregate: bool = True
    eagle3_enabled: bool = True
    output_tokens: int = Field(default=128, ge=1, le=32768)
    ttft_sla_ms: float = Field(default=3000.0, gt=0)
    tpot_sla_ms: float = Field(default=50.0, gt=0)
    rl_rollout_fraction: float = Field(default=0.25, ge=0.0, le=1.0)
    reward_noise: float = Field(default=0.0, ge=0.0, le=1.0)
