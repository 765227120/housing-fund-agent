from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _env_bool(name: str, default: bool = False) -> bool:
    return os.getenv(name, str(default)).lower() == "true"


@dataclass(frozen=True)
class Settings:
    app_name: str = "housing-fund-agent"
    app_version: str = "0.3.0"
    data_dir: Path = field(default_factory=lambda: Path(os.getenv("DATA_DIR", ROOT / "data")))
    db_path: Path = field(default_factory=lambda: Path(os.getenv("SESSION_DB", ROOT / "data" / "sessions.db")))
    max_input_chars: int = int(os.getenv("MAX_INPUT_CHARS", "1000"))
    session_ttl_hours: int = int(os.getenv("SESSION_TTL_HOURS", "24"))
    top_k: int = int(os.getenv("TOP_K", "4"))
    retrieval_mode: str = os.getenv("RETRIEVAL_MODE", "hybrid")
    rate_limit_per_min: int = int(os.getenv("RATE_LIMIT_PER_MIN", "60"))
    llm_enabled: bool = field(default_factory=lambda: _env_bool("LLM_ENABLED", False))
    llm_base_url: str = field(default_factory=lambda: os.getenv("LLM_BASE_URL", "http://127.0.0.1:8001/v1"))
    llm_api_key: str = field(default_factory=lambda: os.getenv("LLM_API_KEY", ""))
    llm_model: str = field(default_factory=lambda: os.getenv("LLM_MODEL", "Qwen2.5-7B-Instruct"))
    llm_timeout: int = int(os.getenv("LLM_TIMEOUT", "8"))


settings = Settings()

CITY_DISPLAY = {
    "beijing": "北京",
    "shanghai": "上海",
    "guangzhou": "广州",
    "shenzhen": "深圳",
    "chengdu": "成都",
    "hangzhou": "杭州",
    "wuhan": "武汉",
    "nanjing": "南京",
    "suzhou": "苏州",
    "tianjin": "天津",
    "xian": "西安",
}

SLOT_QUESTIONS = {
    "city": "您在哪个城市缴存住房公积金？",
    "retirement_status": "退休手续办完了吗？（已办完 / 正在办 / 还没退休 / 不清楚）",
    "loan_status": "名下还有没结清的公积金贷款吗？（有 / 没有 / 不清楚）",
    "account_status": "账户现在是正常、封存还是被冻结？（正常 / 封存 / 冻结 / 不清楚）",
    "applicant": "是您本人办理，还是家人代办？（本人 / 代办 / 不清楚）",
    "channel_pref": "您想线上办、去柜台，还是跨省通办？（线上 / 线下 / 跨省 / 不清楚）",
    "unit_status": "原单位还在吗？（还在 / 已经没了 / 不清楚）",
}

KEY_SLOTS = ["city", "retirement_status", "loan_status", "account_status"]
