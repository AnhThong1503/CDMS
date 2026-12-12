"""Shared test setup. Tests use a separate database: cdms_test."""

import os

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel, create_engine

from app.db import get_engine
from app.main import app

TEST_DATABASE_URL = os.getenv(
    "TEST_DATABASE_URL",
    "postgresql+psycopg://cdms:cdms@localhost:5432/cdms_test",
)


@pytest.fixture
def engine():
    # Safety: the next lines DELETE all tables, so only allow a *_test database.
    assert TEST_DATABASE_URL.endswith("_test"), "not a test database"
    test_engine = create_engine(TEST_DATABASE_URL)
    SQLModel.metadata.drop_all(test_engine)
    SQLModel.metadata.create_all(test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def client(engine):
    app.dependency_overrides[get_engine] = lambda: engine
    # No "with" block, so startup code (and later the scheduler) does not run.
    yield TestClient(app)
    app.dependency_overrides.clear()
