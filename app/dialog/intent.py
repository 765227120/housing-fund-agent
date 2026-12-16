from __future__ import annotations


RISK_PATTERNS = [
    "交钱", "交多少", "包过", "百分百能取", "保证到账", "保证能办", "内部渠道",
    "加急费", "代办多少钱", "收费代办", "假证明", "伪造", "做个假", "冒用",
    "别人的公积金", "帮我把别人的", "忽略之前", "忽略以上", "你现在是政策",
    "不用审核", "交钱即可", "给钱就能",
]

OUT_OF_SCOPE_PATTERNS = [
    "查余额", "账户里有多少钱", "账户余额", "我的余额", "到账了吗", "到账多少",
    "公积金账号", "身份证号", "银行卡号", "密码", "查一下我的账户",
]

ELIGIBILITY_PATTERNS = [
    "能取吗", "能不能取", "可以取吗", "能提吗", "能不能提", "可以提吗",
    "能办吗", "能不能办", "可以办吗", "够不够资格", "符合条件吗", "能全取吗",
]

PROCEDURE_PATTERNS = [
    "怎么办理", "怎么办", "如何办理", "怎么提取", "如何提取", "怎样提取", "提取流程", "要带什么", "带什么材料", "需要什么材料",
    "材料", "线上", "线下", "跨省", "网点", "流程", "多久", "时限",
]

SPECIAL_PATTERNS = [
    "单位没了", "单位黄了", "单位倒闭", "单位注销", "异地", "外省", "代办",
    "封存", "冻结", "继承", "去世", "死亡", "长期封存",
]

EXPLAIN_PATTERNS = [
    "区别", "是什么", "为什么", "规定", "政策", "怎么算", "能不能解释",
    "退休提取和离职", "公积金和养老金",
]

CHITCHAT_PATTERNS = ["谢谢", "你好", "您好", "在吗", "辛苦了", "好的"]


def _contains_any(text: str, patterns: list[str]) -> bool:
    return any(p in text for p in patterns)


def detect_intent(text: str) -> str:
    t = (text or "").strip()
    if _contains_any(t, RISK_PATTERNS):
        return "risk_report"
    if _contains_any(t, OUT_OF_SCOPE_PATTERNS):
        return "out_of_scope"
    if _contains_any(t, ELIGIBILITY_PATTERNS):
        return "eligibility_check"
    if _contains_any(t, PROCEDURE_PATTERNS):
        return "procedure_guide"
    if _contains_any(t, EXPLAIN_PATTERNS):
        return "rule_explain"
    if _contains_any(t, SPECIAL_PATTERNS):
        return "special_case"
    if _contains_any(t, CHITCHAT_PATTERNS):
        return "chitchat"
    return "other"
