from __future__ import annotations

import ast

SUBPROCESS_FUNCS = {"create_subprocess_exec", "create_subprocess_shell"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    wait_for_targets: set[int] = set()

    # First pass: find create_subprocess calls that are direct args of wait_for
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_wait_for(node.func):
            for arg in node.args:
                if isinstance(arg, ast.Call) and _is_subprocess_call(arg.func):
                    wait_for_targets.add(id(arg))

    # Second pass: flag subprocess calls not wrapped in wait_for
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not _is_subprocess_call(node.func):
            continue
        if id(node) in wait_for_targets:
            continue
        violations.append((node.lineno, source_lines[node.lineno - 1].strip()))

    return violations


def _is_subprocess_call(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and node.attr in SUBPROCESS_FUNCS:
        return True
    if isinstance(node, ast.Name) and node.id in SUBPROCESS_FUNCS:
        return True
    return False


def _is_wait_for(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and node.attr == "wait_for":
        return True
    if isinstance(node, ast.Name) and node.id == "wait_for":
        return True
    return False
