from __future__ import annotations

import ast


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    resolved_vars: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and _has_resolve(node.value):
                resolved_vars.add(target.id)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not (isinstance(node.func, ast.Attribute) and node.func.attr == "is_relative_to"):
            continue
        receiver = node.func.value
        if _chain_has_resolve(receiver):
            continue
        if isinstance(receiver, ast.Name) and receiver.id in resolved_vars:
            continue
        violations.append((node.lineno, source_lines[node.lineno - 1].strip()))

    return violations


def _chain_has_resolve(node: ast.expr) -> bool:
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "resolve":
            return True
        return _chain_has_resolve(node.func.value)
    return False


def _has_resolve(node: ast.expr) -> bool:
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "resolve":
            return True
        return _has_resolve(node.func.value)
    return False
