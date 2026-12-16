from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.rag.index import BM25Index


def main() -> None:
    path = ROOT / "data" / "processed" / "clauses.jsonl"
    docs = [json.loads(line) for line in path.open(encoding="utf-8") if line.strip()]
    index = BM25Index(docs)
    out = ROOT / "data" / "index" / "bm25_stats.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {
                "documents": len(docs),
                "vocabulary": len(index.idf),
                "avg_doc_len": index.avgdl,
                "note": "BM25 index is rebuilt in memory at startup; this file is for inspection.",
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )
    print(f"indexed {len(docs)} clauses -> {out}")


if __name__ == "__main__":
    main()
