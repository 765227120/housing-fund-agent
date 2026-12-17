from __future__ import annotations

import json
from pathlib import Path

from app.config import settings
from app.rag.index import BM25Index
from app.rag.rerank import rerank
from app.rag.vector import HashingVectorIndex


class Retriever:
    def __init__(self, clauses_path: Path):
        self.clauses_path = clauses_path
        self.clauses = self._load()
        self.index = BM25Index(self.clauses)
        self.vector_index = HashingVectorIndex(self.clauses)

    def _load(self) -> list[dict]:
        docs: list[dict] = []
        with self.clauses_path.open(encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    docs.append(json.loads(line))
        return docs

    def search(self, query: str, region: str | None, top_k: int = 4) -> list[dict]:
        mode = getattr(settings, "retrieval_mode", "hybrid")
        bm25 = self.index.search(query, region, max(top_k, 8))
        if mode == "bm25":
            return [doc for _, doc in bm25[:top_k]]
        vector = self.vector_index.search(query, region, max(top_k, 8))
        if mode == "vector":
            return [doc for _, doc in vector[:top_k]]
        bm25_scores = {doc.get("clause_id", ""): score for score, doc in bm25}
        vector_scores = {doc.get("clause_id", ""): score for score, doc in vector}
        merged: dict[str, dict] = {}
        for _, doc in bm25 + vector:
            merged[doc.get("clause_id", "")] = doc
        ranked = rerank(query, list(merged.values()), bm25_scores, vector_scores, region)
        return ranked[:top_k]

    def get(self, clause_id: str) -> dict | None:
        for clause in self.clauses:
            if clause.get("clause_id") == clause_id:
                return clause
        return None
