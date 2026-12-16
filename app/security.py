from __future__ import annotations

import re
import time
from collections import defaultdict, deque


PII_PATTERNS = [
    (re.compile(r"(?<!\d)\d{17}[\dXx](?!\d)"), "[身份证号]"),
    (re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"), "[手机号]"),
    (re.compile(r"(?<!\d)\d{16,19}(?!\d)"), "[银行卡号]"),
]


def redact_pii(text: str) -> str:
    if not text:
        return text
    result = text
    for pattern, replacement in PII_PATTERNS:
        result = pattern.sub(replacement, result)
    return result


class RateLimitError(Exception):
    pass


class RateLimiter:
    """Small in-memory sliding-window limiter for the prototype."""

    def __init__(self, limit: int = 60, window_seconds: int = 60):
        self.limit = limit
        self.window = window_seconds
        self._events: dict[str, deque[float]] = defaultdict(deque)

    def reset(self, key: str) -> None:
        self._events.pop(key, None)

    def allow(self, key: str) -> bool:
        now = time.time()
        events = self._events[key]
        while events and now - events[0] > self.window:
            events.popleft()
        if len(events) >= self.limit:
            return False
        events.append(now)
        return True
