from __future__ import annotations

import ast

TRACKED_METHODS = {"add_done_callback", "add"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        _check_scope(node, source_lines, violations)

    return violations


def _check_scope(
    scope: ast.FunctionDef | ast.AsyncFunctionDef,
    source_lines: list[str],
    violations: list[tuple[int, str]],
) -> None:
    create_task_vars: dict[str, ast.AST] = {}
    tracked_vars: set[str] = set()

    for stmt in ast.walk(scope):
        if isinstance(stmt, ast.Assign) and len(stmt.targets) == 1:
            target = stmt.targets[0]
            if (
                isinstance(target, ast.Name)
                and isinstance(stmt.value, ast.Call)
                and _is_create_task(stmt.value.func)
            ):
                create_task_vars[target.id] = stmt

        if isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call):
            call = stmt.value
            if _is_create_task(call.func):
                violations.append((call.lineno, source_lines[call.lineno - 1].strip()))
                continue
            if (
                isinstance(call.func, ast.Attribute)
                and call.func.attr in TRACKED_METHODS
                and isinstance(call.func.value, ast.Name)
            ):
                tracked_vars.add(call.func.value.id)

            if (
                isinstance(call.func, ast.Attribute)
                and call.func.attr in TRACKED_METHODS
                and len(call.args) >= 1
                and isinstance(call.args[0], ast.Name)
            ):
                tracked_vars.add(call.args[0].id)

    for var_name, assign_node in create_task_vars.items():
        if var_name not in tracked_vars:
            violations.append((
                assign_node.lineno,
                source_lines[assign_node.lineno - 1].strip(),
            ))


def _is_create_task(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and node.attr == "create_task":
        return True
    if isinstance(node, ast.Name) and node.id == "create_task":
        return True
    return False
