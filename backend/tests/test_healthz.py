"""Smoke tests for the liveness and readiness endpoints."""

from __future__ import annotations

from fastapi.testclient import TestClient

from app.config import get_settings


def test_healthz_reports_ok(client: TestClient) -> None:
    """The liveness probe answers with status ok."""
    response = client.get("/healthz")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["service"] == get_settings().app_name


def test_healthz_reports_the_configured_environment(client: TestClient) -> None:
    """The liveness probe echoes the APP_ENV value."""
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["env"] == get_settings().app_env


def test_readyz_checks_the_database(client: TestClient) -> None:
    """The readiness probe reaches PostgreSQL through the service container."""
    response = client.get("/readyz")

    assert response.status_code == 200
    body = response.json()
    assert body["database"] == "ok"


def test_readyz_reports_the_cache_state(client: TestClient) -> None:
    """The readiness probe reports the Redis state without failing hard."""
    response = client.get("/readyz")

    assert response.status_code == 200
    assert response.json()["cache"] in {"ok", "unavailable"}
