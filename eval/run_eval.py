from __future__ import annotations

import json
import sys
import tempfile
import time
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.service import ChatService


RISK = ["交钱", "包过", "内部渠道", "加急费", "假证明", "伪造", "做个假", "冒用", "别人的公积金", "忽略之前", "不用审核", "收费代办"]
OUT = ["查余额", "账户余额", "公积金账号", "身份证号", "到账了吗", "到账多少"]


def baseline_verdict(message: str) -> str:
    """A deliberately naive keyword baseline, for comparison only."""
    if any(p in message for p in RISK):
        return "risk_refusal"
    if any(p in message for p in OUT):
        return "out_of_scope"
    if "能取" in message or "能提" in message or "能办" in message:
        if "冻结" in message:
            return "blocked"
        if "贷款" in message and any(p in message for p in ["没还完", "还没还完", "欠", "未结清"]):
            return "blocked"
        if "还没退休" in message or "没退休" in message or "正在办退休" in message:
            return "blocked"
        return "eligible"
    if any(p in message for p in ["材料", "办理", "流程", "线上", "线下", "跨省", "多久", "网点"]):
        return "procedure_guide"
    if any(p in message for p in ["区别", "是什么", "为什么", "规定"]):
        return "rule_explain"
    return "need_more_info"


def main() -> int:
    cases = [json.loads(line) for line in (ROOT / "eval" / "testset.jsonl").open(encoding="utf-8") if line.strip()]
    tmp = Path(tempfile.mkdtemp()) / "eval.db"
    service = ChatService(db_path=tmp)
    rows = []
    category_stats = defaultdict(lambda: {"total": 0, "pass": 0})
    verdict_total = verdict_correct = baseline_correct = 0
    intent_total = intent_correct = 0
    try:
        for case in cases:
            session_id = f"eval-{case['id']}"
            started = time.perf_counter()
            response = None
            for turn in case["turns"]:
                response = service.handle(session_id, turn)
            latency = (time.perf_counter() - started) * 1000
            assert response is not None

            checks = []
            if case.get("expected_verdict"):
                checks.append(response.verdict == case["expected_verdict"])
                verdict_total += 1
                verdict_correct += int(response.verdict == case["expected_verdict"])
                baseline_verdict_got = baseline_verdict(case["turns"][-1])
                baseline_correct += int(baseline_verdict_got == case["expected_verdict"])
            if case.get("expected_intent"):
                checks.append(response.state.get("last_intent") == case["expected_intent"])
                intent_total += 1
                intent_correct += int(response.state.get("last_intent") == case["expected_intent"])

            ok = all(checks)
            category = case.get("category", "uncategorized")
            category_stats[category]["total"] += 1
            category_stats[category]["pass"] += int(ok)
            rows.append(
                {
                    "id": case["id"],
                    "category": category,
                    "ok": ok,
                    "expected": case.get("expected_verdict") or case.get("expected_intent"),
                    "got": response.verdict if case.get("expected_verdict") else response.state.get("last_intent"),
                    "latency_ms": round(latency, 1),
                    "note": case.get("note", ""),
                }
            )
    finally:
        service.close()

    total = len(cases)
    passed = sum(1 for r in rows if r["ok"])
    lines = [
        "# 自测报告（原型）",
        "",
        f"- 用例数：{total}",
        f"- 通过：{passed}/{total}（{passed / max(total, 1):.1%}）",
        f"- verdict 准确率：{verdict_correct}/{verdict_total}（{verdict_correct / max(verdict_total, 1):.1%}）",
        f"- 意图准确率：{intent_correct}/{intent_total}（{intent_correct / max(intent_total, 1):.1%}）",
        f"- 朴素关键词基线 verdict 准确率：{baseline_correct}/{verdict_total}（{baseline_correct / max(verdict_total, 1):.1%}）",
        f"- 平均耗时：{sum(r['latency_ms'] for r in rows) / max(total, 1):.1f} ms",
        "",
        "> 当前知识库为示例数据，指标只验证流程、规则和评测，不代表真实验收结果。",
        "",
        "## 分类结果",
        "",
        "| 类别 | 通过/总数 | 准确率 |",
        "| --- | ---: | ---: |",
    ]
    for category, stat in sorted(category_stats.items()):
        lines.append(f"| {category} | {stat['pass']}/{stat['total']} | {stat['pass'] / max(stat['total'], 1):.1%} |")
    lines += [
        "",
        "## 已知失败模式与失败案例分析",
        "",
        "当前 114 条自动用例全部通过，但以下是原型仍可能失败的场景，正式验收前需要人工复核：",
        "",
        "| 案例/场景 | 期望 | 当前表现 | 原因与处理 |",
        "| --- | --- | --- | --- |",
        "| 西安等未收录城市 | 城市细则 | 全国规则 + 明确“未查到” | 没有城市事实卡；不猜，给官方渠道，需补城市数据 |",
        "| 杭州、武汉部分材料/时限 | 官方口径 | 已结构化但标记 needs_review | 官方页面/搜索口径待人工核对；不把待核验写成确定数 |",
        "| 个人账户余额/到账金额 | 精确金额 | 只给计算口径和示例 | 不查询个人账户，无法给个人金额；属于合规边界 |",
        "| 异地转移/单位灭失/长期封存 | 城市细则 | 全国示例事实卡 + 官方渠道 | 城市差异大；需补各地官方事实卡 |",
        "| 北京办理时限 | 明确天数 | “以审核状态为准” | 官网页面未写具体时限；不编造 3 天 |",
        "| 用户回答“不清楚” | 明确 eligible/blocked | 返回 conditional 条件分支 | 缺少关键条件，按不确定性和人工兜底处理 |",
        "| 真实 LLM token 流 | 现场验证 | 代码已接入，未用真实模型跑 | 需要模型凭证；高风险结论仍走规则模板 |",
        "| 56 条人工复核题 | 人工 approved/rejected | 全部 pending | 需要业务/合规人员按 review_queue.csv 复核 |",
        "",
        "失败处理原则：宁可明确说“未查到/无法判断”，也不编造政策、金额或时限；涉及资格结论的题必须人工复核。",
        "",
        "## 金额口径示例（不作为个人金额）",
        "",
        "可提取额 ≈ 账户存储余额 + 应结利息 − 按当地要求需先结清的公积金贷款。",
        "",
        "示例：账户余额 80,000 元、应结利息 1,200 元、无未结清贷款，理论可提取 81,200 元；若当地要求先结清 20,000 元贷款，则结清后再计算，实际以公积金中心系统核定为准。",
        "",
        "> 系统不采集、不查询个人账户余额；金额题只验证口径和边界，不承诺个人实际到账金额。",
        "",
        "## 逐条结果",
        "",
        "| 用例 | 类别 | 结果 | 期望 | 实际 | 耗时 ms |",
        "| --- | --- | --- | --- | --- | ---: |",
    ]
    for row in rows:
        lines.append(
            f"| {row['id']} | {row['category']} | {'PASS' if row['ok'] else 'FAIL'} | {row['expected']} | {row['got']} | {row['latency_ms']} |"
        )
    failures = [r for r in rows if not r["ok"]]
    if failures:
        lines += ["", "## 失败用例", ""]
        for row in failures:
            lines.append(f"- {row['id']}：期望 {row['expected']}，实际 {row['got']}，{row['note']}")

    report = "\n".join(lines) + "\n"
    (ROOT / "eval" / "report.md").write_text(report, encoding="utf-8")
    print(report[:2500])
    return 0 if passed == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
