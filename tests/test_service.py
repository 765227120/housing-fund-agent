from pathlib import Path
import tempfile

from app.service import ChatService


def _service():
    path = Path(tempfile.mkdtemp()) / "test.db"
    return ChatService(db_path=path)


def test_eligible_flow():
    service = _service()
    try:
        result = service.handle("s1", "我在北京，已经办完退休了，没有贷款，账户封存，能取吗？")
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
        service.handle("s4", "没有贷款，账户封存")
        third = service.handle("s4", "能取吗？")
        assert third.verdict == "eligible"
    finally:
        service.close()


def test_idempotent_retry():
    service = _service()
    try:
        msg = "我在北京，已经办完退休了，没有贷款，账户封存，能取吗？"
        first = service.handle("idem", msg)
        second = service.handle("idem", msg)
        assert first.trace_id == second.trace_id
        assert first.reply == second.reply
    finally:
        service.close()


def test_unrelated_message_does_not_reuse_old_verdict():
    service = _service()
    try:
        first = service.handle("s5", "我在北京，已经办完退休了，没有贷款，账户封存，能取吗？")
        assert first.verdict == "eligible"
        second = service.handle("s5", "今天天气怎么样")
        assert second.verdict == "other"
        assert "自查清单" not in second.reply
    finally:
        service.close()


def test_new_explain_question_after_eligible():
    service = _service()
    try:
        service.handle("s6", "我在北京，已经办完退休了，没有贷款，账户封存，能取吗？")
        result = service.handle("s6", "退休提取和离职提取有什么区别？")
        assert result.state["last_intent"] == "rule_explain"
    finally:
        service.close()


def test_pending_procedure_city():
    service = _service()
    try:
        first = service.handle("s7", "退休提取要带什么材料？")
        assert first.verdict == "need_more_info"
        second = service.handle("s7", "北京")
        assert second.state["last_intent"] == "procedure_guide"
        assert "材料" in second.reply
    finally:
        service.close()


def test_amount_and_help():
    service = _service()
    try:
        assert service.handle("s8", "北京退休公积金能取多少？").verdict == "amount_query"
        assert service.handle("s9", "你能做什么？").verdict == "help"
    finally:
        service.close()


def test_unknown_then_new_slots_recompute():
    service = _service()
    try:
        assert service.handle("s10", "我在北京，退休了，能取吗？").verdict == "need_more_info"
        assert service.handle("s10", "不清楚").verdict == "conditional"
        assert service.handle("s10", "能取吗？").verdict == "conditional"
        assert service.handle("s10", "没有贷款，账户封存").verdict == "eligible"
        # Same question after new slots must not hit the old conditional cache.
        assert service.handle("s10", "能取吗？").verdict == "eligible"
    finally:
        service.close()


def test_topic_switch_to_procedure():
    service = _service()
    try:
        service.handle("s11", "我在北京，退休了，没贷款，账户封存，能取吗？")
        assert service.handle("s11", "我是代办").state["last_intent"] == "procedure_guide"
        assert service.handle("s11", "人在外地").state["last_intent"] == "procedure_guide"
    finally:
        service.close()


def test_pending_survives_chitchat():
    service = _service()
    try:
        assert service.handle("s12", "我在北京，退休了").verdict == "need_more_info"
        assert service.handle("s12", "谢谢").verdict == "chitchat"
        assert service.handle("s12", "没有贷款，账户封存").verdict == "eligible"
    finally:
        service.close()


def test_amount_has_calculation_example():
    service = _service()
    try:
        result = service.handle("amt", "北京退休公积金能取多少？")
        assert result.verdict == "amount_query"
        assert "计算口径" in result.reply
        assert "81,200" in result.reply
    finally:
        service.close()


def test_account_normal_is_blocked_until_sealed():
    service = _service()
    try:
        normal = service.handle("seal1", "北京，退休了，没贷款，账户正常，能取吗？")
        assert normal.verdict == "blocked"
        sealed = service.handle("seal2", "北京，退休了，没贷款，账户封存，能取吗？")
        assert sealed.verdict == "eligible"
    finally:
        service.close()
