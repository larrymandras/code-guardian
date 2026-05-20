import ast
from checkers.rel002 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_create_subprocess_exec_no_timeout():
    code = """\
import asyncio

async def run():
    proc = await asyncio.create_subprocess_exec("ls", "-la")
    await proc.wait()
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 4


def test_create_subprocess_shell_no_timeout():
    code = """\
import asyncio

async def run():
    proc = await asyncio.create_subprocess_shell("ls -la")
"""
    violations = _check(code)
    assert len(violations) == 1


def test_with_wait_for_is_clean():
    code = """\
import asyncio

async def run():
    proc = await asyncio.wait_for(
        asyncio.create_subprocess_exec("ls"),
        timeout=30
    )
"""
    violations = _check(code)
    assert len(violations) == 0


def test_with_wait_for_wrapping_proc_wait():
    code = """\
import asyncio

async def run():
    proc = await asyncio.create_subprocess_exec("ls")
    await asyncio.wait_for(proc.wait(), timeout=30)
"""
    violations = _check(code)
    assert len(violations) == 1  # create_subprocess_exec itself is not inside wait_for


def test_multiple_subprocesses_mixed():
    code = """\
import asyncio

async def run():
    p1 = await asyncio.wait_for(asyncio.create_subprocess_exec("safe"), timeout=10)
    p2 = await asyncio.create_subprocess_exec("unsafe")
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 5
