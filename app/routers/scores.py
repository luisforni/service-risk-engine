import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.risk_score_repository import RiskScoreRepository
from app.schemas.risk_score import RiskScoreRequest, RiskScoreResponse
from app.services.risk_service import RiskService

router = APIRouter(prefix="/scores", tags=["scores"])
_risk_service = RiskService()


@router.post("/", response_model=RiskScoreResponse, status_code=status.HTTP_201_CREATED)
async def evaluate_risk(
    request: RiskScoreRequest,
    db: AsyncSession = Depends(get_db),
) -> RiskScoreResponse:
    return await _risk_service.evaluate(request, db)


@router.get("/{entity_id}", response_model=RiskScoreResponse | None)
async def get_latest_score(
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> RiskScoreResponse | None:
    repo = RiskScoreRepository(db)
    rs = await repo.get_latest_for_entity(entity_id)
    if not rs:
        return None
    return RiskScoreResponse(
        id=rs.id,
        entity_id=rs.entity_id,
        entity_type=rs.entity_type,
        score=rs.score,
        level=rs.level,
        factors=rs.factors_json,
        computed_at=rs.computed_at,
    )


@router.get("/{entity_id}/history", response_model=list[RiskScoreResponse])
async def get_score_history(
    entity_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> list[RiskScoreResponse]:
    repo = RiskScoreRepository(db)
    scores = await repo.list_for_entity(entity_id)
    return [
        RiskScoreResponse(
            id=rs.id,
            entity_id=rs.entity_id,
            entity_type=rs.entity_type,
            score=rs.score,
            level=rs.level,
            factors=rs.factors_json,
            computed_at=rs.computed_at,
        )
        for rs in scores
    ]
