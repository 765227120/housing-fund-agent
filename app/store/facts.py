from __future__ import annotations

import json
from pathlib import Path

from app.models import Citation


REQUIRED = {"fact_id", "region", "topic", "conclusion", "source", "status"}


class FactStore:
    def __init__(self, path: Path):
        self.path = path
        self.facts: dict[str, dict] = {}
        self._load()

    def _load(self) -> None:
        if not self.path.exists():
            raise FileNotFoundError(f"facts file not found: {self.path}")
        with self.path.open(encoding="utf-8") as f:
            for lineno, line in enumerate(f, 1):
                line = line.strip()
                if not line:
                    continue
                item = json.loads(line)
                missing = REQUIRED - set(item)
                if missing:
                    raise ValueError(f"fact line {lineno} missing fields: {sorted(missing)}")
                if item["fact_id"] in self.facts:
                    raise ValueError(f"duplicate fact_id: {item['fact_id']}")
                self.facts[item["fact_id"]] = item

    def get(self, fact_id: str) -> dict | None:
        return self.facts.get(fact_id)

    def all(self) -> list[dict]:
        return list(self.facts.values())

    def citation(self, fact_id: str) -> Citation | None:
        fact = self.get(fact_id)
        if not fact:
            return None
        src = fact.get("source") or {}
        return Citation(
            doc_id=src.get("doc_id", ""),
            title=src.get("title", ""),
            clause=src.get("clause_no") or src.get("clause_id", ""),
            url=src.get("url") or None,
            effective_date=src.get("effective_date") or None,
            quote=src.get("quote") or None,
            sample=fact.get("status") == "sample",
        )

    def citations(self, fact_ids: list[str]) -> list[Citation]:
        result: list[Citation] = []
        seen: set[str] = set()
        for fact_id in fact_ids:
            if fact_id in seen:
                continue
            seen.add(fact_id)
            citation = self.citation(fact_id)
            if citation:
                result.append(citation)
        return result

    def is_sample(self, fact_ids: list[str]) -> bool:
        return any((self.get(fid) or {}).get("status") == "sample" for fid in fact_ids)
