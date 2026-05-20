from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

from .rule_loader import Rule


@dataclass(frozen=True)
class Finding:
    rule_id: str
    rule_name: str
    severity: str
    category: str
    line_number: int
    line_content: str
    message: str
    fix_hint: str


def _is_suppressed(line: str, rule_id: str) -> bool:
    return f"cg-ok: {rule_id}" in line


def scan_text(text: str, rules: list[Rule]) -> list[Finding]:
    findings: list[Finding] = []
    lines = text.split("\n")
    for rule in rules:
        compiled = re.compile(rule.pattern)
        for i, line in enumerate(lines, start=1):
            if compiled.search(line) and not _is_suppressed(line, rule.id):
                findings.append(Finding(
                    rule_id=rule.id,
                    rule_name=rule.name,
                    severity=rule.severity,
                    category=rule.category,
                    line_number=i,
                    line_content=line.strip(),
                    message=rule.message,
                    fix_hint=rule.fix_hint,
                ))
    findings.sort(key=lambda f: f.line_number)
    return findings


def scan_file(file_path: Path, rules: list[Rule]) -> list[Finding]:
    language = _ext_to_language(file_path.suffix)
    filtered = [r for r in rules if not language or language in r.languages]
    text = file_path.read_text(encoding="utf-8", errors="replace")
    return scan_text(text, filtered)


def _ext_to_language(ext: str) -> str:
    return {
        ".py": "python",
        ".js": "javascript",
        ".ts": "typescript",
        ".jsx": "javascript",
        ".tsx": "typescript",
    }.get(ext, "")
