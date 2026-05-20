import ast
from checkers.sec003 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_is_relative_to_without_resolve():
    code = """\
from pathlib import Path

user_path = Path(user_input)
if user_path.is_relative_to(base_dir):
    pass
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 4


def test_is_relative_to_with_resolve_is_clean():
    code = """\
from pathlib import Path

user_path = Path(user_input).resolve()
if user_path.is_relative_to(base_dir):
    pass
"""
    violations = _check(code)
    assert len(violations) == 0


def test_chained_resolve_then_relative_is_clean():
    code = """\
from pathlib import Path

user_path = Path(user_input)
safe_path = user_path.resolve()
if safe_path.is_relative_to(base_dir):
    pass
"""
    violations = _check(code)
    assert len(violations) == 0


def test_inline_path_without_resolve():
    code = """\
from pathlib import Path

if Path(user_input).is_relative_to(base):
    pass
"""
    violations = _check(code)
    assert len(violations) == 1


def test_inline_path_with_resolve_is_clean():
    code = """\
from pathlib import Path

if Path(user_input).resolve().is_relative_to(base):
    pass
"""
    violations = _check(code)
    assert len(violations) == 0
