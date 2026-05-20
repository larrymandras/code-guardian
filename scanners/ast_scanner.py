from __future__ import annotations

import ast
import importlib
from pathlib import Path

from .regex_scanner import Finding, _ext_to_language, _is_suppressed
from .rule_loader import Rule


def scan_text(text: str, rules: list[Rule], filename: str = "") -> list[Finding]:
    ast_rules = [r for r in rules if r.scanner == "ast"]
    if not ast_rules or not text.strip():
        return []

    try:
        tree = ast.parse(text, filename=filename or "<string>")
    except SyntaxError:
        return []

    source_lines = text.split("\n")
    findings: list[Finding] = []

    for rule in ast_rules:
        module = importlib.import_module(rule.checker)
        violations = module.check(tree, source_lines)
        for line_number, line_content in violations:
            if _is_suppressed(source_lines[line_number - 1], rule.id):
                continue
            findings.append(Finding(
                rule_id=rule.id,
                rule_name=rule.name,
                severity=rule.severity,
                category=rule.category,
                line_number=line_number,
                line_content=line_content.strip(),
                message=rule.message,
                fix_hint=rule.fix_hint,
            ))

    findings.sort(key=lambda f: f.line_number)
    return findings


def scan_file(file_path: Path, rules: list[Rule]) -> list[Finding]:
    language = _ext_to_language(file_path.suffix)
    if language != "python":
        return []
    filtered = [r for r in rules if language in r.languages]
    text = file_path.read_text(encoding="utf-8", errors="replace")
    return scan_text(text, filtered, filename=str(file_path))
