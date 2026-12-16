from __future__ import annotations

import json
from pathlib import Path

from app.rag.index import BM25Index


class Retriever:
    def __init__(self, clauses_path: Path):
        self.clauses_path = clauses_path
        self.clauses = self._load()
        self.index = BM25Index(self.clauses)

    def _load(self) -> list[dict]:
        docs: list[dict] = []
        with self.clauses_path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    docs.append(json.loads(line))
        return docs

    def search(self, query: str, region: str | None, top_k: int = 4) -> list[dict]:
        return [doc for _, doc in self.index.search(query, region, top_k)]

    def get(self, clause_id: str) -> dict | None:
        for clause in self.clauses:
            if clause.get("clause_id") == clause_id:
                return clause
        return None
