from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "data" / "sources.csv"
REPORT = ROOT / "data" / "review" / "source_report.json"


def check_url(url: str, timeout: int = 8) -> str:
    if not url or url.startswith("待"):
        return "missing"
    if not url.startswith(("http://", "https://")):
        return "invalid"
    # Use system curl first: it uses the OS trust store and follows redirects.
    try:
        proc = subprocess.run(
            ["curl", "-L", "-sS", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", str(timeout), url],
            capture_output=True, text=True, timeout=timeout + 3,
        )
        code = (proc.stdout or "").strip()
        if code and code.isdigit():
            return f"http_{code}"
    except Exception:
        pass
    return "error:curl"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-urls", action="store_true", help="HTTP check official portal URLs")
    parser.add_argument("--strict", action="store_true", help="fail if any source is not verified")
    args = parser.parse_args()

    rows = list(csv.DictReader(SOURCES.open(encoding="utf-8")))
    report = []
    unverified = 0
    for row in rows:
        status = row.get("verification_status") or "needs_review"
        url_status = check_url(row.get("url", "")) if args.check_urls else "not_checked"
        if status != "verified":
            unverified += 1
        report.append({**row, "url_status": url_status})
        print(f"{row.get('source_id','?'):32} {status:14} {url_status:18} {row.get('url','')}")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text(json.dumps({"sources": report, "unverified": unverified}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\nsources={len(rows)} unverified={unverified} report={REPORT}")
    if args.strict and unverified:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
