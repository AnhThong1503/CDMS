from fastapi import APIRouter, Depends
from sqlalchemy import Engine

from app.db import get_engine
from app.ingestion import IngestResult, ingest_product
from app.schemas import ProductPayload

router = APIRouter(prefix="/api/v1", tags=["Webhook"])


@router.post("/webhook", response_model=IngestResult)
def receive_webhook(
    payload: ProductPayload, engine: Engine = Depends(get_engine)
) -> IngestResult:
    return ingest_product(engine, payload, "webhook")
