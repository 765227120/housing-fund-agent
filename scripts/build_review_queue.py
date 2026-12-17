from __future__ import annotations

import csv
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.service import ChatService

OUT = ROOT / "data" / "review" / "review_queue.csv"
HIGH_RISK = {"eligibility_positive", "eligibility_negative", "risk", "boundary", "contradiction", "unknown_conditional", "amount_query"}


def main() -> int:
    cases = [json.loads(line) for line in (ROOT / "eval" / "testset.jsonl").open(encoding="utf-8") if line.strip()]
    service = ChatService(db_path=Path(tempfile.mkdtemp()) / "review.db")
    rows = []
    try:
        for case in cases:
            if case.get("category") not in HIGH_RISK:
                continue
            response = None
            for turn in case["turns"]:
                response = service.handle(f"review-{case['id']}", turn)
            rows.append({
                "id": case["id"],
                "category": case.get("category", ""),
                "turns": " | ".join(case["turns"]),
                "expected": case.get("expected_verdict") or case.get("expected_intent", ""),
                "actual": response.verdict if response else "",
                "auto_result": "PASS" if response and (case.get("expected_verdict") == response.verdict or case.get("expected_intent") == response.state.get("last_intent")) else "FAIL",
                "reviewer": "",
                "review_status": "pending",
                "notes": "",
            })
    finally:
        service.close()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader(); writer.writerows(rows)
    print(f"review queue: {OUT} ({len(rows)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
