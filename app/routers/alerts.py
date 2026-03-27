import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.alert_repository import AlertRepository
from app.schemas.alert import AlertFilter, AlertRead

router = APIRouter(prefix="/alerts", tags=["alerts"])


@router.get("/", response_model=list[AlertRead])
async def list_alerts(
    entity_id: uuid.UUID | None = None,
    severity: str | None = None,
    is_resolved: bool | None = None,
    db: AsyncSession = Depends(get_db),
) -> list[AlertRead]:
    repo = AlertRepository(db)
    filters = AlertFilter(entity_id=entity_id, severity=severity, is_resolved=is_resolved)
    alerts = await repo.list_filtered(filters)
    return [AlertRead.model_validate(a) for a in alerts]


@router.patch("/{alert_id}/resolve", response_model=AlertRead)
async def resolve_alert(
    alert_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> AlertRead:
    repo = AlertRepository(db)
    alert = await repo.resolve(alert_id)
    if not alert:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Alert not found")
    return AlertRead.model_validate(alert)
