import httpx
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import Engine

from app.db import get_engine
from app.polling import poll_once

router = APIRouter(prefix="/api/v1/admin", tags=["Admin"])


@router.post("/poll-once")
def poll_now(engine: Engine = Depends(get_engine)) -> dict[str, int]:
    try:
        return poll_once(engine)
    except httpx.HTTPError as exc:
        raise HTTPException(status_code=502, detail=f"Source failed: {exc}") from exc
