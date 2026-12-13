"""End to end tests for the sample member enterprise space resource."""

from __future__ import annotations

import uuid

from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db import session_scope
from app.models import MembershipSpace


def _payload(name: str = "Northwind Materials") -> dict[str, object]:
    """Build a fictional member enterprise payload."""
    return {
        "org_id": str(uuid.uuid4()),
        "site_id": str(uuid.uuid4()),
        "name": name,
        "created_by": str(uuid.uuid4()),
    }


def test_create_space_returns_201(client: TestClient) -> None:
    """Creating a member enterprise space returns the created record."""
    response = client.post("/spaces", json=_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["name"] == "Northwind Materials"
    assert body["status"] == "active"
    assert uuid.UUID(body["id"])


def test_create_space_rejects_an_empty_name(client: TestClient) -> None:
    """The schema rejects a blank member enterprise name."""
    response = client.post("/spaces", json=_payload(name=""))

    assert response.status_code == 422


def test_list_spaces_returns_the_created_record(client: TestClient) -> None:
    """The listing endpoint exposes the record written by the test."""
    created = client.post("/spaces", json=_payload("Harbour Logistics")).json()

    response = client.get("/spaces")

    assert response.status_code == 200
    ids = [item["id"] for item in response.json()]
    assert created["id"] in ids


def test_get_space_by_id(client: TestClient) -> None:
    """A single member enterprise space can be fetched by its identifier."""
    created = client.post("/spaces", json=_payload("Cedar Analytics")).json()

    response = client.get("/spaces/" + created["id"])

    assert response.status_code == 200
    assert response.json()["id"] == created["id"]


def test_get_unknown_space_returns_404(client: TestClient) -> None:
    """An unknown identifier yields a 404 error."""
    response = client.get("/spaces/" + str(uuid.uuid4()))

    assert response.status_code == 404


def test_row_is_persisted_with_the_convention_columns() -> None:
    """The stored row carries the platform convention columns."""
    created_id = uuid.uuid4()
    org_id = uuid.uuid4()
    site_id = uuid.uuid4()

    with session_scope() as session:
        session.add(
            MembershipSpace(
                id=created_id,
                org_id=org_id,
                site_id=site_id,
                name="Willow Textiles",
                created_by=uuid.uuid4(),
            )
        )

    with session_scope() as session:
        stored = session.get(MembershipSpace, created_id)
        assert stored is not None
        assert stored.org_id == org_id
        assert stored.site_id == site_id
        assert stored.status == "active"
        assert stored.created_at is not None
        assert stored.deleted_at is None

        statement = select(MembershipSpace).where(MembershipSpace.id == created_id)
        assert session.scalars(statement).one().name == "Willow Textiles"
