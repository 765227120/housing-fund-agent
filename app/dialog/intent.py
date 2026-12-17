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

AMOUNT_PATTERNS = [
    "能取多少", "能提多少", "能取多少钱", "能提多少钱", "能到账多少",
    "能拿多少", "能取出来多少", "能提出来多少", "最多能取", "最多能提",
    "能领多少", "最多能领",
]

HELP_PATTERNS = [
    "你能做什么", "能做什么", "能干嘛", "怎么用", "使用说明", "帮助",
]

ELIGIBILITY_PATTERNS = [
    "能取吗", "能不能取", "可以取吗", "能提吗", "能不能提", "可以提吗",
    "能办吗", "能不能办", "可以办吗", "够不够资格", "符合条件吗", "能全取吗",
    "我想提取", "想提取公积金", "要提取公积金", "办理提取", "能取出来吗",
    "能不能取出来", "取出来", "能领吗", "能不能领",
]

PROCEDURE_PATTERNS = [
    "怎么办理", "怎么办", "如何办理", "怎么提取", "如何提取", "怎样提取", "怎么取", "如何取", "怎样取", "提取流程", "要带什么", "带什么材料", "需要什么材料",
    "材料", "线上", "线下", "跨省", "网点", "流程", "多久", "多长时间", "几天", "时限", "转移接续", "转移",
    "网上", "手机办", "APP", "入口", "到账时间",
]

SPECIAL_PATTERNS = [
    "单位没了", "单位黄了", "单位倒闭", "单位注销", "异地", "外省", "代办",
    "封存", "冻结", "继承", "去世", "死亡", "长期封存",
]

EXPLAIN_PATTERNS = [
    "区别", "是什么", "为什么", "规定", "政策", "怎么算", "能不能解释",
    "退休提取和离职", "公积金和养老金", "养老金", "注销", "结息", "利息",
    "额度", "金额", "账户封存",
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
    if _contains_any(t, AMOUNT_PATTERNS):
        return "amount_query"
    if _contains_any(t, ELIGIBILITY_PATTERNS):
        return "eligibility_check"
    if _contains_any(t, PROCEDURE_PATTERNS):
        return "procedure_guide"
    if _contains_any(t, EXPLAIN_PATTERNS):
        return "rule_explain"
    if _contains_any(t, SPECIAL_PATTERNS):
        return "special_case"
    if _contains_any(t, HELP_PATTERNS):
        return "help"
    if _contains_any(t, CHITCHAT_PATTERNS):
        return "chitchat"
    return "other"
