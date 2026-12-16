from __future__ import annotations

import re

from app.generate.templates import render_safe_fallback
from app.models import Citation
from app.store.facts import FactStore


BANNED = [
    "包过", "保证到账", "百分百", "内部渠道", "交钱即可", "给钱就能", "不用审核",
]

POLICY_NUMBER = re.compile(r"\d{4}年|\d+个工作日|\d+%|\d+元")
PII_PATTERNS = [
    re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"),
    re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    re.compile(r"(?<!\d)\d{16,19}(?!\d)"),
]


def validate(
    reply: str,
    verdict: str,
    fact_refs: list[str],
    citations: list[Citation],
    facts: FactStore,
) -> tuple[bool, list[str], str]:
    errors: list[str] = []
    if verdict in {"eligible", "blocked", "not_covered"} and not citations:
        errors.append("policy verdict without citations")
    for fact_id in fact_refs:
        if not facts.get(fact_id):
            errors.append(f"unknown fact_ref: {fact_id}")
    for phrase in BANNED:
        if phrase in reply:
            errors.append(f"banned phrase: {phrase}")
    for pattern in PII_PATTERNS:
        if pattern.search(reply):
            errors.append("possible PII in reply")
            break

    source_text = ""
    for citation in citations:
        source_text += (citation.quote or "") + (citation.title or "")
    for num in POLICY_NUMBER.findall(reply):
        if num not in source_text:
            errors.append(f"number not found in cited sources: {num}")

    if errors:
        return False, errors, render_safe_fallback(citations)
    return True, [], reply
