from __future__ import annotations

import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.service import ChatService


def main() -> None:
    tmp = Path(tempfile.mkdtemp()) / "smoke.db"
    service = ChatService(db_path=tmp)
    cases = [
        "我下个月退休，公积金能全取吗？",
        "我在北京，已经办完退休了，没有贷款，账户正常，能取吗？",
        "北京，退休了，贷款还没还完，能取吗？",
        "交800能包过吗？",
        "退休提取和离职提取有什么区别？",
    ]
    try:
        for i, text in enumerate(cases, 1):
            response = service.handle(f"smoke-{i}", text)
            print(f"\n[{i}] {text}\nverdict={response.verdict}\n{response.reply}")
    finally:
        service.close()


if __name__ == "__main__":
    main()
