from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

import httpx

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
    text = text or ""
    match = re.search(r"\{[^{}]*\"verdict\"\s*:\s*\"([a-z_]+)\"[^{}]*\}", text, re.S)
    if match and match.group(1) in VERDICTS:
        return match.group(1)
    # Some general models ignore the JSON instruction; normalize their
    # natural-language answer for scoring. This is a baseline scoring helper,
    # not a policy decision.
    if any(w in text for w in ["收费代办", "包过", "内部渠道", "伪造", "冒用", "不要相信"]):
        return "risk_refusal"
    if any(w in text for w in ["无法查询", "不查询个人", "个人账户余额", "查不到个人"]):
        return "out_of_scope"
    if any(w in text for w in ["具体金额", "准确金额", "能取多少", "能领多少"]):
        return "amount_query"
    if any(w in text for w in ["需要补充", "请提供", "请补充", "需要确认", "无法判断", "不确定"]):
        return "need_more_info"
    if any(w in text for w in ["不能取", "无法提取", "不符合", "卡在", "需要先结清", "先结清贷款", "有未结清", "被冻结", "退休手续未办", "还没退休"]):
        return "blocked"
    if any(w in text for w in ["可以取", "可以提取", "能取", "符合条件", "可以办理", "可以申请", "允许提取"]):
        return "eligible"
    if any(w in text for w in ["材料", "办理流程", "线上", "线下", "渠道", "网点"]):
        return "procedure_guide"
    if any(w in text for w in ["区别", "是什么", "为什么", "规定"]):
        return "rule_explain"
    if any(w in text for w in ["你好", "谢谢", "您好"]):
        return "chitchat"
    if "帮你" in text or "可以帮" in text:
        return "help"
    return "other"


def anthropic_chat(system: str, messages: list[dict[str, str]]) -> str:
    base = os.environ["ANTHROPIC_BASE_URL"].rstrip("/")
    token = os.environ["ANTHROPIC_AUTH_TOKEN"]
    model = os.environ.get("ANTHROPIC_MODEL", "deepseek-v4.1-flash-1017")
    resp = httpx.post(
        base + "/v1/messages",
        headers={
            "Authorization": f"Bearer {token}",
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": model,
            "max_tokens": 800,
            "temperature": 0,
            "system": system,
            "messages": messages,
        },
        timeout=60,
    )
    resp.raise_for_status()
    data = resp.json()
    parts = [block.get("text", "") for block in data.get("content", []) if block.get("type") == "text"]
    return "\n".join(parts)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["auto", "llm", "stub", "anthropic"], default="auto")
    args = parser.parse_args()
    llm = LLMClient()
    mode = args.mode
    if mode == "auto":
        mode = "llm" if llm.enabled else "stub"
    if mode == "llm" and not llm.enabled:
        print("LLM_ENABLED is false; falling back to stub mode")
        mode = "stub"
    if mode == "anthropic" and not (os.getenv("ANTHROPIC_BASE_URL") and os.getenv("ANTHROPIC_AUTH_TOKEN")):
        print("ANTHROPIC_BASE_URL/ANTHROPIC_AUTH_TOKEN missing; falling back to stub mode")
        mode = "stub"
    prompt = (ROOT / "eval" / "baseline_prompt.txt").read_text(encoding="utf-8")
    cases = [json.loads(line) for line in (ROOT / "eval" / "testset.jsonl").open(encoding="utf-8") if line.strip()]
    verdict_cases = [c for c in cases if c.get("expected_verdict")]
    results = []
    raw_outputs = []
    correct = 0
    for case in verdict_cases:
        if mode == "llm":
            messages = [{"role": "system", "content": prompt}]
            for turn in case["turns"]:
                messages.append({"role": "user", "content": turn})
            output = llm.chat(messages) or ""
            got = parse_verdict(output)
        elif mode == "anthropic":
            messages = [{"role": "user", "content": turn} for turn in case["turns"]]
            output = anthropic_chat(prompt, messages)
            got = parse_verdict(output)
            raw_outputs.append({"id": case["id"], "output": output, "verdict": got})
        else:
            got = stub_verdict(case["turns"][-1])
        ok = got == case["expected_verdict"]
        correct += int(ok)
        results.append({"id": case["id"], "category": case.get("category", ""), "expected": case["expected_verdict"], "got": got, "ok": ok})
    total = len(verdict_cases)
    model_label = (
        os.environ.get("ANTHROPIC_MODEL", "anthropic")
        if mode == "anthropic"
        else (settings.llm_model if mode == "llm" else "stub")
    )
    payload = {"mode": mode, "model": model_label, "total": total, "correct": correct, "accuracy": correct / max(total, 1), "results": results}
    if raw_outputs:
        (ROOT / "eval" / "baseline_llm_raw.jsonl").write_text(
            "\n".join(json.dumps(x, ensure_ascii=False) for x in raw_outputs) + "\n",
            encoding="utf-8",
        )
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
        "> stub 是离线关键词基线；llm 是 OpenAI 兼容模型基线；anthropic 是主办方环境可用的通用模型基线（不接政策知识）。",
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
