"""Minimal HTTP API: liveness, readiness and the sample resource."""

from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select, text
from sqlalchemy.orm import Session

from app.cache import CacheClient
from app.config import get_settings
from app.db import get_session
from app.models import MembershipSpace
from app.schemas import MembershipSpaceCreate, MembershipSpaceRead

router = APIRouter()

SessionDep = Annotated[Session, Depends(get_session)]


@router.get("/healthz")
def healthz() -> dict[str, str]:
    """Liveness probe: answers as long as the process is serving."""
    settings = get_settings()
    return {"status": "ok", "service": settings.app_name, "env": settings.app_env}


@router.get("/readyz")
def readyz(session: SessionDep) -> dict[str, str]:
    """Readiness probe: checks the database and the cache service."""
    session.execute(text("SELECT 1"))
    cache_ok = CacheClient().ping()
    return {
        "status": "ok" if cache_ok else "degraded",
        "database": "ok",
        "cache": "ok" if cache_ok else "unavailable",
    }


@router.post("/spaces", response_model=MembershipSpaceRead, status_code=status.HTTP_201_CREATED)
def create_space(payload: MembershipSpaceCreate, session: SessionDep) -> MembershipSpace:
    """Register a member enterprise space."""
    space = MembershipSpace(**payload.model_dump())
    session.add(space)
    session.commit()
    session.refresh(space)
    return space


@router.get("/spaces", response_model=list[MembershipSpaceRead])
def list_spaces(session: SessionDep) -> list[MembershipSpace]:
    """List the member enterprise spaces of the current tenant."""
    statement = select(MembershipSpace).where(MembershipSpace.deleted_at.is_(None))
    return list(session.scalars(statement))


@router.get("/spaces/{space_id}", response_model=MembershipSpaceRead)
def get_space(space_id: uuid.UUID, session: SessionDep) -> MembershipSpace:
    """Return a single member enterprise space."""
    space = session.get(MembershipSpace, space_id)
    if space is None:
        raise HTTPException(status_code=404, detail="membership space not found")
    return space
