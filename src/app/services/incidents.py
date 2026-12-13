from uuid import UUID

from app.domain.incidents import Incident, IncidentCreate, IncidentNotFoundError, IncidentRepository


class IncidentService:
    def __init__(self, repo: IncidentRepository):
        self._repo = repo

    async def create_incident(self, data: IncidentCreate) -> Incident:
        return await self._repo.create(data)

    async def get_incident(self, incident_id: UUID) -> Incident:
        result = await self._repo.get_by_id(incident_id)

        if result is not None:
            return result
        else:
            raise IncidentNotFoundError(f"Incident with ID '{incident_id}' not found.")

    async def list_incidents(self, limit: int = 20) -> list[Incident]:
        return await self._repo.list_recent(limit=limit)
