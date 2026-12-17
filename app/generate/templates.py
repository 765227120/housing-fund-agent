from __future__ import annotations

from app.config import CITY_DISPLAY, SLOT_QUESTIONS
from app.dialog.slots import display_value, slot_value
from app.models import Citation, RuleResult


SAMPLE_DISCLAIMER = "（当前为原型示例知识库，正式使用前请以官方原文核验。）"
OFFICIAL_CHANNEL = "建议优先使用缴存城市公积金中心官网、官方 App/小程序或 12329 热线核实。"

SLOT_LABELS = {
    "city": "缴存城市",
    "retirement_status": "退休手续",
    "loan_status": "公积金贷款",
    "account_status": "账户状态",
    "applicant": "办理人",
    "channel_pref": "办理渠道",
    "unit_status": "原单位状态",
}

BLOCKER_TEXT = {
    "loan_unsettled": "名下有未结清的公积金贷款，通常要先结清或按当地中心规定处理。",
    "account_not_sealed": "账户还在正常缴存、没有封存；退休销户提取通常要求账户处于封存或停缴状态，先让单位或中心办理封存。",
    "account_frozen": "公积金账户被冻结，通常需要先解除冻结。",
    "retirement_not_completed": "退休手续还没有办结，退休销户提取通常要等手续办完。",
}

CHECK_STATE = {"pass": "✓", "fail": "✗", "unknown": "？"}


def _resolved_state(item: dict, slots: dict) -> str:
    text = item.get("item", "")
    if "退休" in text and "手续" in text:
        value = slot_value(slots, "retirement_status")
        if value == "completed":
            return "pass"
        if value in {"not_retired", "in_progress"}:
            return "fail"
        return "unknown"
    if "贷款" in text:
        value = slot_value(slots, "loan_status")
        if value == "unsettled":
            return "fail"
        if value == "settled":
            return "pass"
        return "unknown"
    if "冻结" in text:
        value = slot_value(slots, "account_status")
        if value == "frozen":
            return "fail"
        if value in {"normal", "sealed"}:
            return "pass"
        return "unknown"
    if "封存" in text or "停缴" in text:
        value = slot_value(slots, "account_status")
        if value == "sealed":
            return "pass"
        if value in {"normal", "frozen"}:
            return "fail"
        return "unknown"
    return item.get("state", "unknown")


def _source_text(fact: dict) -> str:
    src = fact.get("source") or {}
    title = src.get("title") or "未命名来源"
    clause = src.get("clause_no") or src.get("clause_id") or ""
    date = src.get("effective_date")
    suffix = f"，生效日期：{date}" if date and date != "待核验" else ""
    sample = "（示例）" if fact.get("status") == "sample" else ""
    return f"《{title}》{clause}{sample}{suffix}"


def _citation_line(citations: list[Citation]) -> str:
    if not citations:
        return ""
    parts = []
    for c in citations[:3]:
        sample = "（示例）" if c.sample else ""
        clause = f" {c.clause}" if c.clause else ""
        parts.append(f"《{c.title}》{clause}{sample}")
    return "依据：" + "；".join(parts) + "。"


def _materials(facts: list[dict]) -> list[str]:
    items: list[str] = []
    for fact in facts:
        for m in fact.get("materials") or []:
            if m not in items:
                items.append(m)
    return items


def _channels(facts: list[dict]) -> list[str]:
    items: list[str] = []
    for fact in facts:
        for c in fact.get("channels") or []:
            if c not in items:
                items.append(c)
    return items


def _preferred_channels(facts: list[dict], slots: dict) -> list[str]:
    channels = _channels(facts)
    region = slot_value(slots, "city")
    if region:
        city_channels: list[str] = []
        for fact in facts:
            if fact.get("region") == region:
                for c in fact.get("channels") or []:
                    if c not in city_channels:
                        city_channels.append(c)
        if city_channels:
            extras = [c for c in channels if "12329" in c]
            return list(dict.fromkeys(city_channels + extras))
    return channels


def render_need_more_info(missing: list[str], slots: dict) -> str:
    questions = [SLOT_QUESTIONS.get(s, s) for s in missing[:3]]
    lines = ["为了判断您的情况，还需要确认："]
    for i, q in enumerate(questions, 1):
        lines.append(f"{i}. {q}")
    if len(missing) > 3:
        lines.append("其余条件可以下一轮补充。")
    lines.append("如果不确定，可以直接回答“不清楚”，我会按条件分支说明。")
    return "\n".join(lines)


