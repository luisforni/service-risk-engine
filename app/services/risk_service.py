from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.alert_repository import AlertRepository
from app.repositories.risk_score_repository import RiskScoreRepository
from app.schemas.risk_score import RiskScoreRequest, RiskScoreResponse
from app.strategies.amount_strategy import AmountStrategy
from app.strategies.composite_strategy import CompositeStrategy
from app.strategies.pattern_strategy import PatternStrategy
from app.strategies.base import ScoringContext
from app.strategies.velocity_strategy import VelocityStrategy


class RiskService:
    """
    Orchestrates the risk scoring pipeline.

    Uses CompositeStrategy with three injected strategies:
    - VelocityStrategy (weight 0.35)
    - AmountStrategy (weight 0.40)
    - PatternStrategy (weight 0.25)
    """

    def __init__(self) -> None:
        self._composite = CompositeStrategy(
            strategies=[VelocityStrategy(), AmountStrategy(), PatternStrategy()]
        )

    async def evaluate(self, request: RiskScoreRequest, db: AsyncSession) -> RiskScoreResponse:
        context = ScoringContext(
            entity_id=str(request.entity_id),
            entity_type=request.entity_type,
            transactions=request.transactions,
        )

        score, level, factors = self._composite.score(context)

        score_repo = RiskScoreRepository(db)
        risk_score = await score_repo.create(
            entity_id=request.entity_id,
            entity_type=request.entity_type,
            score=score,
            level=level,
            factors=factors,
        )

        if level in ("high", "critical"):
            alert_repo = AlertRepository(db)
            severity = "critical" if level == "critical" else "warning"
            message = (
                f"Risk level '{level}' detected for {request.entity_type} "
                f"{request.entity_id}. Score: {score:.3f}. "
                f"Review transaction patterns immediately."
            )
            await alert_repo.create(
                risk_score_id=risk_score.id,
                entity_id=request.entity_id,
                message=message,
                severity=severity,
            )

        return RiskScoreResponse(
            id=risk_score.id,
            entity_id=risk_score.entity_id,
            entity_type=risk_score.entity_type,
            score=risk_score.score,
            level=risk_score.level,
            factors=risk_score.factors_json,
            computed_at=risk_score.computed_at,
        )
