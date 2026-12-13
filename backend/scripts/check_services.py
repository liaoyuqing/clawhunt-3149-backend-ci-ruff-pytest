"""Verify that the CI service containers are reachable before the tests run.

The GitHub Actions service containers publish a health check; this script is
the explicit second gate: it fails fast when PostgreSQL or Redis is not ready.
"""

from __future__ import annotations

import os

import psycopg
import redis


def psycopg_url() -> str:
    """Return the DATABASE_URL in a form psycopg understands.

    The application uses the SQLAlchemy dialect form
    postgresql+psycopg://..., while psycopg only understands postgresql://....
    The driver suffix is stripped here so both components share one variable.
    """
    url = os.environ["DATABASE_URL"].strip()
    for prefix in ("postgresql+psycopg://", "postgres+psycopg://"):
        if url.startswith(prefix):
            return "postgresql://" + url[len(prefix) :]
    return url


def check_postgres() -> str:
    """Connect to PostgreSQL and return the server version."""
    with psycopg.connect(psycopg_url(), connect_timeout=10) as connection:
        row = connection.execute("SELECT version()").fetchone()
    version = str(row[0]).split(",")[0] if row else "unknown"
    print(f"postgres: {version}")
    return version


def check_redis() -> str:
    """Connect to Redis and return the server version."""
    client = redis.Redis.from_url(os.environ["REDIS_URL"], socket_connect_timeout=10)
    try:
        pong = client.ping()
        info = client.info("server")
    finally:
        client.close()
    version = str(info.get("redis_version", "unknown"))
    print(f"redis: {version} ping={pong}")
    return version


def main() -> int:
    """Check both services and return the process exit code."""
    try:
        check_postgres()
        check_redis()
    except Exception as error:  # noqa: BLE001 - the CI output must name the failure
        print(f"FAIL: a service container is not ready: {error}")
        return 1
    print("PASS: the PostgreSQL and Redis service containers are reachable")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
