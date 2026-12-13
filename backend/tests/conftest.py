"""Shared pytest fixtures for the sample backend test suite."""

from __future__ import annotations

import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import text

from app.db import get_engine
from app.main import app


@pytest.fixture(scope="session", autouse=True)
def prepared_database() -> None:
    """Make sure the schema exists before the tests run.

    The CI pipeline runs `alembic upgrade head` before pytest; this fixture
    only verifies that the migration produced the expected table so that a
    missing migration fails loudly instead of silently.
    """
    engine = get_engine()
    with engine.connect() as connection:
        rows = connection.execute(
            text("SELECT tablename FROM pg_tables WHERE schemaname = 'public'")
        )
        names = {row[0] for row in rows}
    assert (
        "membership_spaces" in names
    ), "the membership_spaces table is missing: run `alembic upgrade head` before pytest"


@pytest.fixture()
def client() -> TestClient:
    """Provide a TestClient bound to the ASGI application."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture()
def cache_url() -> str:
    """Expose the configured Redis URL to the tests."""
    return os.environ.get("REDIS_URL", "")
