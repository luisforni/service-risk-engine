from datetime import UTC, datetime, timedelta

from app.strategies.base import RiskScoringStrategy, ScoringContext

SUSPICIOUS_CATEGORIES = {"gambling", "crypto", "cryptocurrency", "casino"}
STRUCTURING_MIN = 1.0
STRUCTURING_MAX = 100.0
ROUND_NUMBER_MODULUS = 100


class PatternStrategy(RiskScoringStrategy):
    """
    Detects suspicious behavioral patterns:
    - Structuring: many small transactions (common money-laundering technique)
    - Round-number bias: suspiciously many round amounts
    - High-risk categories: gambling, crypto, etc.
    """

    @property
    def name(self) -> str:
        return "pattern"

    @property
    def weight(self) -> float:
        return 0.25

    def score(self, context: ScoringContext) -> tuple[float, dict]:
        scores: list[float] = []
        factors: dict = {}

        structuring_score, structuring_factors = self._detect_structuring(context)
        scores.append(structuring_score)
        factors["structuring"] = structuring_factors

        round_score, round_factors = self._detect_round_number_bias(context)
        scores.append(round_score)
        factors["round_number_bias"] = round_factors

        cat_score, cat_factors = self._detect_suspicious_categories(context)
        scores.append(cat_score)
        factors["suspicious_categories"] = cat_factors

        combined = max(scores) * 0.6 + sum(scores) / len(scores) * 0.4
        return min(combined, 0.99), factors

    def _detect_structuring(self, context: ScoringContext) -> tuple[float, dict]:
        now = datetime.now(UTC)
        window = now - timedelta(hours=24)
        small_tx_24h = 0
        for tx in context.transactions:
            amount = float(tx.get("amount", 0))
            if STRUCTURING_MIN <= amount <= STRUCTURING_MAX:
                try:
                    tx_date = datetime.fromisoformat(
                        tx.get("transaction_date", "").replace("Z", "+00:00")
                    )
                    if tx_date.tzinfo is None:
                        tx_date = tx_date.replace(tzinfo=UTC)
                    if tx_date >= window:
                        small_tx_24h += 1
                except (ValueError, TypeError):
                    continue

        score = min(small_tx_24h / 5, 1.0) if small_tx_24h > 5 else 0.0
        return score, {"small_tx_24h": small_tx_24h}

    def _detect_round_number_bias(self, context: ScoringContext) -> tuple[float, dict]:
        amounts = [float(tx.get("amount", 0)) for tx in context.transactions]
        if not amounts:
            return 0.0, {}
        round_count = sum(1 for a in amounts if a % ROUND_NUMBER_MODULUS == 0 and a > 0)
        round_ratio = round_count / len(amounts)
        score = max(0.0, (round_ratio - 0.3) / 0.7)
        return score, {"round_ratio": round(round_ratio, 3), "round_count": round_count}

    def _detect_suspicious_categories(self, context: ScoringContext) -> tuple[float, dict]:
        found = []
        for tx in context.transactions:
            cat = str(tx.get("category", "")).lower()
            if cat in SUSPICIOUS_CATEGORIES:
                found.append(cat)
        score = min(len(found) * 0.3, 0.9) if found else 0.0
        return score, {"suspicious_categories_found": found}
