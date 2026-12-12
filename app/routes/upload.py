from fastapi import APIRouter, Depends, HTTPException, UploadFile
from pydantic import ValidationError
from sqlalchemy import Engine

from app.db import get_engine
from app.excel import ExcelError, read_rows
from app.ingestion import ingest_product
from app.schemas import ProductPayload

router = APIRouter(prefix="/api/v1", tags=["Excel"])

MAX_BYTES = 5 * 1024 * 1024


# A normal "def" on purpose: FastAPI runs it in a thread, so slow file and
# database work does not freeze the other requests.
@router.post("/upload")
def upload_excel(file: UploadFile, engine: Engine = Depends(get_engine)) -> dict:
    if not (file.filename or "").lower().endswith(".xlsx"):
        raise HTTPException(status_code=400, detail="Only .xlsx files are accepted")

    content = file.file.read(MAX_BYTES + 1)
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=413, detail="File is larger than 5 MB")

    try:
        rows = read_rows(content)
    except ExcelError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    counts = {"NEW": 0, "UPDATED": 0, "UNCHANGED": 0}
    row_errors = []
    for number, raw in rows:
        try:
            payload = ProductPayload.model_validate(raw)
        except ValidationError as exc:
            errors = [f"{e['loc'][0]}: {e['msg']}" for e in exc.errors()]
            row_errors.append({"row": number, "errors": errors})
            continue
        counts[ingest_product(engine, payload, "excel").status] += 1

    return {"counts": counts, "row_errors": row_errors}
