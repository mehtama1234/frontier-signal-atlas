from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")
    database_url: str = "sqlite:///./signal_desk.db"
    signal_desk_backup_key: str | None = None
    signal_desk_backup_keyring_json: str | None = None
    signal_desk_backup_active_key_id: str | None = None
    github_webhook_secret: str | None = None
    github_webhook_repository: str = "mehtama1234/frontier-signal-atlas"
    lab_worker_url: str | None = None
    lab_worker_token: str | None = None
    lab_execution_concurrency_limit: int = Field(default=1, ge=1, le=2)
    agentos_operator_token: str | None = None
    fabric_agent_budget_hmac_secret: str | None = None
    reviewer_tokens_json: str | None = None
    atlas_access_policy_json: str | None = None
    allow_unauthenticated_reviewer_actions: bool = False
    agentos_global_concurrency_limit: int = Field(default=1, ge=1, le=64)
    agentos_tenant_concurrency_limit: int | None = Field(default=None, ge=1, le=64)
    repos_root: Path = next(
        (
            parent.parent
            for parent in Path(__file__).resolve().parents
            if parent.name == "frontier-signal-atlas"
        ),
        Path("/repos"),
    )


settings = Settings()
