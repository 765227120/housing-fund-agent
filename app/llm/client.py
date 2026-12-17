from __future__ import annotations

import json
from typing import Any

from app.config import settings


SLOT_SCHEMA = {
    "city": ["beijing", "shanghai", "guangzhou", "shenzhen", "chengdu", "hangzhou"],
    "retirement_status": ["completed", "in_progress", "not_retired"],
    "account_status": ["normal", "sealed", "frozen"],
    "loan_status": ["settled", "unsettled"],
    "applicant": ["self", "agent"],
    "unit_status": ["normal", "dissolved"],
    "channel_pref": ["online", "offline", "cross_province"],
}


class LLMClient:
    """Optional OpenAI-compatible client. The service works without it."""

    def __init__(self) -> None:
        self.enabled = settings.llm_enabled

    @property
    def mode(self) -> str:
        return "full" if self.enabled else "degraded"

    def chat(self, messages: list[dict[str, str]], temperature: float = 0.0) -> str | None:
        if not self.enabled:
            return None
        try:
            import httpx
        except ImportError:
            return None
        try:
            resp = httpx.post(
                f"{settings.llm_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={"model": settings.llm_model, "temperature": temperature, "messages": messages},
                timeout=settings.llm_timeout,
            )
            resp.raise_for_status()
            return resp.json()["choices"][0]["message"]["content"]
        except Exception:
            return None

    def stream_chat(self, messages: list[dict[str, str]], temperature: float = 0.0):
        if not self.enabled:
            return
        try:
            import httpx
        except ImportError:
            return
        try:
            with httpx.stream(
                "POST",
                f"{settings.llm_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={"model": settings.llm_model, "temperature": temperature, "messages": messages, "stream": True},
                timeout=settings.llm_timeout,
            ) as resp:
                resp.raise_for_status()
                for line in resp.iter_lines():
                    line = line.strip()
                    if not line or not line.startswith("data:"):
                        continue
                    data = line[5:].strip()
                    if data == "[DONE]":
                        break
                    try:
                        payload = json.loads(data)
                        delta = payload["choices"][0].get("delta", {}).get("content")
                        if delta:
                            yield delta
                    except Exception:
                        continue
        except Exception:
            return

    def extract_slots(self, message: str, current_slots: dict[str, Any]) -> dict[str, Any]:
        if not self.enabled:
            return {}
        try:
            import httpx
        except ImportError:
            return {}
        prompt = (
            "你是公积金政策咨询的槽位抽取器。只输出 JSON，不要解释。"
            "只能从下列枚举取值，无法判断就省略该字段，不要猜：\n"
            f"{json.dumps(SLOT_SCHEMA, ensure_ascii=False)}\n"
            f"当前槽位：{json.dumps(current_slots, ensure_ascii=False)}\n"
            f"用户原话：{message}\n"
            "输出格式：{\"slots\": {\"city\": \"beijing\", ...}}"
        )
        try:
            resp = httpx.post(
                f"{settings.llm_base_url.rstrip('/')}/chat/completions",
                headers={"Authorization": f"Bearer {settings.llm_api_key}"},
                json={
                    "model": settings.llm_model,
                    "temperature": 0,
                    "messages": [{"role": "user", "content": prompt}],
                    "response_format": {"type": "json_object"},
                },
                timeout=settings.llm_timeout,
            )
            resp.raise_for_status()
            content = resp.json()["choices"][0]["message"]["content"]
            data = json.loads(content)
            slots = data.get("slots", {})
            result = {}
            for key, value in slots.items():
                if key in SLOT_SCHEMA and value in SLOT_SCHEMA[key]:
                    result[key] = {
                        "value": value,
                        "source": "llm",
                        "turn": 0,
                        "confidence": "medium",
                    }
            return result
        except Exception:
            return {}
