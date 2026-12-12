from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.db import create_tables
from app.routes import webhook


@asynccontextmanager
async def lifespan(app: FastAPI):
    create_tables()
    yield


app = FastAPI(title="CDMS", lifespan=lifespan)
app.include_router(webhook.router)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
