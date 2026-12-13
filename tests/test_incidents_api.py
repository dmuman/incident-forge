import datetime
from collections.abc import AsyncIterator
from uuid import UUID, uuid4

import pytest
from fastapi import status
from httpx import ASGITransport, AsyncClient

from app.api.dependencies import get_incident_service
from app.domain.incidents import Incident, IncidentCreate, IncidentStatus
from app.main import create_app
from app.services.incidents import IncidentService


class FakeIncidentRepository:
    def __init__(self) -> None:
        self._store: dict[UUID, Incident] = {}

    async def create(self, data: IncidentCreate) -> Incident:
        now = datetime.datetime.now(datetime.UTC)
        incident = Incident(
            id=uuid4(),
            title=data.title,
            description=data.description,
            severity=data.severity,
            status=IncidentStatus.OPEN,
            service_name=data.service_name,
            created_at=now,
            updated_at=now,
        )
        self._store[incident.id] = incident

        return incident

    async def get_by_id(self, incident_id: UUID) -> Incident | None:
        return self._store.get(incident_id)

    async def list_recent(self, limit: int = 20) -> list[Incident]:
        return sorted(self._store.values(), key=lambda incident: incident.created_at, reverse=True)[
            :limit
        ]


@pytest.fixture
async def client() -> AsyncIterator[AsyncClient]:
    app = create_app()
    service = IncidentService(FakeIncidentRepository())
    app.dependency_overrides[get_incident_service] = lambda: service
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as ac:
        yield ac

    app.dependency_overrides.clear()


async def test_health_returns_ok(client: AsyncClient) -> None:
    response = await client.get("/health")
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == {"status": "ok"}


async def test_create_and_get_incident(client: AsyncClient) -> None:
    response_post = await client.post(
        "/api/v1/incidents",
        json={
            "title": "test",
            "description": "test_test",
            "severity": "low",
            "service_name": "test",
        },
    )
    assert response_post.status_code == status.HTTP_201_CREATED, response_post.text
    incident_id = response_post.json()["id"]

    response_get = await client.get(f"/api/v1/incidents/{incident_id}")
    assert response_get.status_code == status.HTTP_200_OK
    assert response_get.json() == response_post.json()


async def test_get_incident_not_found_returns_404(client: AsyncClient) -> None:
    response = await client.get(f"/api/v1/incidents/{uuid4()}")
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_create_incident_validation_error_returns_422(client: AsyncClient) -> None:
    response = await client.post("/api/v1/incidents", json={"title": "a"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


async def test_list_recent_incidents_respects_limit(client: AsyncClient) -> None:
    for i in range(3):
        await client.post(
            "/api/v1/incidents",
            json={
                "title": f"test-{i}",
                "description": f"test-{i}",
                "severity": "low",
                "service_name": "test",
            },
        )

    response = await client.get("/api/v1/incidents?limit=2")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) == 2
