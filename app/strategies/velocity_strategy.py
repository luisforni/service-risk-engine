from datetime import UTC, datetime, timedelta

from app.strategies.base import RiskScoringStrategy, ScoringContext


class VelocityStrategy(RiskScoringStrategy):
    """
    Detects unusual transaction velocity.
    High frequency of transactions in a short window is a classic fraud signal.
    """

    @property
    def name(self) -> str:
        return "velocity"

    @property
    def weight(self) -> float:
        return 0.35

    def score(self, context: ScoringContext) -> tuple[float, dict]:
        now = datetime.now(UTC)
        window_24h = now - timedelta(hours=24)
        window_7d = now - timedelta(days=7)

        tx_24h = 0
        tx_7d = 0
        for tx in context.transactions:
            try:
                tx_date_str = tx.get("transaction_date", "")
                tx_date = datetime.fromisoformat(tx_date_str.replace("Z", "+00:00"))
                if tx_date.tzinfo is None:
                    tx_date = tx_date.replace(tzinfo=UTC)
                if tx_date >= window_24h:
                    tx_24h += 1
                if tx_date >= window_7d:
                    tx_7d += 1
            except (ValueError, TypeError):
                continue

        if tx_24h > 20:
            score = 0.95
        elif tx_24h > 10:
            score = 0.75
        elif tx_24h > 5:
            score = 0.50
        elif tx_24h > 2:
            score = 0.25
        else:
            score = 0.05

        velocity_ratio = tx_24h / max(tx_7d, 1)

        return score, {
            "tx_count_24h": tx_24h,
            "tx_count_7d": tx_7d,
            "velocity_ratio": round(velocity_ratio, 3),
        }
