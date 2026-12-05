"""Authenticated reviewer identity endpoint for the Studio client."""

from fastapi import APIRouter, Depends

from ..services.reviewer_auth import authenticated_reviewer

router = APIRouter(prefix="/reviewer")


@router.get("/identity")
def identity(reviewer: str = Depends(authenticated_reviewer)):
    return {"reviewer_id": reviewer}
