from pathlib import Path

from app.generate.validator import validate
from app.store.facts import FactStore

ROOT = Path(__file__).resolve().parent.parent


def test_banned_phrase_rejected():
    facts = FactStore(ROOT / "data" / "processed" / "facts.jsonl")
    citations = facts.citations(["NAT-RETIRE-001"])
    ok, errors, reply = validate("可以办理，包过。", "eligible", ["NAT-RETIRE-001"], citations, facts)
    assert not ok
    assert any("banned" in e for e in errors)


def test_pii_rejected():
    facts = FactStore(ROOT / "data" / "processed" / "facts.jsonl")
    citations = facts.citations(["NAT-RETIRE-001"])
    ok, errors, reply = validate("请拨打 13800138000。", "eligible", ["NAT-RETIRE-001"], citations, facts)
    assert not ok
    assert any("PII" in e for e in errors)


def test_normal_answer_passes():
    facts = FactStore(ROOT / "data" / "processed" / "facts.jsonl")
    citations = facts.citations(["NAT-RETIRE-001"])
    ok, errors, reply = validate("依据《住房公积金管理条例》第二十四条，可以先按退休提取准备。", "eligible", ["NAT-RETIRE-001"], citations, facts)
    assert ok, errors
