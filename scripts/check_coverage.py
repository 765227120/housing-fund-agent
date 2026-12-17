from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.config import CITY_DISPLAY
from app.rules.engine import RuleEngine
from app.store.facts import FactStore

CITIES = ["beijing", "shanghai", "guangzhou", "shenzhen", "chengdu", "hangzhou", "nanjing", "wuhan", "suzhou", "tianjin"]
EXPECTED_TOPICS = {"eligibility", "material", "channel"}


def main() -> int:
    data = ROOT / "data"
    facts = FactStore(data / "processed" / "facts.jsonl")
    rules = RuleEngine(data / "rules", facts)
    clauses = {
        json.loads(line)["clause_id"]
        for line in (data / "processed" / "clauses.jsonl").open(encoding="utf-8")
        if line.strip()
    }

    rows = []
    failed = False
    for region in CITIES:
        city_facts = [f for f in facts.all() if f.get("region") == region]
        topics = {f.get("topic") for f in city_facts}
        missing_topics = EXPECTED_TOPICS - topics
        city_rules = [r for r in rules.rules if r.get("region") == region and (r.get("then") or {}).get("verdict") == "eligible"]
        bad_sources = [
            f["fact_id"] for f in city_facts
            if (f.get("source") or {}).get("clause_id") and (f.get("source") or {}).get("clause_id") not in clauses
        ]
        ok = not missing_topics and bool(city_rules) and not bad_sources
        failed = failed or not ok
        rows.append((region, CITY_DISPLAY.get(region, region), len(city_facts), len(city_rules), ",".join(sorted(missing_topics)) or "-", ",".join(bad_sources) or "-", ok))

    print("| 城市 | 事实卡 | 资格规则 | 缺失主题 | 无效来源 | 结果 |")
    print("| --- | ---: | ---: | --- | --- | --- |")
    for region, city, nf, nr, mt, bs, ok in rows:
        print(f"| {city}（{region}） | {nf} | {nr} | {mt} | {bs} | {'OK' if ok else 'MISSING'} |")
    print("\n覆盖检查：", "通过" if not failed else "存在缺口")
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
