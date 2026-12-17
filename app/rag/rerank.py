from __future__ import annotations

from app.rag.index import tokenize


def _norm(values: dict[str, float]) -> dict[str, float]:
    if not values:
        return {}
    high = max(values.values())
    low = min(values.values())
    if high == low:
        return {k: 1.0 for k in values}
    return {k: (v - low) / (high - low) for k, v in values.items()}


def rerank(
    query: str,
    docs: list[dict],
    bm25_scores: dict[str, float],
    vector_scores: dict[str, float],
    region: str | None,
) -> list[dict]:
    """Small lexical reranker: BM25 + hashing vector + title/region/term coverage."""
    q_terms = set(tokenize(query))
    bm25_norm = _norm(bm25_scores)
    vector_norm = _norm(vector_scores)
    scored: list[tuple[float, dict]] = []
    for doc in docs:
        key = doc.get("clause_id", "")
        text = doc.get("title", "") + " " + doc.get("text", "")
        terms = set(tokenize(text))
        coverage = len(q_terms & terms) / max(len(q_terms), 1)
        title_terms = set(tokenize(doc.get("title", "")))
        title_boost = 0.08 if q_terms & title_terms else 0.0
        region_boost = 0.06 if region and doc.get("region") == region else 0.0
        score = (
            0.55 * bm25_norm.get(key, 0.0)
            + 0.30 * vector_norm.get(key, 0.0)
            + 0.15 * coverage
            + title_boost
            + region_boost
        )
        scored.append((score, doc))
    scored.sort(key=lambda item: item[0], reverse=True)
    return [doc for _, doc in scored]
