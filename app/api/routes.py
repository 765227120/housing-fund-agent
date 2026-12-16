from __future__ import annotations

import json
import time

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.organizer_adapter import format_response, parse_request
from app.models import ChatRequest, ChatResponse


router = APIRouter()


def _service(request: Request):
    return request.app.state.service


@router.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request) -> ChatResponse:
    service = _service(request)
    metrics = request.app.state.metrics
    metrics["requests"] += 1
    try:
        result = service.handle(req.session_id, req.message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=500, detail="internal error") from exc
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1
    return result


@router.post("/v1/chat/stream")
def chat_stream(req: ChatRequest, request: Request) -> StreamingResponse:
    """SSE transport demo. Replace the chunk loop with LLM token streaming later."""
    service = _service(request)
    metrics = request.app.state.metrics
    metrics["requests"] += 1
    try:
        result = service.handle(req.session_id, req.message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1

    def event(name: str, data: dict) -> str:
        return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    def generate():
        yield event("meta", {"session_id": result.session_id, "trace_id": result.trace_id})
        text = result.reply
        for i in range(0, len(text), 24):
            yield event("delta", {"text": text[i : i + 24]})
            time.sleep(0.005)
        yield event(
            "done",
            {
                "verdict": result.verdict,
                "citations": [c.model_dump() for c in result.citations],
                "state": result.state,
                "mode": result.mode,
            },
        )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.post("/v1/session/{session_id}/reset")
def reset_session(session_id: str, request: Request) -> dict:
    _service(request).reset(session_id)
    return {"ok": True, "session_id": session_id}


@router.post("/v1/organizer/chat")
def organizer_chat(payload: dict, request: Request) -> dict:
    service = _service(request)
    metrics = request.app.state.metrics
    metrics["requests"] += 1
    try:
        session_id, message = parse_request(payload)
        result = service.handle(session_id, message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1
    return format_response(result)
