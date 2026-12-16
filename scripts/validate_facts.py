from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.store.facts import FactStore
from app.rules.engine import RuleEngine


def main() -> int:
    data = ROOT / "data"
    facts = FactStore(data / "processed" / "facts.jsonl")
    clauses = {}
    with (data / "processed" / "clauses.jsonl").open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                clauses[item["clause_id"]] = item
    errors: list[str] = []
    for fact in facts.all():
        clause_id = (fact.get("source") or {}).get("clause_id")
        if clause_id and clause_id not in clauses:
            errors.append(f"{fact['fact_id']}: source clause not found: {clause_id}")
        if fact.get("status") == "sample" and not fact.get("sample_note"):
            errors.append(f"{fact['fact_id']}: sample fact should include sample_note")
    try:
        engine = RuleEngine(data / "rules", facts)
    except Exception as exc:
        errors.append(f"rule validation failed: {exc}")
        engine = None
    print(f"facts: {len(facts.all())}, clauses: {len(clauses)}, rules: {len(engine.rules) if engine else 0}")
    if errors:
        print("\n".join(f"- {e}" for e in errors))
        return 1
    print("validation ok")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
