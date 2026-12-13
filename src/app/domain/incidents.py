import datetime
from dataclasses import dataclass
from enum import StrEnum
from typing import Protocol
from uuid import UUID


class IncidentSeverity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class IncidentStatus(StrEnum):
    OPEN = "open"
    INVESTIGATING = "investigating"
    RESOLVED = "resolved"


@dataclass(frozen=True)
class IncidentCreate:
    title: str
    description: str
    severity: IncidentSeverity
    service_name: str


@dataclass(frozen=True)
class Incident:
    id: UUID
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    service_name: str
    created_at: datetime.datetime
    updated_at: datetime.datetime


class IncidentNotFoundError(Exception):
    pass



class IncidentRepository(Protocol):
    async def create(self, data: IncidentCreate) -> Incident: ...
    async def get_by_id(self, incident_id: UUID) -> Incident | None: ...
    async def list_recent(self, limit: int = 20) -> list[Incident]: ...
