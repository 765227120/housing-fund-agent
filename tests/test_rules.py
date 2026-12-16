from pathlib import Path

from app.rules.engine import RuleEngine
from app.store.facts import FactStore

ROOT = Path(__file__).resolve().parent.parent


def _slots(**kwargs):
    return {k: {"value": v, "source": "test", "turn": 1, "confidence": "high"} for k, v in kwargs.items()}


def _engine():
    facts = FactStore(ROOT / "data" / "processed" / "facts.jsonl")
    return RuleEngine(ROOT / "data" / "rules", facts)


def test_beijing_eligible():
    result = _engine().evaluate(
        _slots(city="beijing", retirement_status="completed", loan_status="settled", account_status="normal"),
        "beijing",
    )
    assert result.verdict == "eligible"
    assert result.coverage == "city"
    assert result.rule_id == "R-BJ-ELIGIBLE"


def test_loan_blocker_overrides_city_rule():
    result = _engine().evaluate(
        _slots(city="beijing", retirement_status="completed", loan_status="unsettled", account_status="normal"),
        "beijing",
    )
    assert result.verdict == "blocked"
    assert "loan_unsettled" in result.blockers


def test_frozen_blocker():
    result = _engine().evaluate(
        _slots(city="shanghai", retirement_status="completed", loan_status="settled", account_status="frozen"),
        "shanghai",
    )
    assert result.verdict == "blocked"
    assert "account_frozen" in result.blockers


def test_not_retired():
    result = _engine().evaluate(
        _slots(city="beijing", retirement_status="not_retired", loan_status="settled", account_status="normal"),
        "beijing",
    )
    assert result.verdict == "blocked"
    assert "retirement_not_completed" in result.blockers


def test_missing_slots():
    result = _engine().evaluate(
        _slots(city="beijing", retirement_status="completed"),
        "beijing",
    )
    assert result.verdict == "need_more_info"
    assert "loan_status" in result.missing_slots


def test_unsupported_city_uses_national_rules():
    result = _engine().evaluate(
        _slots(city="wuhan", retirement_status="completed", loan_status="settled", account_status="normal"),
        "wuhan",
    )
    assert result.verdict == "eligible"
    assert result.coverage == "national_only"


def test_guangzhou_city_rule():
    result = _engine().evaluate(
        _slots(city="guangzhou", retirement_status="completed", loan_status="settled", account_status="normal"),
        "guangzhou",
    )
    assert result.verdict == "eligible"
    assert result.coverage == "city"
    assert result.rule_id == "R-GZ-ELIGIBLE"
