"""Pydantic schemas used by the HTTP API."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class MembershipSpaceCreate(BaseModel):
    """Payload accepted when registering a member enterprise space."""

    org_id: uuid.UUID
    site_id: uuid.UUID
    name: str = Field(min_length=1, max_length=200)
    created_by: uuid.UUID | None = None


class MembershipSpaceRead(BaseModel):
    """Representation of a member enterprise space."""

    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    org_id: uuid.UUID
    site_id: uuid.UUID
    name: str
    status: str
    created_at: datetime
    deleted_at: datetime | None = None
