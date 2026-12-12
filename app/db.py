from collections.abc import Iterator

from fastapi import Depends
from sqlalchemy import Engine
from sqlmodel import Session, SQLModel, create_engine

from app import models  # noqa: F401  (importing registers the tables)
from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)


def create_tables() -> None:
    SQLModel.metadata.create_all(engine)


def get_engine() -> Engine:
    return engine


def get_session(db_engine: Engine = Depends(get_engine)) -> Iterator[Session]:
    with Session(db_engine) as session:
        yield session
