from __future__ import annotations

import hashlib
import time
import uuid
from collections import OrderedDict
from typing import Any

from app.config import settings
from app.dialog.intent import detect_intent
from app.dialog.slots import (
    answer_pending,
    extract_slots,
    is_unknown_answer,
    merge_slots,
    missing_key_slots,
    slot_value,
)
from app.generate.composer import Composer
from app.generate.templates import (
    render_amount_boundary,
    render_conditional_unknown,
    render_help,
    render_need_more_info,
    render_other,
    render_procedure,
    render_rule_explain,
    render_safe_fallback,
)
from app.generate.validator import validate
from app.llm.client import LLMClient
from app.models import ChatResponse, Citation, RuleResult
from app.rag.retriever import Retriever
from app.security import RateLimitError, RateLimiter
from app.rules.engine import RuleEngine
from app.store.facts import FactStore
from app.store.session import SessionStore


def _clause_fact(clause: dict) -> dict:
    return {
        "fact_id": clause.get("clause_id", ""),
        "region": clause.get("region", "national"),
        "topic": "explain",
        "conclusion": clause.get("text", ""),
        "details": clause.get("note", ""),
        "materials": [],
        "channels": [],
        "source": {
            "doc_id": clause.get("doc_id", ""),
            "clause_id": clause.get("clause_id", ""),
            "title": clause.get("title", ""),
            "clause_no": clause.get("clause_no", ""),
            "url": clause.get("url", ""),
            "effective_date": clause.get("effective_date", ""),
            "quote": clause.get("text", ""),
        },
        "status": clause.get("status", "sample"),
    }


def _clause_citation(clause: dict) -> Citation:
    return Citation(
        doc_id=clause.get("doc_id", ""),
        title=clause.get("title", ""),
        clause=clause.get("clause_no", ""),
        url=clause.get("url") or None,
        effective_date=clause.get("effective_date") or None,
        quote=clause.get("text"),
        sample=clause.get("sample", False),
    )


def _looks_like_answer(text: str) -> bool:
    text = (text or "").strip()
    if not text or len(text) > 24:
        return False
    cues = [
        "不清楚", "不知道", "不确定", "没有", "没", "有", "正常", "封存", "冻结",
        "退休", "办完", "正在办", "北京", "上海", "广州", "深圳", "成都", "杭州", "武汉",
    ]
    return any(cue in text for cue in cues)


