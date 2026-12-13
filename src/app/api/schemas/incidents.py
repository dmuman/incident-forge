import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.domain.incidents import IncidentSeverity, IncidentStatus


class CreateIncidentRequest(BaseModel):
    title: str = Field(min_length=3, max_length=255)
    description: str = Field(min_length=5)
    severity: IncidentSeverity = IncidentSeverity.MEDIUM
    service_name: str = Field(min_length=2, max_length=100)


class IncidentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    title: str
    description: str
    severity: IncidentSeverity
    status: IncidentStatus
    service_name: str
    created_at: datetime.datetime
    updated_at: datetime.datetime
