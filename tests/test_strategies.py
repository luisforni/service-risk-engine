from datetime import UTC, datetime, timedelta

from app.strategies.amount_strategy import AmountStrategy
from app.strategies.base import ScoringContext
from app.strategies.composite_strategy import CompositeStrategy
from app.strategies.pattern_strategy import PatternStrategy
from app.strategies.velocity_strategy import VelocityStrategy


def _make_context(transactions: list[dict]) -> ScoringContext:
    return ScoringContext(
        entity_id="test-entity",
        entity_type="account",
        transactions=transactions,
    )


def _tx(amount: float, tx_type: str = "debit", hours_ago: int = 0, category: str = "food") -> dict:
    date = (datetime.now(UTC) - timedelta(hours=hours_ago)).isoformat()
    return {"amount": amount, "transaction_type": tx_type, "transaction_date": date, "category": category}


def test_velocity_low_risk_no_transactions():
    strategy = VelocityStrategy()
    ctx = _make_context([])
    score, factors = strategy.score(ctx)
    assert score < 0.3
    assert factors["tx_count_24h"] == 0


def test_velocity_low_risk_few_transactions():
    strategy = VelocityStrategy()
    ctx = _make_context([_tx(100, hours_ago=1), _tx(200, hours_ago=2)])
    score, factors = strategy.score(ctx)
    assert score <= 0.25
    assert factors["tx_count_24h"] == 2


def test_velocity_high_risk_many_transactions():
    strategy = VelocityStrategy()
    txs = [_tx(50, hours_ago=i) for i in range(15)]
    ctx = _make_context(txs)
    score, factors = strategy.score(ctx)
    assert score >= 0.75
    assert factors["tx_count_24h"] == 15


def test_amount_normal_transactions():
    strategy = AmountStrategy()
    txs = [_tx(50), _tx(75), _tx(60), _tx(80), _tx(55)]
    ctx = _make_context(txs)
    score, factors = strategy.score(ctx)
    assert score < 0.5
    assert factors["max_amount"] == 80.0


def test_amount_large_transaction_boosts_score():
    strategy = AmountStrategy()
    txs = [_tx(50), _tx(60), _tx(15000)]
    ctx = _make_context(txs)
    score, factors = strategy.score(ctx)
    assert score >= 0.7
    assert factors["max_amount"] == 15000.0


def test_composite_returns_valid_structure():
    composite = CompositeStrategy([VelocityStrategy(), AmountStrategy(), PatternStrategy()])
    txs = [_tx(100, hours_ago=i) for i in range(3)]
    ctx = _make_context(txs)
    score, level, factors = composite.score(ctx)

    assert 0.0 <= score <= 1.0
    assert level in ("low", "medium", "high", "critical")
    assert "velocity" in factors
    assert "amount" in factors
    assert "pattern" in factors


def test_composite_high_risk_many_large_transactions():
    composite = CompositeStrategy([VelocityStrategy(), AmountStrategy(), PatternStrategy()])
    txs = [_tx(20000, hours_ago=i) for i in range(12)]
    ctx = _make_context(txs)
    score, level, factors = composite.score(ctx)

    assert score >= 0.5
    assert level in ("medium", "high", "critical")
