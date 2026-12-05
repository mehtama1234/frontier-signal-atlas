from pydantic import BaseModel, Field


class Launch(BaseModel):
    blueprint_id: str
    decision_run_id: str | None = Field(default=None, min_length=1, max_length=200)
    replan_sample_id: str | None = Field(default=None, min_length=1, max_length=160)
    inject_failure_on_node: str | None = None
    source_text: str | None = None
    router_mode: str = "local_replay"
    input_contract: dict | None = None
    max_verifier_steps: int | None = Field(default=None, ge=1, le=5)
    max_provider_calls_per_run: int | None = Field(default=None, ge=1, le=4)
    max_run_wall_time_seconds: int = Field(default=120, ge=1, le=300)
    fabric_agent_budget: dict | None = None
