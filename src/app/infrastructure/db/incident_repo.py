from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.incidents import Incident, IncidentCreate, IncidentSeverity, IncidentStatus
from app.infrastructure.db.models import IncidentModel


class PostgresIncidentRepository:
    def __init__(self, session: AsyncSession):
        self._session = session

    async def create(self, data: IncidentCreate) -> Incident:
        model = IncidentModel(
            title=data.title,
            description=data.description,
            severity=data.severity,
            service_name=data.service_name,
        )
        self._session.add(model)
        await self._session.commit()
        await self._session.refresh(model)

        return self._to_domain(model)

    async def get_by_id(self, incident_id: UUID) -> Incident | None:
        result = await self._session.get(IncidentModel, incident_id)

        if not result:
            return None

        return self._to_domain(result)

    async def list_recent(self, limit: int = 20) -> list[Incident]:
        result = await self._session.execute(
            select(IncidentModel).order_by(IncidentModel.created_at.desc()).limit(limit)
        )

        return [self._to_domain(model) for model in result.scalars().all()]

    def _to_domain(self, model: IncidentModel) -> Incident:
        return Incident(
            id=model.id,
            title=model.title,
            description=model.description,
            severity=IncidentSeverity(model.severity),
            status=IncidentStatus(model.status),
            service_name=model.service_name,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )
