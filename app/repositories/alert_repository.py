import uuid
from datetime import UTC, datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.alert import Alert
from app.schemas.alert import AlertFilter


class AlertRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(
        self,
        risk_score_id: uuid.UUID,
        entity_id: uuid.UUID,
        message: str,
        severity: str,
    ) -> Alert:
        alert = Alert(
            risk_score_id=risk_score_id,
            entity_id=entity_id,
            message=message,
            severity=severity,
        )
        self._db.add(alert)
        await self._db.commit()
        await self._db.refresh(alert)
        return alert

    async def list_filtered(self, filters: AlertFilter) -> list[Alert]:
        query = select(Alert)
        if filters.entity_id:
            query = query.where(Alert.entity_id == filters.entity_id)
        if filters.severity:
            query = query.where(Alert.severity == filters.severity)
        if filters.is_resolved is not None:
            query = query.where(Alert.is_resolved == filters.is_resolved)
        query = query.order_by(Alert.created_at.desc())
        result = await self._db.execute(query)
        return list(result.scalars().all())

    async def resolve(self, alert_id: uuid.UUID) -> Alert | None:
        await self._db.execute(
            update(Alert)
            .where(Alert.id == alert_id)
            .values(is_resolved=True, resolved_at=datetime.now(UTC))
        )
        await self._db.commit()
        result = await self._db.execute(select(Alert).where(Alert.id == alert_id))
        return result.scalar_one_or_none()
