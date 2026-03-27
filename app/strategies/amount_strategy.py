import statistics

from app.strategies.base import RiskScoringStrategy, ScoringContext

LARGE_AMOUNT_THRESHOLD = 10_000.0
OUTLIER_STD_MULTIPLIER = 3.0


class AmountStrategy(RiskScoringStrategy):
    """
    Detects unusual transaction amounts using statistical outlier detection.
    Flags transactions that deviate significantly from the account's historical mean.
    """

    @property
    def name(self) -> str:
        return "amount"

    @property
    def weight(self) -> float:
        return 0.40

    def score(self, context: ScoringContext) -> tuple[float, dict]:
        amounts = [float(tx.get("amount", 0)) for tx in context.transactions if tx.get("amount")]
        if not amounts:
            return 0.0, {"reason": "no transactions"}

        max_amount = max(amounts)
        mean_amount = statistics.mean(amounts)
        std_amount = statistics.stdev(amounts) if len(amounts) > 1 else 0.0

        outlier_count = 0
        if std_amount > 0:
            outlier_count = sum(
                1 for a in amounts if abs(a - mean_amount) > OUTLIER_STD_MULTIPLIER * std_amount
            )

        outlier_ratio = outlier_count / len(amounts)
        score = min(outlier_ratio * 2, 0.8)

        if max_amount > LARGE_AMOUNT_THRESHOLD:
            score = max(score, 0.7)

        score = min(score, 0.99)

        return score, {
            "max_amount": round(max_amount, 2),
            "mean_amount": round(mean_amount, 2),
            "std_amount": round(std_amount, 2),
            "outlier_count": outlier_count,
            "large_amount_threshold": LARGE_AMOUNT_THRESHOLD,
        }
