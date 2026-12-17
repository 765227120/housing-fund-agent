from __future__ import annotations

import hashlib
import math
from collections import Counter

from app.rag.index import tokenize


class HashingVectorIndex:
    """Lightweight hashing vector index; no external model or dependency.

    This is a lexical vector baseline. A bge/embedding model can replace it
    behind the same search() interface later.
    """

    def __init__(self, docs: list[dict], dim: int = 512):
        self.docs = docs
        self.dim = dim
        self.vectors = [self._embed(d.get("title", "") + " " + d.get("text", "")) for d in docs]

    def _bucket(self, token: str) -> int:
        value = int.from_bytes(hashlib.md5(token.encode("utf-8")).digest()[:8], "big")
        sign = 1.0 if value & 1 else -1.0
        return (value >> 1) % self.dim, sign

    def _embed(self, text: str) -> dict[int, float]:
        counts = Counter(tokenize(text))
        vec: dict[int, float] = {}
        for token, count in counts.items():
            idx, sign = self._bucket(token)
            vec[idx] = vec.get(idx, 0.0) + sign * (1.0 + math.log(count))
        norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
        return {k: v / norm for k, v in vec.items()}

    @staticmethod
    def _cosine(a: dict[int, float], b: dict[int, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(k, 0.0) for k, v in a.items())

    def search(self, query: str, region: str | None, top_k: int = 4) -> list[tuple[float, dict]]:
        allowed = {"national"}
        if region:
            allowed.add(region)
        qvec = self._embed(query)
        scored: list[tuple[float, dict]] = []
        for doc, vec in zip(self.docs, self.vectors):
            if doc.get("region") not in allowed:
                continue
            score = self._cosine(qvec, vec)
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[:top_k]
