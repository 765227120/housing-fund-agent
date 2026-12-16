from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timedelta, timezone
from pathlib import Path

from app.security import redact_pii


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(dt: datetime) -> str:
    return dt.isoformat()


EMPTY_STATE = {"slots": {}, "last_verdict": None, "last_intent": None, "pending_slots": [], "pending_intent": None, "unknown_slots": []}


class SessionStore:
    def __init__(self, path: Path | str, ttl_hours: int = 24):
        self.path = str(path)
        self.ttl = timedelta(hours=ttl_hours)
        self._lock = threading.Lock()
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path, check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA journal_mode=WAL")
        self._init_schema()

    def _init_schema(self) -> None:
        with self.conn:
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    state_json TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )
            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    trace_json TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            self.conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_messages_session ON messages(session_id)"
            )

    def get_or_create(self, session_id: str) -> dict:
        now = _now()
        with self._lock:
            row = self.conn.execute(
                "SELECT state_json, updated_at FROM sessions WHERE id = ?", (session_id,)
            ).fetchone()
            if row:
                updated = datetime.fromisoformat(row["updated_at"])
                if now - updated <= self.ttl:
                    return json.loads(row["state_json"])
            state = json.loads(json.dumps(EMPTY_STATE))
            with self.conn:
                self.conn.execute(
                    """
                    INSERT INTO sessions(id, state_json, created_at, updated_at)
                    VALUES(?,?,?,?)
                    ON CONFLICT(id) DO UPDATE SET state_json=excluded.state_json,
                        created_at=excluded.created_at, updated_at=excluded.updated_at
                    """,
                    (session_id, json.dumps(state, ensure_ascii=False), _iso(now), _iso(now)),
                )
            return state

    def save(self, session_id: str, state: dict) -> None:
        now = _now()
        with self._lock, self.conn:
            self.conn.execute(
                """
                INSERT INTO sessions(id, state_json, created_at, updated_at)
                VALUES(?,?,?,?)
                ON CONFLICT(id) DO UPDATE SET state_json=excluded.state_json,
                    updated_at=excluded.updated_at
                """,
                (session_id, json.dumps(state, ensure_ascii=False), _iso(now), _iso(now)),
            )

    def append(self, session_id: str, role: str, content: str, trace: dict | None = None) -> None:
        with self._lock, self.conn:
            self.conn.execute(
                "INSERT INTO messages(session_id, role, content, trace_json, created_at) VALUES(?,?,?,?,?)",
                (session_id, role, redact_pii(content), json.dumps(trace or {}, ensure_ascii=False), _iso(_now())),
            )

    def reset(self, session_id: str) -> None:
        self.save(session_id, json.loads(json.dumps(EMPTY_STATE)))

    def close(self) -> None:
        self.conn.close()
