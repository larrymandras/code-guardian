from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    severity: str
    category: str
    languages: list[str]
    scanner: str
    pattern: str
    suppress_comment: str
    message: str
    fix_hint: str
    checker: str = ""


def load_rules(
    rules_dir: Path,
    *,
    scanner_type: str = "",
    disabled_rules: list[str] | None = None,
    language: str = "",
) -> list[Rule]:
    disabled = set(disabled_rules or [])
    rules: list[Rule] = []
    for yaml_file in sorted(rules_dir.glob("cg-*.yaml")):
        with open(yaml_file) as f:
            data = yaml.safe_load(f)
        if data["id"] in disabled:
            continue
        if scanner_type and data["scanner"] != scanner_type:
            continue
        if language and language not in data["languages"]:
            continue
        rules.append(Rule(
            id=data["id"],
            name=data["name"],
            severity=data["severity"],
            category=data["category"],
            languages=data["languages"],
            scanner=data["scanner"],
            pattern=data.get("pattern", ""),
            suppress_comment=data["suppress_comment"],
            message=data["message"],
            fix_hint=data["fix_hint"],
            checker=data.get("checker", ""),
        ))
    return rules
