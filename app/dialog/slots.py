from __future__ import annotations

from pathlib import Path

import yaml

from app.config import KEY_SLOTS, SLOT_QUESTIONS, settings


def _load_map(path: Path) -> dict:
    with path.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


COLLOQUIAL = _load_map(settings.data_dir / "colloquial_map.yaml")

DISPLAY_VALUES = {
    "completed": "已办完退休",
    "in_progress": "正在办退休",
    "not_retired": "还没退休",
    "normal": "正常",
    "sealed": "封存",
    "frozen": "冻结",
    "settled": "无未结清贷款",
    "unsettled": "有未结清贷款",
    "self": "本人办理",
    "agent": "代办",
    "dissolved": "单位已灭失",
    "online": "线上",
    "offline": "线下",
    "cross_province": "跨省通办",
}


def display_value(slot: str, value: str | None) -> str:
    if value is None:
        return "不清楚"
    if slot == "city":
        from app.config import CITY_DISPLAY
        return CITY_DISPLAY.get(value, value)
    return DISPLAY_VALUES.get(value, value)


def _best_match(text: str, mapping: dict, aliases: dict) -> str | None:
    """Return the longest matching value; prefer explicit/long phrases."""
    candidates: list[tuple[int, str]] = []
    for value, phrases in mapping.items():
        for phrase in phrases:
            if phrase in text:
                candidates.append((len(phrase), value))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def extract_slots(text: str, current: dict | None = None, turn: int = 1) -> dict[str, dict]:
    """Deterministic slot extraction. Never guesses when the user is ambiguous."""
    current = current or {}
    text = text or ""
    updates: dict[str, dict] = {}

    for slot in ("city", "retirement_status", "account_status", "loan_status", "applicant", "unit_status", "channel_pref"):
        mapping = COLLOQUIAL.get(slot) or {}
        value = _best_match(text, mapping, {})
        if value and (current.get(slot, {}).get("value") != value):
            updates[slot] = {
                "value": value,
                "source": "rule",
                "turn": turn,
                "confidence": "high",
            }
    return updates


def merge_slots(current: dict, updates: dict) -> dict:
    merged = dict(current or {})
    for slot, item in updates.items():
        merged[slot] = item
    return merged


def slot_value(slots: dict, slot: str) -> str | None:
    item = (slots or {}).get(slot)
    if isinstance(item, dict):
        return item.get("value")
    return item


def missing_key_slots(slots: dict) -> list[str]:
    return [slot for slot in KEY_SLOTS if not slot_value(slots, slot)]


def missing_questions(missing: list[str]) -> list[str]:
    return [SLOT_QUESTIONS.get(slot, slot) for slot in missing[:3]]


SHORT_ANSWERS = {
    "loan_status": {"没有": "settled", "无": "settled", "没": "settled", "有": "unsettled", "没还完": "unsettled", "未结清": "unsettled"},
    "account_status": {"正常": "normal", "封存": "sealed", "冻结": "frozen"},
    "retirement_status": {"办完了": "completed", "已经办了": "completed", "还没": "not_retired", "正在办": "in_progress"},
}


def answer_pending(text: str, pending: list[str], turn: int = 1) -> dict[str, dict]:
    """When exactly one slot is pending, accept a short yes/no/state answer."""
    if len(pending) != 1:
        return {}
    slot = pending[0]
    value = SHORT_ANSWERS.get(slot, {}).get(text.strip())
    if not value:
        return {}
    return {slot: {"value": value, "source": "user", "turn": turn, "confidence": "high"}}


UNKNOWN_CUES = ["不清楚", "不知道", "不确定", "说不好", "记不清", "不想说", "不方便说"]


def is_unknown_answer(text: str) -> bool:
    return any(cue in (text or "") for cue in UNKNOWN_CUES)
