import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.risk_score import RiskScore


class RiskScoreRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(
        self,
        entity_id: uuid.UUID,
        entity_type: str,
        score: float,
        level: str,
        factors: dict,
    ) -> RiskScore:
        rs = RiskScore(
            entity_id=entity_id,
            entity_type=entity_type,
            score=score,
            level=level,
            factors_json=factors,
        )
        self._db.add(rs)
        await self._db.commit()
        await self._db.refresh(rs)
        return rs

    async def get_latest_for_entity(self, entity_id: uuid.UUID) -> RiskScore | None:
        result = await self._db.execute(
            select(RiskScore)
            .where(RiskScore.entity_id == entity_id)
            .order_by(RiskScore.computed_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def list_for_entity(self, entity_id: uuid.UUID, limit: int = 10) -> list[RiskScore]:
        result = await self._db.execute(
            select(RiskScore)
            .where(RiskScore.entity_id == entity_id)
            .order_by(RiskScore.computed_at.desc())
            .limit(limit)
        )
        return list(result.scalars().all())
