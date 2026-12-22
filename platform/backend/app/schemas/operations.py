"""Pydantic input schemas for tenant-scoped operational and lab audit routes."""
from __future__ import annotations

from pydantic import BaseModel, Field, StrictBool


class LabReplayRequest(BaseModel):
    acknowledge_possible_duplicate: StrictBool


class LabAuditPacketUpload(BaseModel):
    archive: dict


class LabAuditPacketReview(BaseModel):
    decision: str = Field(pattern="^(accept_for_internal_review|request_changes)$")
    rationale: str = Field(min_length=12, max_length=2000)
