from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(extra="ignore")
    database_url: str = "sqlite:///./signal_desk.db"
    github_webhook_secret: str | None = None
    github_webhook_repository: str = "mehtama1234/frontier-signal-atlas"
    agentos_operator_token: str | None = None
    fabric_agent_budget_hmac_secret: str | None = None
    repos_root: Path = next(
        (
            parent.parent
            for parent in Path(__file__).resolve().parents
            if parent.name == "frontier-signal-atlas"
        ),
        Path("/repos"),
    )


settings = Settings()
