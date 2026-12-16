from __future__ import annotations

from app.generate import templates
from app.models import Citation, RuleResult


class Composer:
    def compose(
        self,
        intent: str,
        result: RuleResult,
        facts: list[dict],
        citations: list[Citation],
        slots: dict,
        query: str,
    ) -> str:
        if intent == "risk_report":
            return templates.render_risk_refusal()
        if intent == "out_of_scope":
            return templates.render_out_of_scope()
        if intent == "chitchat":
            return templates.render_chitchat()
        if result.verdict == "need_more_info":
            return templates.render_need_more_info(result.missing_slots, slots)
        if result.verdict in {"eligible", "blocked", "not_covered"}:
            return templates.render_eligibility(result, facts, slots, citations)
        if intent == "rule_explain":
            return templates.render_rule_explain(facts, citations)
        if intent == "procedure_guide":
            return templates.render_procedure(facts, slots, citations)
        return templates.render_other()
