import pytest
from sqlalchemy import delete

from app.config import get_settings
from app.domain.incidents import IncidentCreate, IncidentSeverity
from app.infrastructure.db.incident_repo import PostgresIncidentRepository
from app.infrastructure.db.models import IncidentModel
from app.infrastructure.db.session import create_engine, create_session_factory


@pytest.mark.integration
async def test_postgres_incident_repo_roundtrip() -> None:
    engine = create_engine(get_settings().database_url)
    session_factory = create_session_factory(engine)
    try:
        async with session_factory() as session:
            repo = PostgresIncidentRepository(session)
            created = await repo.create(
                IncidentCreate(
                    title="psql_test",
                    description="psql_test",
                    severity=IncidentSeverity.LOW,
                    service_name="psql_test",
                )
            )
            try:
                fetched = await repo.get_by_id(created.id)
                assert fetched is not None
                assert fetched.title == "psql_test"
                assert fetched.description == "psql_test"
                assert fetched.severity == IncidentSeverity.LOW
                assert fetched.service_name == "psql_test"
                assert created.created_at.tzinfo is not None
            finally:
                await session.execute(delete(IncidentModel).where(IncidentModel.id == created.id))
                await session.commit()
    finally:
        await engine.dispose()
