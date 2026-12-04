import re
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints, field_validator


def _require_github_pull_request(url: HttpUrl) -> HttpUrl:
    if url.host != "github.com" or not re.fullmatch(r"/[^/]+/[^/]+/pull/[1-9][0-9]*/?", url.path):
        raise ValueError("pull_request_url must identify a GitHub pull request")
    return url


class Update(BaseModel):
    status: Literal["on_track", "watch"]
    rationale: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class WatchlistEvaluate(BaseModel):
    signal_id: str
    status: Literal["watching", "confirmed", "falsified", "inconclusive"]
    observed_value: float = Field(allow_inf_nan=False)
    unit: str = Field(min_length=1, max_length=80)
    evidence: str = Field(min_length=1, max_length=4000)
    evaluator: str = Field(min_length=1, max_length=200)
    source_url: HttpUrl
    notes: str | None = None


class MeaningReviewInput(BaseModel):
    theme_id: str
    decision: Literal["accept", "revise", "reject"]
    reviewer: str | None = None
    rationale: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
    disproof_verified: bool = False


class PublicationCheck(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=160)]
    conclusion: Literal["success", "failure", "pending", "skipped"]
    url: HttpUrl | None = None


class PublicationReportedEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["publication_reported"]
    idempotency_key: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    base_revision: str = Field(pattern="^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
    branch: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=240)]
    commit: str = Field(pattern="^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
    changed_paths: list[Annotated[str, StringConstraints(min_length=1, max_length=300)]] = Field(min_length=1, max_length=100)
    validation_checks: list[PublicationCheck] = Field(min_length=1, max_length=30)
    pull_request_url: HttpUrl | None = None
    published: bool

    @field_validator("changed_paths")
    @classmethod
    def paths_are_repository_relative(cls, paths: list[str]) -> list[str]:
        from pathlib import PurePosixPath

        for path in paths:
            value = PurePosixPath(path)
            if value.is_absolute() or ".." in value.parts or "\\" in path:
                raise ValueError("changed_paths must be safe repository-relative paths")
        if len(paths) != len(set(paths)):
            raise ValueError("changed_paths must be unique")
        return paths

    @field_validator("pull_request_url")
    @classmethod
    def github_pull_request_url(cls, url: HttpUrl | None) -> HttpUrl | None:
        return None if url is None else _require_github_pull_request(url)


class PublicationChecksReportedEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["checks_observed"]
    idempotency_key: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    pull_request_url: HttpUrl
    head_sha: str = Field(pattern="^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
    conclusion: Literal["success", "failure", "pending"]
    checks: list[PublicationCheck] = Field(min_length=1, max_length=100)

    @field_validator("pull_request_url")
    @classmethod
    def github_pull_request_url(cls, url: HttpUrl) -> HttpUrl:
        return _require_github_pull_request(url)


class GitHubChecksVerifiedEvent(BaseModel):
    model_config = ConfigDict(extra="forbid")
    event_type: Literal["github_checks_verified"]
    idempotency_key: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]


PublicationOutboxEventInput = Annotated[
    Union[PublicationReportedEvent, PublicationChecksReportedEvent, GitHubChecksVerifiedEvent],
    Field(discriminator="event_type"),
]

