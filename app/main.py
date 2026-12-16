from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.config import settings
from app.service import ChatService


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.service = ChatService()
    app.state.metrics = {"requests": 0, "errors": 0, "risk_refusals": 0}
    yield
    app.state.service.close()


app = FastAPI(
    title="离退休公积金提取政策咨询智能体（原型）",
    version="0.1.0",
    description="规则判决 + 事实卡 + 检索 + 受控生成；当前知识库为示例数据。",
    lifespan=lifespan,
)
app.include_router(router)


@app.get("/")
def root() -> dict:
    return {
        "name": settings.app_name,
        "docs": "/docs",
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


@app.get("/metrics")
def metrics() -> dict:
    return dict(app.state.metrics)
