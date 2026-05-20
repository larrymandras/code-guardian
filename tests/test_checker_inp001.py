import ast
from checkers.inp001 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_subprocess_run_with_fstring():
    code = 'import subprocess\nsubprocess.run(f"ls {user_input}", shell=True)'
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 2


def test_subprocess_call_with_fstring():
    code = 'import subprocess\nsubprocess.call(f"rm {path}")'
    violations = _check(code)
    assert len(violations) == 1


def test_subprocess_popen_with_fstring():
    code = 'import subprocess\nsubprocess.Popen(f"cmd {arg}", shell=True)'
    violations = _check(code)
    assert len(violations) == 1


def test_os_system_with_fstring():
    code = 'import os\nos.system(f"echo {msg}")'
    violations = _check(code)
    assert len(violations) == 1


def test_subprocess_run_with_literal_string_is_clean():
    code = 'import subprocess\nsubprocess.run("ls -la", shell=True)'
    violations = _check(code)
    assert len(violations) == 0


def test_subprocess_run_with_list_args_is_clean():
    code = 'import subprocess\nsubprocess.run(["ls", "-la", path])'
    violations = _check(code)
    assert len(violations) == 0


def test_subprocess_run_with_variable_is_clean():
    code = 'import subprocess\ncmd = "ls"\nsubprocess.run(cmd)'
    violations = _check(code)
    assert len(violations) == 0
