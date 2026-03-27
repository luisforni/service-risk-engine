from abc import ABC, abstractmethod
from dataclasses import dataclass, field


@dataclass
class ScoringContext:
    """Data passed to every RiskScoringStrategy."""
    entity_id: str
    entity_type: str
    transactions: list[dict] = field(default_factory=list)


class RiskScoringStrategy(ABC):
    """
    Strategy interface for risk scoring algorithms.

    Open/Closed Principle: new scoring strategies are added by creating a new
    subclass — existing strategies are never modified.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """Human-readable strategy identifier."""
        ...

    @property
    @abstractmethod
    def weight(self) -> float:
        """Contribution weight in a composite score (all weights must sum to 1.0)."""
        ...

    @abstractmethod
    def score(self, context: ScoringContext) -> tuple[float, dict]:
        """
        Compute a risk score.

        Returns:
            score: float in [0.0, 1.0] — higher means more risk.
            factors: dict of contributing signals (for explainability).
        """
        ...
