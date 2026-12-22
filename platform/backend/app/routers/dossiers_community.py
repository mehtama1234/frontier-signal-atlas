"""Zero-Background 20-Field Dossiers, Cloud Workspace Sync, Community Clarity Flags & Enterprise Export API."""
from __future__ import annotations

from datetime import datetime, timezone
from functools import lru_cache
import json
from pathlib import Path
from typing import Literal
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, HTTPException, Query, Request
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db.models import (
    CommunityAnnotation,
    CommunityClarityFlag,
    CommunityWorkspaceItem,
    ExportKitAudit,
)
from ..db.session import ROOT, session

router = APIRouter()

ENTERPRISE_TIERS = [
    {
        "id": "community",
        "name": "Community",
        "priceMonthlyUsd": 0,
        "summary": "All 20 plain-English field dossiers, 93 subtopic briefs, 7 interactive labs, and community clarity flags.",
        "features": [
            "All 20 zero-background field dossiers (problem, 5-Why, SOTA, 3-5 yr horizon, commercial map)",
            "7 interactive zero-GPU browser calculators & 9,497 source-checked numbers",
            "Public Clarity Flagging & claim-anchored community discussion",
        ],
    },
    {
        "id": "pro",
        "name": "Researcher & Founder Pro",
        "priceMonthlyUsd": 49,
        "summary": "Unlimited print-ready PDF whitepapers, 16:9 presentation decks, cloud-synced study desk, and JSON API access.",
        "features": [
            "Print-ready PDF whitepapers & 16:9 speaker-scripted slide decks for all 20 fields",
            "Cloud-synced workspace highlights, custom notes & multi-device role switcher",
            "Weekly frontier change alerts when a 3-5 year milestone or verified number shifts",
        ],
    },
    {
        "id": "enterprise",
        "name": "Enterprise & Investor Team",
        "priceMonthlyUsd": 399,
        "summary": "Shared multi-tenant workspaces, SSO/SAML, custom-branded client decks, audit logs, and dedicated sandboxed labs.",
        "features": [
            "Multi-tenant team workspaces with RBAC, OIDC/SAML SSO & immutable export audit logs",
            "Custom-branded executive whitepapers, board packets & shareable client brief links",
            "Private company/market data overlays & dedicated API rate-limit SLA",
        ],
    },
]


@lru_cache(maxsize=1)
def _load_dossiers_payload() -> dict:
    candidates = [
        ROOT / "data" / "field-dossiers.json",
        Path(__file__).resolve().parents[4] / "data" / "field-dossiers.json",
    ]
    for path in candidates:
        if path.exists():
            return json.loads(path.read_text(encoding="utf-8"))
    return {"schemaVersion": 1, "totalFields": 0, "totalSubtopicsLinked": 0, "pillars": [], "fields": []}


def _actor_and_tenant(request: Request, x_tenant_id: str | None) -> tuple[str, str]:
    actor = getattr(request.state, "reviewer_id", None) or "anonymous"
    tenant = (x_tenant_id or "tenant:default").strip() or "tenant:default"
    return actor, tenant


class WorkspaceUpsertIn(BaseModel):
    item_kind: Literal["field", "concept", "subtopic", "kit"] = "field"
    target_id: str = Field(min_length=1, max_length=240)
    note: str = Field(default="", max_length=4000)
    role_lens: Literal["reader", "investor", "engineer"] = "reader"


class ClarityFlagIn(BaseModel):
    field_id: str = Field(min_length=1, max_length=160)
    section_key: str = Field(min_length=1, max_length=80)
    flagged_phrase: str = Field(min_length=1, max_length=240)
    suggested_plain_wording: str = Field(default="", max_length=2000)


class AnnotationIn(BaseModel):
    field_id: str = Field(min_length=1, max_length=160)
    anchor_key: str = Field(default="general", min_length=1, max_length=120)
    kind: Literal["question", "evidence", "disproof", "commercial_note"] = "evidence"
    body: str = Field(min_length=3, max_length=4000)
    source_url: str | None = Field(default=None, max_length=500)


class ExportAuditIn(BaseModel):
    kit_kind: Literal["field_whitepaper", "field_deck", "master_whitepaper", "investor_deck", "keynote_deck"]
    target_id: str = Field(min_length=1, max_length=160)
    format: Literal["pdf", "html", "markdown", "json"] = "pdf"
    branding_org: str | None = Field(default=None, max_length=200)


