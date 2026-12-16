from __future__ import annotations

from typing import Any

from app.models import ChatResponse


def parse_request(payload: dict[str, Any]) -> tuple[str, str]:
    session_id = str(
        payload.get("session_id")
        or payload.get("sessionId")
        or payload.get("conversation_id")
        or "default"
    )
    message = (
        payload.get("message")
        or payload.get("query")
        or payload.get("content")
        or payload.get("text")
    )
    if not message:
        raise ValueError("missing message/query/content")
    return session_id, str(message)


def format_response(result: ChatResponse) -> dict[str, Any]:
    return {
        "answer": result.reply,
        "session_id": result.session_id,
        "verdict": result.verdict,
        "citations": [c.model_dump() for c in result.citations],
        "trace_id": result.trace_id,
        "mode": result.mode,
    }
