from typing import Annotated
from uuid import UUID

import structlog
from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.dependencies import get_incident_service
from app.api.schemas.incidents import CreateIncidentRequest, IncidentResponse
from app.domain.incidents import IncidentCreate, IncidentNotFoundError
from app.services.incidents import IncidentService

router = APIRouter(prefix="/api/v1/incidents", tags=["incidents"])

logger = structlog.get_logger()

IncidentServiceDep = Annotated[IncidentService, Depends(get_incident_service)]


@router.post("", status_code=status.HTTP_201_CREATED, response_model=IncidentResponse)
async def create_incident(
    payload: CreateIncidentRequest, service: IncidentServiceDep
) -> IncidentResponse:
    data = IncidentCreate(**payload.model_dump())
    incident = await service.create_incident(data)
    logger.info("incident_created", incident_id=str(incident.id), severity=incident.severity)
    
    return IncidentResponse.model_validate(incident)


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(incident_id: UUID, service: IncidentServiceDep) -> IncidentResponse:
    try:
        incident = await service.get_incident(incident_id)
    except IncidentNotFoundError as exc:
        logger.error("incident_not_found", incident_id=str(incident_id))
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    return IncidentResponse.model_validate(incident)


@router.get("", response_model=list[IncidentResponse])
async def list_recent_incidents(
    service: IncidentServiceDep, limit: Annotated[int, Query(ge=1, le=100)] = 20
) -> list[IncidentResponse]:
    incidents = await service.list_incidents(limit=limit)
    return [IncidentResponse.model_validate(item) for item in incidents]