@router.get("/dossiers")
def list_field_dossiers(
    pillar: str | None = Query(default=None),
    wall: str | None = Query(default=None),
    q: str | None = Query(default=None),
) -> dict:
    payload = _load_dossiers_payload()
    fields = list(payload.get("fields") or [])
    if pillar:
        fields = [f for f in fields if f.get("pillar", "").lower() == pillar.strip().lower()]
    if wall:
        fields = [f for f in fields if f.get("primaryWall", "").lower() == wall.strip().lower()]
    if q:
        needle = q.strip().lower()
        fields = [
            f for f in fields
            if needle in f.get("plainTitle", "").lower()
            or needle in f.get("oneLinePromise", "").lower()
            or needle in f.get("problemSolved", "").lower()
            or needle in f.get("id", "").lower()
        ]
    return {
        "schemaVersion": payload.get("schemaVersion", 1),
        "totalFields": len(fields),
        "totalCatalogFields": payload.get("totalFields", len(fields)),
        "pillars": payload.get("pillars", []),
        "fields": fields,
    }


@router.get("/dossiers/{field_key}")
def get_field_dossier(field_key: str) -> dict:
    payload = _load_dossiers_payload()
    norm = field_key.strip().lower()
    for field in payload.get("fields") or []:
        if field.get("id", "").lower() == norm or field.get("slug", "").lower() == norm:
            return field
    raise HTTPException(status_code=404, detail=f"Field dossier not found: {field_key}")


@router.get("/community/tiers")
def list_enterprise_tiers() -> dict:
    return {"tiers": ENTERPRISE_TIERS}


