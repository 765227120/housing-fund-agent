from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field


Verdict = Literal["eligible", "blocked", "need_more_info", "not_covered", "risk_refusal", "out_of_scope", "chitchat"]


class ChatRequest(BaseModel):
    session_id: str = Field(default="default", max_length=64, pattern=r"^[A-Za-z0-9_-]+$")
    message: str = Field(..., min_length=1, max_length=1000)
    meta: dict[str, Any] = Field(default_factory=dict)


class Citation(BaseModel):
    doc_id: str
    title: str
    clause: str
    url: str | None = None
    effective_date: str | None = None
    quote: str | None = None
    sample: bool = False


class SlotValue(BaseModel):
    value: str | None = None
    source: str = "user"
    turn: int = 0
    confidence: str = "low"


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    verdict: str
    citations: list[Citation] = Field(default_factory=list)
    state: dict[str, Any] = Field(default_factory=dict)
    trace_id: str
    mode: str = "degraded"


class RuleResult(BaseModel):
    verdict: str
    rule_id: str | None = None
    checklist: list[dict[str, Any]] = Field(default_factory=list)
    blockers: list[str] = Field(default_factory=list)
    missing_slots: list[str] = Field(default_factory=list)
    fact_refs: list[str] = Field(default_factory=list)
    region: str | None = None
    coverage: str = "national"
