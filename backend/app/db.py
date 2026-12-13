"""SQLAlchemy engine, session factory and declarative base."""

from __future__ import annotations

import os
from collections.abc import Iterator
from contextlib import contextmanager
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Declarative base shared by the models and the Alembic metadata."""


def database_url() -> str:
    """Read the database URL from the environment.

    The URL is never hard coded: CI provides it through the DATABASE_URL
    environment variable pointing at the PostgreSQL service container.
    """
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise RuntimeError("DATABASE_URL is not set in the environment")
    return url


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Return the cached engine bound to the current environment."""
    return create_engine(database_url(), pool_pre_ping=True, future=True)


@contextmanager
def session_scope() -> Iterator[Session]:
    """Provide a transactional session scope."""
    factory = sessionmaker(bind=get_engine(), expire_on_commit=False, future=True)
    session = factory()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def get_session() -> Iterator[Session]:
    """FastAPI dependency yielding a request scoped session."""
    factory = sessionmaker(bind=get_engine(), expire_on_commit=False, future=True)
    with factory() as session:
        yield session