@router.get("/community/workspace")
def list_workspace_items(
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    actor, tenant = _actor_and_tenant(request, x_tenant_id)
    rows = db.scalars(
        select(CommunityWorkspaceItem)
        .where(CommunityWorkspaceItem.tenant_id == tenant)
        .order_by(CommunityWorkspaceItem.updated_at.desc())
    ).all()
    return {
        "actor": actor,
        "tenantId": tenant,
        "items": [
            {
                "id": r.id,
                "item_kind": r.item_kind,
                "target_id": r.target_id,
                "note": r.note,
                "role_lens": r.role_lens,
                "principal_id": r.principal_id,
                "updated_at": r.updated_at.isoformat(),
            }
            for r in rows
        ],
    }


@router.post("/community/workspace", status_code=201)
def upsert_workspace_item(
    body: WorkspaceUpsertIn,
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    actor, tenant = _actor_and_tenant(request, x_tenant_id)
    now = datetime.now(timezone.utc)
    existing = db.scalar(
        select(CommunityWorkspaceItem).where(
            CommunityWorkspaceItem.principal_id == actor,
            CommunityWorkspaceItem.tenant_id == tenant,
            CommunityWorkspaceItem.item_kind == body.item_kind,
            CommunityWorkspaceItem.target_id == body.target_id,
        )
    )
    if existing:
        existing.note = body.note
        existing.role_lens = body.role_lens
        existing.updated_at = now
        row = existing
    else:
        row = CommunityWorkspaceItem(
            id=str(uuid4()),
            principal_id=actor,
            tenant_id=tenant,
            item_kind=body.item_kind,
            target_id=body.target_id,
            note=body.note,
            role_lens=body.role_lens,
            updated_at=now,
        )
        db.add(row)
    db.commit()
    return {
        "id": row.id,
        "item_kind": row.item_kind,
        "target_id": row.target_id,
        "note": row.note,
        "role_lens": row.role_lens,
        "tenantId": tenant,
        "updated_at": row.updated_at.isoformat(),
    }


@router.delete("/community/workspace/{item_id}")
def delete_workspace_item(
    item_id: str,
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    _, tenant = _actor_and_tenant(request, x_tenant_id)
    row = db.scalar(
        select(CommunityWorkspaceItem).where(
            CommunityWorkspaceItem.id == item_id,
            CommunityWorkspaceItem.tenant_id == tenant,
        )
    )
    if not row:
        raise HTTPException(status_code=404, detail="Workspace item not found")
    db.delete(row)
    db.commit()
    return {"deleted": item_id}


@router.get("/community/clarity-flags")
def list_clarity_flags(
    field_id: str | None = Query(default=None),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    tenant = (x_tenant_id or "tenant:default").strip() or "tenant:default"
    stmt = select(CommunityClarityFlag).where(CommunityClarityFlag.tenant_id == tenant)
    if field_id:
        stmt = stmt.where(CommunityClarityFlag.field_id == field_id)
    rows = db.scalars(stmt.order_by(CommunityClarityFlag.created_at.desc())).all()
    return {
        "flags": [
            {
                "id": r.id,
                "field_id": r.field_id,
                "section_key": r.section_key,
                "flagged_phrase": r.flagged_phrase,
                "suggested_plain_wording": r.suggested_plain_wording,
                "reporter_id": r.reporter_id,
                "status": r.status,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.post("/community/clarity-flags", status_code=201)
def create_clarity_flag(
    body: ClarityFlagIn,
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    actor, tenant = _actor_and_tenant(request, x_tenant_id)
    row = CommunityClarityFlag(
        id=str(uuid4()),
        field_id=body.field_id,
        section_key=body.section_key,
        flagged_phrase=body.flagged_phrase,
        suggested_plain_wording=body.suggested_plain_wording,
        reporter_id=actor,
        tenant_id=tenant,
        status="open",
        created_at=datetime.now(timezone.utc),
    )
    db.add(row)
    db.commit()
    return {
        "id": row.id,
        "field_id": row.field_id,
        "section_key": row.section_key,
        "flagged_phrase": row.flagged_phrase,
        "suggested_plain_wording": row.suggested_plain_wording,
        "status": row.status,
        "created_at": row.created_at.isoformat(),
    }


@router.get("/community/annotations")
def list_annotations(
    field_id: str | None = Query(default=None),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    tenant = (x_tenant_id or "tenant:default").strip() or "tenant:default"
    stmt = select(CommunityAnnotation).where(CommunityAnnotation.tenant_id == tenant)
    if field_id:
        stmt = stmt.where(CommunityAnnotation.field_id == field_id)
    rows = db.scalars(stmt.order_by(CommunityAnnotation.created_at.desc())).all()
    return {
        "annotations": [
            {
                "id": r.id,
                "field_id": r.field_id,
                "anchor_key": r.anchor_key,
                "kind": r.kind,
                "body": r.body,
                "source_url": r.source_url,
                "author_id": r.author_id,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.post("/community/annotations", status_code=201)
def create_annotation(
    body: AnnotationIn,
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    actor, tenant = _actor_and_tenant(request, x_tenant_id)
    row = CommunityAnnotation(
        id=str(uuid4()),
        field_id=body.field_id,
        anchor_key=body.anchor_key,
        kind=body.kind,
        body=body.body,
        source_url=body.source_url,
        author_id=actor,
        tenant_id=tenant,
        created_at=datetime.now(timezone.utc),
    )
    db.add(row)
    db.commit()
    return {
        "id": row.id,
        "field_id": row.field_id,
        "anchor_key": row.anchor_key,
        "kind": row.kind,
        "body": row.body,
        "source_url": row.source_url,
        "author_id": row.author_id,
        "created_at": row.created_at.isoformat(),
    }


@router.get("/community/exports")
def list_export_audits(
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    tenant = (x_tenant_id or "tenant:default").strip() or "tenant:default"
    rows = db.scalars(
        select(ExportKitAudit)
        .where(ExportKitAudit.tenant_id == tenant)
        .order_by(ExportKitAudit.created_at.desc())
    ).all()
    return {
        "exports": [
            {
                "id": r.id,
                "kit_kind": r.kit_kind,
                "target_id": r.target_id,
                "format": r.format,
                "branding_org": r.branding_org,
                "actor_id": r.actor_id,
                "created_at": r.created_at.isoformat(),
            }
            for r in rows
        ]
    }


@router.post("/community/exports", status_code=201)
def log_export_audit(
    body: ExportAuditIn,
    request: Request,
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-ID"),
    db: Session = Depends(session),
) -> dict:
    actor, tenant = _actor_and_tenant(request, x_tenant_id)
    row = ExportKitAudit(
        id=str(uuid4()),
        kit_kind=body.kit_kind,
        target_id=body.target_id,
        format=body.format,
        branding_org=body.branding_org,
        actor_id=actor,
        tenant_id=tenant,
        created_at=datetime.now(timezone.utc),
    )
    db.add(row)
    db.commit()
    return {
        "id": row.id,
        "kit_kind": row.kit_kind,
        "target_id": row.target_id,
        "format": row.format,
        "branding_org": row.branding_org,
        "created_at": row.created_at.isoformat(),
    }
