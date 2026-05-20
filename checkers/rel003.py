from __future__ import annotations

import ast

HANDLER_METHODS = {"handle", "dispatch", "post", "get", "put", "delete", "patch", "__call__"}
HANDLER_NAME_KEYWORDS = {"handler", "view", "endpoint", "controller"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        if not _is_handler_class(node):
            continue
        init = _find_init(node)
        if init is None:
            continue
        for stmt in ast.iter_child_nodes(init):
            if not isinstance(stmt, ast.Assign):
                continue
            for target in stmt.targets:
                if not (
                    isinstance(target, ast.Attribute)
                    and isinstance(target.value, ast.Name)
                    and target.value.id == "self"
                ):
                    continue
                if _is_unbounded_container(stmt.value):
                    violations.append((stmt.lineno, source_lines[stmt.lineno - 1].strip()))

    return violations


def _is_handler_class(node: ast.ClassDef) -> bool:
    if any(kw in node.name.lower() for kw in HANDLER_NAME_KEYWORDS):
        return True
    method_names = {
        item.name
        for item in ast.iter_child_nodes(node)
        if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef))
    }
    return bool(method_names & HANDLER_METHODS)


def _find_init(cls: ast.ClassDef) -> ast.FunctionDef | None:
    for item in ast.iter_child_nodes(cls):
        if isinstance(item, ast.FunctionDef) and item.name == "__init__":
            return item
    return None


def _is_unbounded_container(node: ast.expr) -> bool:
    if isinstance(node, ast.Dict) and len(node.keys) == 0:
        return True
    if isinstance(node, ast.Call):
        if isinstance(node.func, ast.Name) and node.func.id == "defaultdict":
            return True
        if isinstance(node.func, ast.Attribute) and node.func.attr == "defaultdict":
            return True
    return False
