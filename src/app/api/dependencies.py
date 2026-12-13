from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.db.incident_repo import PostgresIncidentRepository
from app.services.incidents import IncidentService


async def get_db_session(request: Request) -> AsyncIterator[AsyncSession]:
    """
    Provide a session for the request.
    """
    async with request.app.state.session_factory() as session:
        yield session


def get_incident_service(
    session: Annotated[AsyncSession, Depends(get_db_session)],
) -> IncidentService:
    return IncidentService(PostgresIncidentRepository(session))
