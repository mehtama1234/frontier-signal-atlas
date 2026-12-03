from fastapi import APIRouter, Depends
from sqlalchemy import select

from ..db.session import session

router = APIRouter()


@router.get("/health")
def health(db=Depends(session)):
    db.execute(select(1))
    return {"status": "ok"}
