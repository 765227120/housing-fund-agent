from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUEUE = ROOT / "data" / "review" / "review_queue.csv"
SUMMARY = ROOT / "data" / "review" / "review_summary.json"


def main() -> int:
    if not QUEUE.exists():
        raise SystemExit(f"queue not found: {QUEUE}; run scripts/build_review_queue.py")
    rows = list(csv.DictReader(QUEUE.open(encoding="utf-8")))
    counts = Counter((r.get("review_status") or "pending") for r in rows)
    approved = [r for r in rows if r.get("review_status") == "approved"]
    rejected = [r for r in rows if r.get("review_status") == "rejected"]
    summary = {"total": len(rows), "counts": dict(counts), "approved_ids": [r["id"] for r in approved], "rejected_ids": [r["id"] for r in rejected]}
    SUMMARY.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
