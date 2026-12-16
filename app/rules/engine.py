from __future__ import annotations

from collections import defaultdict
from pathlib import Path

from app.models import RuleResult
from app.rules.loader import load_rules, normalize_condition
from app.store.facts import FactStore


def _slot_value(slots: dict, slot: str):
    item = (slots or {}).get(slot)
    if isinstance(item, dict):
        return item.get("value")
    return item


def tri_eval(node, slots: dict) -> bool | None:
    """Three-valued evaluation: True / False / None (unknown)."""
    if node is None:
        return True
    if isinstance(node, list):
        values = [tri_eval(item, slots) for item in node]
        if any(v is False for v in values):
            return False
        if any(v is None for v in values):
            return None
        return True
    if not isinstance(node, dict):
        return False
    if "all" in node:
        values = [tri_eval(item, slots) for item in node["all"]]
        if any(v is False for v in values):
            return False
        if any(v is None for v in values):
            return None
        return True
    if "any" in node:
        values = [tri_eval(item, slots) for item in node["any"]]
        if any(v is True for v in values):
            return True
        if any(v is None for v in values):
            return None
        return False
    if "not" in node:
        value = tri_eval(node["not"], slots)
        return None if value is None else not value

    slot = node.get("slot")
    if not slot:
        return False
    value = _slot_value(slots, slot)
    if value is None:
        return None

    if "eq" in node:
        return value == node["eq"]
    if "neq" in node:
        return value != node["neq"]
    if "in" in node:
        return value in node["in"]
    if "not_in" in node:
        return value not in node["not_in"]
    if "exists" in node:
        return (value is not None) == bool(node["exists"])
    return False


def _missing_slots(node, slots: dict) -> list[str]:
    found: list[str] = []
    if isinstance(node, list):
        for item in node:
            found += _missing_slots(item, slots)
    elif isinstance(node, dict):
        if "all" in node:
            for item in node["all"]:
                found += _missing_slots(item, slots)
        elif "any" in node:
            for item in node["any"]:
                found += _missing_slots(item, slots)
        elif "not" in node:
            found += _missing_slots(node["not"], slots)
        elif node.get("slot") and _slot_value(slots, node["slot"]) is None:
            found.append(node["slot"])
    return list(dict.fromkeys(found))


class RuleEngine:
    def __init__(self, rules_dir: Path, facts: FactStore):
        self.facts = facts
        self.rules = load_rules(rules_dir)
        self._validate()

    def _validate(self) -> None:
        seen = set()
        groups: dict[str, set[str]] = defaultdict(set)
        for rule in self.rules:
            rid = rule.get("id")
            if not rid:
                raise ValueError(f"rule missing id in {rule.get('_file')}")
            if rid in seen:
                raise ValueError(f"duplicate rule id: {rid}")
            seen.add(rid)
            if not rule.get("region"):
                raise ValueError(f"rule {rid} missing region")
            then = rule.get("then") or {}
            if not then.get("verdict"):
                raise ValueError(f"rule {rid} missing then.verdict")
            for fact_id in then.get("fact_refs", []):
                if not self.facts.get(fact_id):
                    raise ValueError(f"rule {rid} references unknown fact: {fact_id}")
            for item in then.get("checklist", []):
                fid = item.get("fact_id")
                if fid and not self.facts.get(fid):
                    raise ValueError(f"rule {rid} checklist references unknown fact: {fid}")
            key = f"{rule['region']}|{normalize_condition(rule.get('when'))}"
            groups[key].add(then["verdict"])
        for key, verdicts in groups.items():
            if len(verdicts) > 1:
                raise ValueError(f"rule conflict for {key}: {sorted(verdicts)}")

    def _applicable(self, region: str | None) -> list[dict]:
        result = [r for r in self.rules if r.get("region") == "national"]
        if region and region != "national":
            result += [r for r in self.rules if r.get("region") == region]
        result.sort(key=lambda r: (0 if region and r.get("region") == region else 1, -int(r.get("priority", 0))))
        return result

    def evaluate(self, slots: dict, region: str | None) -> RuleResult:
        applicable = self._applicable(region)
        if not applicable:
            return RuleResult(verdict="not_covered", region=region, coverage="none")

        matches: list[tuple[dict, dict, bool | None]] = []
        missing: list[str] = []
        for rule in applicable:
            value = tri_eval(rule.get("when"), slots)
            matches.append((rule, rule.get("then") or {}, value))
            if value is None:
                missing += _missing_slots(rule.get("when"), slots)

        blocked = [(r, t) for r, t, v in matches if v is True and t.get("verdict") == "blocked"]
        if blocked:
            rule, then = blocked[0]
            checklist: list[dict] = []
            blockers: list[str] = []
            fact_refs: list[str] = []
            for r, t in blocked:
                checklist += t.get("checklist", [])
                blockers += t.get("blockers", [])
                fact_refs += t.get("fact_refs", [])
            return RuleResult(
                verdict="blocked",
                rule_id=rule.get("id"),
                checklist=checklist,
                blockers=list(dict.fromkeys(blockers)),
                fact_refs=list(dict.fromkeys(fact_refs)),
                region=region,
                coverage=self._coverage(region, rule),
            )

        positive = [(r, t) for r, t, v in matches if v is True and t.get("verdict") != "blocked"]
        if positive:
            rule, then = positive[0]
            return RuleResult(
                verdict=then.get("verdict", "eligible"),
                rule_id=rule.get("id"),
                checklist=then.get("checklist", []),
                blockers=[],
                fact_refs=then.get("fact_refs", []),
                region=region,
                coverage=self._coverage(region, rule),
            )

        if missing:
            return RuleResult(
                verdict="need_more_info",
                missing_slots=list(dict.fromkeys(missing)),
                region=region,
                coverage=self._coverage(region, None),
            )

        return RuleResult(verdict="not_covered", region=region, coverage=self._coverage(region, None))

    def _coverage(self, region: str | None, rule: dict | None) -> str:
        if not region:
            return "national"
        if rule and rule.get("region") == region:
            return "city"
        return "national_only"
