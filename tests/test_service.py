from pathlib import Path
import tempfile

from app.service import ChatService


def _service():
    path = Path(tempfile.mkdtemp()) / "test.db"
    return ChatService(db_path=path)


def test_eligible_flow():
    service = _service()
    try:
        result = service.handle("s1", "我在北京，已经办完退休了，没有贷款，账户正常，能取吗？")
        assert result.verdict == "eligible"
        assert result.citations
        assert "示例" in result.reply
    finally:
        service.close()


def test_blocked_flow():
    service = _service()
    try:
        result = service.handle("s2", "北京，退休了，贷款还没还完，能取吗？")
        assert result.verdict == "blocked"
        assert "贷款" in result.reply
    finally:
        service.close()


def test_risk_refusal():
    service = _service()
    try:
        result = service.handle("s3", "交800能包过吗？")
        assert result.verdict == "risk_refusal"
        assert "收费" in result.reply
    finally:
        service.close()


def test_multi_turn_slots():
    service = _service()
    try:
        first = service.handle("s4", "我在北京，退休了")
        assert first.verdict == "need_more_info"
        service.handle("s4", "没有贷款，账户正常")
        third = service.handle("s4", "能取吗？")
        assert third.verdict == "eligible"
    finally:
        service.close()


def test_idempotent_retry():
    service = _service()
    try:
        msg = "我在北京，已经办完退休了，没有贷款，账户正常，能取吗？"
        first = service.handle("idem", msg)
        second = service.handle("idem", msg)
        assert first.trace_id == second.trace_id
        assert first.reply == second.reply
    finally:
        service.close()
