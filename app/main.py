import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import emulator
from app.config import settings
from app.db import create_tables
from app.routes import polling, queries, upload, webhook
from app.scheduler import create_scheduler

logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    scheduler = create_scheduler() if settings.polling_enabled else None
    if scheduler:
        scheduler.start()
    yield
    if scheduler:
        # wait=False: do not block shutdown on a poll that is still running
        scheduler.shutdown(wait=False)


app = FastAPI(title="CDMS", lifespan=lifespan)
app.include_router(webhook.router)
app.include_router(queries.router)
app.include_router(emulator.router)
app.include_router(polling.router)
app.include_router(upload.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
