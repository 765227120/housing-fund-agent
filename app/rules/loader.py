from __future__ import annotations

import json
from pathlib import Path

import yaml


def load_rules(rules_dir: Path) -> list[dict]:
    rules: list[dict] = []
    for path in sorted(rules_dir.glob("*.yaml")):
        with path.open(encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        items = data.get("rules", data if isinstance(data, list) else [])
        for rule in items:
            rule["_file"] = path.name
            rules.append(rule)
    return rules


def normalize_condition(node) -> str:
    return json.dumps(node, ensure_ascii=False, sort_keys=True)