class ChatService:
    def __init__(
        self,
        facts_path=None,
        clauses_path=None,
        rules_dir=None,
        db_path=None,
    ):
        data_dir = settings.data_dir
        self.facts = FactStore(facts_path or data_dir / "processed" / "facts.jsonl")
        self.rules = RuleEngine(rules_dir or data_dir / "rules", self.facts)
        self.retriever = Retriever(clauses_path or data_dir / "processed" / "clauses.jsonl")
        self.sessions = SessionStore(db_path or settings.db_path, settings.session_ttl_hours)
        self.composer = Composer()
        self.llm = LLMClient()
        self._last_requests: dict[str, tuple[str, float, ChatResponse]] = {}
        self._idempotency_ttl = 60.0
        self._idempotency_max = 1000
        self.rate_limiter = RateLimiter(limit=settings.rate_limit_per_min, window_seconds=60)

    def _faq_ids(self, message: str) -> list[str]:
        if "注销" in message:
            return ["SAMPLE-FAQ-CANCEL"]
        if "封存" in message:
            return ["SAMPLE-FAQ-SEALED"]
        if "结息" in message or "利息" in message:
            return ["SAMPLE-FAQ-INTEREST"]
        if "养老金" in message:
            return ["SAMPLE-FAQ-FUND-VS-PENSION"]
        if "离职" in message:
            return ["SAMPLE-FAQ-RETIRE-VS-RESIGN"]
        return []

    def _facts_for_region(self, region: str | None, topics: set[str] | None = None) -> tuple[list[dict], list[Citation]]:
        ids = ["NAT-RETIRE-001", "NAT-LOAN-001", "NAT-ACCOUNT-001", "NAT-CHANNEL-001"]
        if region:
            for fact in self.facts.all():
                if fact.get("region") == region and (not topics or fact.get("topic") in topics):
                    ids.append(fact["fact_id"])
        ids = list(dict.fromkeys(ids))
        facts = [f for f in (self.facts.get(fid) for fid in ids) if f]
        return facts, self.facts.citations(ids)

    def llm_stream(self, result: ChatResponse, message: str):
        """Stream a low-risk answer through the LLM without changing facts.

        High-risk verdicts stay on the validated template. The caller must
        re-validate the complete LLM output and fall back if it drifts.
        """
        if not self.llm.enabled or result.verdict not in {"rule_explain", "help", "other"}:
            return None
        system = (
            "你是公积金政策咨询助手。只润色下面的回答，不得新增或修改事实、数字、日期、"
            "条款、URL、结论和引用；保持原意，直接输出润色后的完整回答。"
        )
        return self.llm.stream_chat([
            {"role": "system", "content": system},
            {"role": "user", "content": result.reply},
        ])

    def reset(self, session_id: str) -> None:
        self.sessions.reset(session_id)
        self._last_requests.pop(session_id, None)
        self.rate_limiter.reset(session_id)

    def _finish(
        self,
        session_id: str,
        state: dict,
        intent: str,
        verdict: str,
        reply: str,
        citations: list[Citation],
        trace: dict[str, Any],
    ) -> ChatResponse:
        state["last_intent"] = intent
        state["last_verdict"] = verdict
        if verdict == "need_more_info":
            state["pending_slots"] = trace.get("missing_slots", [])
            state["pending_intent"] = intent
        elif verdict in {"chitchat", "help", "other"}:
            # Keep a pending slot question across "好的/谢谢/你能做什么" style turns.
            pass
        else:
            state["pending_slots"] = []
            state["pending_intent"] = None
        self.sessions.save(session_id, state)
        self.sessions.append(session_id, "assistant", reply, trace)
        return ChatResponse(
            session_id=session_id,
            reply=reply,
            verdict=verdict,
            citations=citations,
            state=state,
            trace_id=trace["trace_id"],
            mode=self.llm.mode,
        )

    def handle(self, session_id: str, message: str) -> ChatResponse:
        message = (message or "").strip()[: settings.max_input_chars]
        if not message:
            raise ValueError("message is empty")
        message_hash = hashlib.sha256(message.encode("utf-8")).hexdigest()
        last = self._last_requests.get(session_id)
        if last and last[0] == message_hash and time.time() - last[1] <= self._idempotency_ttl:
            return last[2]
        if not self.rate_limiter.allow(session_id):
            raise RateLimitError("rate limit exceeded; try again later")
        result = self._handle(session_id, message)
        self._last_requests[session_id] = (message_hash, time.time(), result)
        if len(self._last_requests) > self._idempotency_max:
            oldest = min(self._last_requests, key=lambda k: self._last_requests[k][1])
            self._last_requests.pop(oldest, None)
        return result

    def _handle(self, session_id: str, message: str) -> ChatResponse:
        trace_id = uuid.uuid4().hex
        state = self.sessions.get_or_create(session_id)
        state.setdefault("slots", {})
        state.setdefault("unknown_slots", [])
        state["turn"] = int(state.get("turn", 0)) + 1
        turn = state["turn"]
        self.sessions.append(session_id, "user", message, {"trace_id": trace_id})

        intent = detect_intent(message)
        trace: dict[str, Any] = {"trace_id": trace_id, "intent": intent, "turn": turn}

        if intent == "risk_report":
            reply = self.composer.compose(intent, RuleResult(verdict="risk_refusal"), [], [], state["slots"], message)
            return self._finish(session_id, state, intent, "risk_refusal", reply, [], trace)

        if intent == "out_of_scope":
            reply = self.composer.compose(intent, RuleResult(verdict="out_of_scope"), [], [], state["slots"], message)
            return self._finish(session_id, state, intent, "out_of_scope", reply, [], trace)

        if intent == "chitchat":
            reply = self.composer.compose(intent, RuleResult(verdict="chitchat"), [], [], state["slots"], message)
            return self._finish(session_id, state, intent, "chitchat", reply, [], trace)

        if intent == "help":
            reply = render_help()
            return self._finish(session_id, state, intent, "help", reply, [], trace)

        if intent == "amount_query":
            region = slot_value(state["slots"], "city")
            facts, citations = self._facts_for_region(region, {"channel"})
            interest = self.facts.get("SAMPLE-FAQ-INTEREST")
            if interest:
                citations += self.facts.citations(["SAMPLE-FAQ-INTEREST"])
            reply = render_amount_boundary(state["slots"], citations)
            return self._finish(session_id, state, intent, "amount_query", reply, citations, trace)

        # Deterministic extraction first; optional LLM only fills gaps.
        pending_slots = state.get("pending_slots", [])
        updates = extract_slots(message, state["slots"], turn)
        if not updates and pending_slots:
            updates = answer_pending(message, pending_slots, turn)
        if self.llm.enabled:
            for key, item in self.llm.extract_slots(message, state["slots"]).items():
                if key not in updates:
                    item["turn"] = turn
                    updates[key] = item
        slots = merge_slots(state["slots"], updates)
        state["slots"] = slots
        trace["slots"] = slots
        if updates:
            state["unknown_slots"] = [s for s in state.get("unknown_slots", []) if s not in updates]
        region = slot_value(slots, "city")

        if pending_slots and is_unknown_answer(message):
            unknown = list(dict.fromkeys(state.get("unknown_slots", []) + pending_slots))
            state["unknown_slots"] = unknown
            facts, citations = self._facts_for_region(region)
            reply = render_conditional_unknown(pending_slots, slots, facts, citations)
            conditional_intent = state.get("pending_intent") or "eligibility_check"
            return self._finish(session_id, state, conditional_intent, "conditional", reply, citations, trace)

        # Continue the pending flow only when the user actually adds a condition
        # or answers the slot question. Unrelated messages must not reuse old slots.
        explain_cue = any(cue in message for cue in ["什么意思", "是什么", "区别", "为什么", "规定", "怎么算"])
        if updates and set(updates) <= {"applicant", "channel_pref"} and intent in {"other", "special_case"}:
            intent = "procedure_guide"
            trace["intent"] = intent
        elif intent in {"other", "rule_explain"} and not explain_cue and (updates or (pending_slots and _looks_like_answer(message))):
            # "没有贷款，账户封存" is a slot answer, not an explanation request.
            intent = state.get("pending_intent") or "eligibility_check"
            trace["intent"] = intent

        if intent in {"eligibility_check", "special_case"}:
            unresolved = [s for s in state.get("unknown_slots", []) if s in {"retirement_status", "loan_status", "account_status"}]
            if unresolved:
                facts, citations = self._facts_for_region(region)
                reply = render_conditional_unknown(unresolved, slots, facts, citations)
                return self._finish(session_id, state, intent, "conditional", reply, citations, trace)
            if not region:
                missing = missing_key_slots(slots)
                reply = render_need_more_info(missing or ["city"], slots)
                trace["missing_slots"] = missing or ["city"]
                return self._finish(session_id, state, intent, "need_more_info", reply, [], trace)

            # Evaluate first: a clear blocker (unsettled loan/frozen account) should not wait for other slots.
            result = self.rules.evaluate(slots, region)
            trace["rule_id"] = result.rule_id
            trace["verdict"] = result.verdict
            if result.verdict == "need_more_info":
                missing = result.missing_slots or missing_key_slots(slots)
                reply = render_need_more_info(missing, slots)
                trace["missing_slots"] = missing
                return self._finish(session_id, state, intent, "need_more_info", reply, [], trace)

            if result.verdict == "not_covered" and not result.fact_refs:
                result.fact_refs = ["NAT-RETIRE-001", "NAT-CHANNEL-001"]
            fact_objs = [f for f in (self.facts.get(fid) for fid in result.fact_refs) if f]
            citations = self.facts.citations(result.fact_refs)
            reply = self.composer.compose(intent, result, fact_objs, citations, slots, message)
            ok, errors, safe = validate(reply, result.verdict, result.fact_refs, citations, self.facts)
            trace["validation_errors"] = errors
            if not ok:
                reply = safe
            return self._finish(session_id, state, intent, result.verdict, reply, citations, trace)

        if intent == "procedure_guide":
            if not region:
                reply = render_need_more_info(["city"], slots)
                trace["missing_slots"] = ["city"]
                return self._finish(session_id, state, intent, "need_more_info", reply, [], trace)
            facts = [
                f for f in self.facts.all()
                if f.get("region") in {"national", region}
                and f.get("topic") in {"eligibility", "material", "channel"}
            ]
            retrieved = self.retriever.search(message, region, settings.top_k)
            citations = self.facts.citations([f["fact_id"] for f in facts])
            for clause in retrieved:
                citation = _clause_citation(clause)
                if all(c.doc_id != citation.doc_id or c.clause != citation.clause for c in citations):
                    citations.append(citation)
            reply = render_procedure(facts, slots, citations)
            ok, errors, safe = validate(reply, "procedure_guide", [f["fact_id"] for f in facts], citations, self.facts)
            trace["validation_errors"] = errors
            if not ok:
                reply = safe
            return self._finish(session_id, state, intent, "procedure_guide", reply, citations, trace)

        if intent == "rule_explain":
            faq_ids = self._faq_ids(message)
            if faq_ids:
                fact_objs = [f for f in (self.facts.get(fid) for fid in faq_ids) if f]
                citations = self.facts.citations(faq_ids)
                reply = render_rule_explain(fact_objs, citations)
                return self._finish(session_id, state, intent, "rule_explain", reply, citations, trace)
            retrieved = self.retriever.search(message, region, max(settings.top_k, 8))
            keywords = [k for k in ["退休", "离职", "贷款", "冻结", "封存", "材料", "渠道", "异地", "代办", "养老金", "公积金", "注销", "结息", "利息", "金额", "额度"] if k in message]
            if keywords:
                filtered = [
                    c for c in retrieved
                    if any(k in (c.get("title", "") + c.get("text", "")) for k in keywords)
                ]
                if filtered:
                    retrieved = filtered[:2]
            pseudo_facts = [_clause_fact(c) for c in retrieved]
            citations = [_clause_citation(c) for c in retrieved]
            reply = render_rule_explain(pseudo_facts, citations)
            return self._finish(session_id, state, intent, "rule_explain", reply, citations, trace)

        reply = render_other()
        return self._finish(session_id, state, intent, "other", reply, [], trace)

    def close(self) -> None:
        self.sessions.close()
