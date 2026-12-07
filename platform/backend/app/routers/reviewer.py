"""Authenticated reviewer identity endpoint for the Studio client."""

from fastapi import APIRouter, Depends

from ..config import settings
from ..services.reviewer_auth import (
    atlas_principal_capabilities,
    atlas_principal_tenant,
    authenticated_reviewer,
)

router = APIRouter(prefix="/reviewer")


@router.get("/identity")
def identity(reviewer: str = Depends(authenticated_reviewer)):
    # Keep the shell's access summary aligned with the same configured policy
    # used for authorization. Legacy tokens do not have an Atlas capability
    # profile, and local demo auth must not imply one.
    capabilities = None if settings.allow_unauthenticated_reviewer_actions else atlas_principal_capabilities(reviewer)
    return {
        "reviewer_id": reviewer,
        "tenant_id": atlas_principal_tenant(reviewer),
        "atlas_capabilities": sorted(capabilities) if capabilities is not None else None,
    }
