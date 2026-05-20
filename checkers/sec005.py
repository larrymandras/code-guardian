from __future__ import annotations

import ast

AUTH_KEYWORDS = {"api_key", "token", "secret", "credential", "auth", "password", "apikey", "api_token"}
SKIP_BODY = (ast.Raise,)


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.If):
            continue
        if len(node.body) != 1:
            continue
        if isinstance(node.body[0], SKIP_BODY):
            continue
        if not isinstance(node.body[0], (ast.Return, ast.Continue, ast.Pass)):
            continue

        var_name = _extract_auth_var(node.test)
        if var_name and _is_auth_name(var_name):
            violations.append((node.lineno, source_lines[node.lineno - 1].strip()))

    return violations


def _extract_auth_var(test: ast.expr) -> str:
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        if isinstance(test.operand, ast.Name):
            return test.operand.id
    if isinstance(test, ast.Compare) and len(test.comparators) == 1:
        if (
            isinstance(test.ops[0], ast.Is)
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value is None
            and isinstance(test.left, ast.Name)
        ):
            return test.left.id
    return ""


def _is_auth_name(name: str) -> bool:
    name_lower = name.lower()
    return any(kw in name_lower for kw in AUTH_KEYWORDS)
