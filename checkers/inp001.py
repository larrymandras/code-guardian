from __future__ import annotations

import ast

DANGEROUS_FUNCS = {
    ("subprocess", "run"),
    ("subprocess", "call"),
    ("subprocess", "Popen"),
    ("subprocess", "check_output"),
    ("subprocess", "check_call"),
    ("os", "system"),
    ("os", "popen"),
}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not _is_dangerous_func(node.func):
            continue
        for arg in node.args:
            if isinstance(arg, ast.JoinedStr):
                violations.append((node.lineno, source_lines[node.lineno - 1].strip()))
                break
    return violations


def _is_dangerous_func(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return (node.value.id, node.attr) in DANGEROUS_FUNCS
    return False
