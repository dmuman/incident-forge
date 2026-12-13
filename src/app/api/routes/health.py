from typing import Annotated

import structlog
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.dependencies import get_db_session

router = APIRouter(tags=["health"])

logger = structlog.get_logger()


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/ready")
async def ready(session: Annotated[AsyncSession, Depends(get_db_session)]) -> dict[str, str]:
    try:
        _ = await session.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.error("database_unavailable", error=str(exc))
        raise HTTPException(status_code=503, detail="Database unavailable") from exc

    return {"status": "ready", "database": "ok"}
