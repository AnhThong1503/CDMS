from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import emulator
from app.db import create_tables
from app.routes import polling, queries, webhook


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="CDMS", lifespan=lifespan)
app.include_router(webhook.router)
app.include_router(queries.router)
app.include_router(emulator.router)
app.include_router(polling.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
