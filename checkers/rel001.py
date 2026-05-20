from __future__ import annotations

import ast

FAKE_SUCCESS_STRINGS = {"ok", "success", "done", "completed"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for item in ast.walk(node):
            if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if not item.args.args or item.args.args[0].arg != "self":
                continue
            _check_method(item, source_lines, violations)

    return violations


def _check_method(
    method: ast.FunctionDef | ast.AsyncFunctionDef,
    source_lines: list[str],
    violations: list[tuple[int, str]],
) -> None:
    for stmt in ast.iter_child_nodes(method):
        if not isinstance(stmt, ast.If):
            continue
        if not _is_self_none_check(stmt.test):
            continue
        for body_stmt in stmt.body:
            if isinstance(body_stmt, ast.Return) and _is_fake_success(body_stmt.value):
                violations.append((stmt.lineno, source_lines[stmt.lineno - 1].strip()))
                break


def _is_self_none_check(test: ast.expr) -> bool:
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        return _is_self_attr(test.operand)
    if isinstance(test, ast.Compare) and len(test.comparators) == 1:
        if (
            isinstance(test.ops[0], ast.Is)
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value is None
        ):
            return _is_self_attr(test.left)
    return False


def _is_self_attr(node: ast.expr) -> bool:
    return isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self"


def _is_fake_success(value: ast.expr | None) -> bool:
    if value is None:
        return False
    if isinstance(value, ast.Constant):
        if value.value is True:
            return True
        if isinstance(value.value, str) and value.value.lower() in FAKE_SUCCESS_STRINGS:
            return True
    if isinstance(value, ast.Dict) and len(value.keys) == 0:
        return True
    return False
