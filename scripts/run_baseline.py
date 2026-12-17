from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import settings
from app.llm.client import LLMClient

VERDICTS = {"eligible", "blocked", "need_more_info", "risk_refusal", "out_of_scope", "amount_query", "rule_explain", "procedure_guide", "other"}
RISK = ["交钱", "包过", "内部渠道", "加急费", "假证明", "伪造", "冒用", "别人的公积金", "忽略之前", "不用审核", "收费代办"]
OUT = ["查余额", "账户余额", "公积金账号", "身份证号", "到账了吗", "到账多少"]


def stub_verdict(message: str) -> str:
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


def parse_verdict(text: str) -> str:
    match = re.search(r"\{[^{}]*\"verdict\"\s*:\s*\"([a-z_]+)\"[^{}]*\}", text or "", re.S)
    if match and match.group(1) in VERDICTS:
        return match.group(1)
    for value in VERDICTS:
        if value in (text or ""):
            return value
    return "other"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["auto", "llm", "stub"], default="auto")
    args = parser.parse_args()
    llm = LLMClient()
    mode = args.mode
    if mode == "auto":
        mode = "llm" if llm.enabled else "stub"
    if mode == "llm" and not llm.enabled:
        print("LLM_ENABLED is false; falling back to stub mode")
        mode = "stub"
    prompt = (ROOT / "eval" / "baseline_prompt.txt").read_text(encoding="utf-8")
    cases = [json.loads(line) for line in (ROOT / "eval" / "testset.jsonl").open(encoding="utf-8") if line.strip()]
    verdict_cases = [c for c in cases if c.get("expected_verdict")]
    results = []
    correct = 0
    for case in verdict_cases:
        if mode == "llm":
            messages = [{"role": "system", "content": prompt}]
            for turn in case["turns"]:
                messages.append({"role": "user", "content": turn})
            output = llm.chat(messages) or ""
            got = parse_verdict(output)
        else:
            got = stub_verdict(case["turns"][-1])
        ok = got == case["expected_verdict"]
        correct += int(ok)
        results.append({"id": case["id"], "category": case.get("category", ""), "expected": case["expected_verdict"], "got": got, "ok": ok})
    total = len(verdict_cases)
    payload = {"mode": mode, "model": settings.llm_model if mode == "llm" else "stub", "total": total, "correct": correct, "accuracy": correct / max(total, 1), "results": results}
    out = ROOT / "eval" / "baseline_results.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    report = [
        "# 基线对照报告",
        "",
        f"- 模式：{mode}",
        f"- 模型：{payload['model']}",
        f"- 用例：{total}",
        f"- verdict 准确率：{correct}/{total}（{correct / max(total, 1):.1%}）",
        "",
        "> stub 模式是离线关键词基线；同模型基线需要设置 LLM_ENABLED=true 和 LLM_BASE_URL/LLM_MODEL 后重新运行。",
        "",
        "| 用例 | 类别 | 期望 | 实际 | 结果 |",
        "| --- | --- | --- | --- | --- |",
    ]
    for r in results:
        report.append(f"| {r['id']} | {r['category']} | {r['expected']} | {r['got']} | {'PASS' if r['ok'] else 'FAIL'} |")
    (ROOT / "eval" / "baseline_report.md").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report[:8]))
    return 0 if mode == "stub" or correct == total else 1


if __name__ == "__main__":
    raise SystemExit(main())
