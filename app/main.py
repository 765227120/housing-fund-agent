from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from app.api.routes import router
from app.config import settings
from app.service import ChatService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = ChatService()
    app.state.metrics = {"requests": 0, "errors": 0, "risk_refusals": 0, "latency_ms_sum": 0.0, "verdicts": {}}
    yield
    app.state.service.close()


app = FastAPI(
    title="离退休公积金提取政策咨询智能体（原型）",
    version="0.1.0",
    description="规则判决 + 事实卡 + 检索 + 受控生成；当前知识库为示例数据。",
    lifespan=lifespan,
)
app.include_router(router)
app.mount("/ui", StaticFiles(directory=Path(__file__).resolve().parent / "static", html=True), name="ui")


@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "docs": "/docs",
        "ui": "/ui/",
        "health": "/healthz",
        "ready": "/readyz",
        "notice": "当前为原型示例知识库，正式使用前必须核验官方政策原文。",
    }


@app.get("/healthz")
def healthz() -> dict:
    return {"status": "ok"}


@app.get("/readyz")
def readyz() -> dict:
    service = app.state.service
    return {
        "status": "ok",
        "facts": len(service.facts.all()),
        "clauses": len(service.retriever.clauses),
        "rules": len(service.rules.rules),
        "llm_mode": service.llm.mode,
    }


@app.get("/v1/version")
def version() -> dict:
    service = app.state.service
    return {
        "name": settings.app_name,
        "version": settings.app_version,
        "facts": len(service.facts.all()),
        "clauses": len(service.retriever.clauses),
        "rules": len(service.rules.rules),
        "llm_mode": service.llm.mode,
    }


@app.get("/metrics")
def metrics() -> dict:
    data = dict(app.state.metrics)
    data["avg_latency_ms"] = round(data.get("latency_ms_sum", 0) / max(data.get("requests", 0), 1), 2)
    return data
