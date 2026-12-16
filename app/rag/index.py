from __future__ import annotations

import math
import re
from collections import Counter


def tokenize(text: str) -> list[str]:
    text = (text or "").lower()
    tokens = re.findall(r"[a-z0-9]+|[一-鿿]", text)
    # Chinese bigrams improve recall for short policy queries.
    chinese = re.findall(r"[一-鿿]+", text)
    for run in chinese:
        for i in range(len(run) - 1):
            tokens.append(run[i : i + 2])
    return tokens


class BM25Index:
    def __init__(self, docs: list[dict], k1: float = 1.5, b: float = 0.75):
        self.docs = docs
        self.k1 = k1
        self.b = b
        self.doc_tokens = [tokenize((d.get("title", "") + " " + d.get("text", ""))) for d in docs]
        self.doc_len = [len(tokens) for tokens in self.doc_tokens]
        self.avgdl = sum(self.doc_len) / max(len(self.doc_len), 1)
        self.tf = [Counter(tokens) for tokens in self.doc_tokens]
        df: Counter[str] = Counter()
        for tokens in self.doc_tokens:
            for term in set(tokens):
                df[term] += 1
        n = max(len(docs), 1)
        self.idf = {term: math.log(1 + (n - freq + 0.5) / (freq + 0.5)) for term, freq in df.items()}

    def search(self, query: str, region: str | None, top_k: int = 4) -> list[tuple[float, dict]]:
        allowed = {"national"}
        if region:
            allowed.add(region)
        q_tokens = tokenize(query)
        scored: list[tuple[float, dict]] = []
        for idx, doc in enumerate(self.docs):
            if doc.get("region") not in allowed:
                continue
            score = 0.0
            for term in q_tokens:
                if term not in self.tf[idx]:
                    continue
                freq = self.tf[idx][term]
                denom = freq + self.k1 * (1 - self.b + self.b * self.doc_len[idx] / max(self.avgdl, 1e-9))
                score += self.idf.get(term, 0.0) * (freq * (self.k1 + 1)) / max(denom, 1e-9)
            if score > 0:
                scored.append((score, doc))
        scored.sort(key=lambda item: item[0], reverse=True)
        return scored[:top_k]
