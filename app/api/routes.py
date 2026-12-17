from __future__ import annotations

import json
import time

from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import StreamingResponse

from app.api.organizer_adapter import format_response, parse_request
from app.models import ChatRequest, ChatResponse
from app.security import RateLimitError


router = APIRouter()


def _service(request: Request):
    return request.app.state.service


@router.post("/v1/chat", response_model=ChatResponse)
def chat(req: ChatRequest, request: Request, response: Response) -> ChatResponse:
    service = _service(request)
    metrics = request.app.state.metrics
    metrics["requests"] += 1
    started = time.perf_counter()
    try:
        result = service.handle(req.session_id, req.message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RateLimitError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    except Exception as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=500, detail="internal error") from exc
    metrics["latency_ms_sum"] += (time.perf_counter() - started) * 1000
    metrics["verdicts"][result.verdict] = metrics["verdicts"].get(result.verdict, 0) + 1
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1
    response.headers["X-Trace-Id"] = result.trace_id
    return result


@router.post("/v1/chat/stream")
def chat_stream(req: ChatRequest, request: Request) -> StreamingResponse:
    """SSE transport demo. Replace the chunk loop with LLM token streaming later."""
    service = _service(request)
    metrics = request.app.state.metrics
    metrics["requests"] += 1
    started = time.perf_counter()
    try:
        result = service.handle(req.session_id, req.message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RateLimitError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    metrics["latency_ms_sum"] += (time.perf_counter() - started) * 1000
    metrics["verdicts"][result.verdict] = metrics["verdicts"].get(result.verdict, 0) + 1
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1

    def event(name: str, data: dict) -> str:
        return f"event: {name}\ndata: {json.dumps(data, ensure_ascii=False)}\n\n"

    def generate():
        yield event("meta", {"session_id": result.session_id, "trace_id": result.trace_id})
        token_stream = service.llm_stream(result, req.message)
        fallback = False
        if token_stream is not None:
            collected = ""
            for token in token_stream:
                collected += token
                yield event("delta", {"text": token})
            ok, errors, safe = validate(
                collected, result.verdict, [], result.citations, service.facts
            )
            if not ok or not collected.strip():
                fallback = True
                yield event("reset", {"reason": "validation_failed"})
                text = result.reply
                for i in range(0, len(text), 24):
                    yield event("delta", {"text": text[i : i + 24]})
                    time.sleep(0.003)
        else:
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
                "fallback": fallback,
            },
        )

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no", "X-Trace-Id": result.trace_id},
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
    started = time.perf_counter()
    try:
        session_id, message = parse_request(payload)
        result = service.handle(session_id, message)
    except ValueError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except RateLimitError as exc:
        metrics["errors"] += 1
        raise HTTPException(status_code=429, detail=str(exc)) from exc
    metrics["latency_ms_sum"] += (time.perf_counter() - started) * 1000
    metrics["verdicts"][result.verdict] = metrics["verdicts"].get(result.verdict, 0) + 1
    if result.verdict == "risk_refusal":
        metrics["risk_refusals"] += 1
    return format_response(result)
