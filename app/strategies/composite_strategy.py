from app.core.config import settings
from app.strategies.base import RiskScoringStrategy, ScoringContext


def _determine_level(score: float) -> str:
    if score >= 0.85:
        return "critical"
    if score >= settings.RISK_HIGH_THRESHOLD:
        return "high"
    if score >= settings.RISK_MEDIUM_THRESHOLD:
        return "medium"
    return "low"


class CompositeStrategy:
    """
    Runs all registered strategies and computes a weighted average score.

    This is both a Composite (runs multiple strategies) and a Factory consumer
    (strategies are injected, not hard-coded).
    """

    def __init__(self, strategies: list[RiskScoringStrategy]) -> None:
        self._strategies = strategies
        total_weight = sum(s.weight for s in strategies)
        if abs(total_weight - 1.0) > 0.01:
            raise ValueError(
                f"Strategy weights must sum to 1.0, got {total_weight:.2f}"
            )

    def score(self, context: ScoringContext) -> tuple[float, str, dict]:
        """
        Returns:
            score: weighted composite score in [0.0, 1.0]
            level: "low" | "medium" | "high" | "critical"
            factors: nested dict with each strategy's contribution
        """
        combined_score = 0.0
        all_factors: dict = {}

        for strategy in self._strategies:
            s, factors = strategy.score(context)
            weighted = s * strategy.weight
            combined_score += weighted
            all_factors[strategy.name] = {
                "raw_score": round(s, 4),
                "weight": strategy.weight,
                "weighted_contribution": round(weighted, 4),
                **factors,
            }

        final_score = min(combined_score, 1.0)
        level = _determine_level(final_score)

        return round(final_score, 4), level, all_factors