def render_eligibility(result: RuleResult, facts: list[dict], slots: dict, citations: list[Citation]) -> str:
    city = CITY_DISPLAY.get(result.region or "", result.region or "您所在城市")
    if result.verdict == "eligible":
        lines = [f"按您提供的信息，可以先按 {city} 退休销户提取准备。"]
        if result.coverage == "national_only":
            lines.insert(0, f"目前还没有收录 {city} 的城市细则，先按全国通用规则说明，具体以当地中心为准。")
        if result.checklist:
            lines.append("")
            lines.append("自查清单：")
            for item in result.checklist:
                state = CHECK_STATE.get(_resolved_state(item, slots), "？")
                lines.append(f"{state} {item.get('item', '')}")
        materials = _materials(facts)
        channels = _preferred_channels(facts, slots)
        if materials:
            lines.append("")
            lines.append("常见材料：" + "、".join(materials) + "（以当地最新清单为准）。")
        if channels:
            lines.append("办理渠道：" + "、".join(channels[:4]) + "。")
        cite = _citation_line(citations)
        if cite:
            lines.append("")
            lines.append(cite)
        lines.append("需要的话，我可以继续展开材料清单或线上办理入口。")
        lines.append(SAMPLE_DISCLAIMER)
        return "\n".join(lines)

    if result.verdict == "blocked":
        reasons = [BLOCKER_TEXT.get(b, b) for b in result.blockers] or ["当前条件还不满足退休销户提取要求。"]
        lines = ["目前主要卡在：" + "；".join(reasons)]
        if result.checklist:
            lines.append("")
            lines.append("逐项看：")
            for item in result.checklist:
                state = CHECK_STATE.get(_resolved_state(item, slots), "？")
                lines.append(f"{state} {item.get('item', '')}")
        lines.append("")
        lines.append("先把卡点处理掉，再按官方渠道申请。" + OFFICIAL_CHANNEL)
        cite = _citation_line(citations)
        if cite:
            lines.append(cite)
        lines.append("处理完后可以再问我，我会按新条件重新判断。")
        lines.append(SAMPLE_DISCLAIMER)
        return "\n".join(lines)

    if result.verdict == "not_covered":
        lines = [
            f"目前只收录了全国规定和部分城市细则，没有查到 {city} 的具体规定。",
            "可以先参考全国通用规则：已办理退休、无未结清贷款、账户未冻结的情况下，通常可以申请退休销户提取；具体材料和渠道以当地中心为准。",
            OFFICIAL_CHANNEL,
        ]
        cite = _citation_line(citations)
        if cite:
            lines.append(cite)
        lines.append(SAMPLE_DISCLAIMER)
        return "\n".join(lines)

    return render_need_more_info(result.missing_slots, slots)


def render_rule_explain(facts: list[dict], citations: list[Citation]) -> str:
    if not facts:
        return "这个问题我暂时没有查到可靠的政策依据，建议拨打 12329 或查看当地公积金中心官网。" + SAMPLE_DISCLAIMER
    lines = ["我查到的要点："]
    for i, fact in enumerate(facts[:3], 1):
        lines.append(f"{i}. {fact.get('conclusion', '')}")
        details = fact.get("details")
        if details:
            lines.append(f"   {details}")
    cite = _citation_line(citations)
    if cite:
        lines.append("")
        lines.append(cite)
    lines.append(SAMPLE_DISCLAIMER)
    return "\n".join(lines)


def render_procedure(facts: list[dict], slots: dict, citations: list[Citation]) -> str:
    materials = _materials(facts)
    channels = _preferred_channels(facts, slots)
    lines = ["退休销户提取可以按这几步准备："]
    lines.append("1. 先确认退休手续已办结，账户没有未结清贷款或冻结。")
    lines.append("2. 按缴存城市要求准备材料" + ("：" + "、".join(materials) if materials else "，以当地清单为准") + "。")
    lines.append("3. 优先走官方渠道" + ("：" + "、".join(channels[:4]) if channels else "：公积金中心官网、官方 App/小程序或 12329") + "。")
    lines.append("4. 提交后留意审核结果；被退回时按提示补材料或转人工。")
    time_limits = []
    for fact in facts:
        if fact.get("time_limit") and fact["time_limit"] not in time_limits:
            time_limits.append(fact["time_limit"])
    if time_limits:
        lines.append("办理时限：" + "；".join(time_limits[:2]) + "。")
    applicant = slot_value(slots, "applicant")
    channel = slot_value(slots, "channel_pref")
    unit = slot_value(slots, "unit_status")
    if applicant == "agent":
        lines.append("代办通常还需要授权委托或关系证明，具体以当地中心为准。")
    if channel == "cross_province":
        lines.append("异地缴存或转移接续通常走全国住房公积金小程序或两地公积金中心；跨省通办适用情形和材料以缴存地、办理地规定为准。")
    if unit == "dissolved":
        lines.append("单位灭失或账户封存不等于不能提取，按当地中心要求补充材料即可。")
    cite = _citation_line(citations)
    if cite:
        lines.append("")
        lines.append(cite)
    lines.append(SAMPLE_DISCLAIMER)
    return "\n".join(lines)


def render_risk_refusal() -> str:
    return "\n".join([
        "这类“收费包过、内部渠道、伪造材料、冒用他人账户”的说法不要相信，也不要提供身份证号、账号、余额等个人信息。",
        "公积金提取没有收费包过渠道，官方办理是免费的。" + OFFICIAL_CHANNEL,
        "如果已经转账或泄露信息，建议保留证据并向公积金中心或公安机关反映。",
    ])


def render_out_of_scope() -> str:
    return "\n".join([
        "我无法查询您的个人账户余额、到账金额或身份证/银行卡等个人信息。",
        "这类信息请通过缴存城市公积金中心官网、官方 App/小程序或 12329 热线查询，注意只使用官方渠道。",
    ])


def render_chitchat() -> str:
    return "您好，我可以帮您判断退休公积金提取的资格、材料、渠道和常见卡点。您可以先告诉我缴存城市和退休手续是否办完。"


def render_other() -> str:
    return "\n".join([
        "我可以帮你判断退休公积金提取资格、办理材料、线上/线下渠道和常见卡点。",
        "你可以直接问：\"我在北京，已退休，没贷款，账户正常，能取吗？\" 或 \"退休提取要带什么材料？\"",
        "如果问题比较模糊，也可以先告诉我缴存城市和退休手续是否办完。",
    ])


def render_amount_boundary(slots: dict, citations: list[Citation]) -> str:
    city = CITY_DISPLAY.get(slot_value(slots, "city") or "", "当地")
    lines = [
        f"具体能取多少，要看账户余额、结息和{city}的提取规则，我无法查询个人账户，也不能给出准确金额。",
        "计算口径（示例）：可提取额 ≈ 账户存储余额 + 应结利息 − 按当地要求需先结清的公积金贷款。",
        "例如：账户余额 80,000 元、应结利息 1,200 元、无未结清贷款，理论可提取 81,200 元；如果有未结清贷款且当地要求先结清，则先结清后再计算。",
        "退休销户提取通常提取账户存储余额并注销账户；实际金额以公积金中心系统核定为准。",
        "不要把账号、验证码或密码发给陌生人。",
    ]
    cite = _citation_line(citations)
    if cite:
        lines.append(cite)
    lines.append(SAMPLE_DISCLAIMER)
    return "\n".join(lines)


def render_help() -> str:
    return "\n".join([
        "我可以帮你做这些事：",
        "1. 判断退休公积金提取资格，指出卡点；",
        "2. 列出材料、线上/线下/跨省渠道；",
        "3. 解释退休提取、离职提取、账户封存、结息等概念；",
        "4. 识别收费代办、包过、伪造材料等风险。",
        "你可以直接说：\"我在北京，已退休，没贷款，账户正常，能取吗？\"",
    ])


def render_conditional_unknown(missing: list[str], slots: dict, facts: list[dict], citations: list[Citation]) -> str:
    labels = "、".join(SLOT_LABELS.get(s, s) for s in missing) or "部分条件"
    city = CITY_DISPLAY.get(slot_value(slots, "city") or "", "")
    lines = [f"你提到的{labels}还不清楚，我先按两种可能说明："]
    lines.append("1. 如果已经办完退休、没有未结清公积金贷款、账户未冻结：通常可以申请退休销户提取，材料和渠道以当地中心为准。")
    lines.append("2. 如果有未结清贷款、账户冻结或退休手续未办结：需要先处理对应卡点，再申请。")
    if city:
        lines.append(f"你之前提到在{city}缴存；{city}的具体材料和渠道仍以当地中心最新指南为准。")
    else:
        lines.append("你还没有提供缴存城市；以上是按全国通用规则说明，具体以当地中心为准。")
    lines.append("建议通过 12329 或公积金中心官网核实后再提交。")
    cite = _citation_line(citations)
    if cite:
        lines.append(cite)
    lines.append(SAMPLE_DISCLAIMER)
    return "\n".join(lines)


def render_safe_fallback(citations: list[Citation] | None = None) -> str:
    lines = [
        "当前信息不足以给出确定结论。",
        "请补充缴存城市、退休手续是否办完、是否有未结清公积金贷款、账户是否冻结；也可以直接拨打 12329 或联系当地公积金中心核实。",
    ]
    cite = _citation_line(citations or [])
    if cite:
        lines.append(cite)
    lines.append(SAMPLE_DISCLAIMER)
    return "\n".join(lines)
