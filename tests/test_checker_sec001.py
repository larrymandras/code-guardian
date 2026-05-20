import ast
from checkers.sec001 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_create_task_without_callback():
    code = """\
import asyncio

async def run():
    task = asyncio.create_task(coro())
    await something()
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 4


def test_create_task_with_callback_is_clean():
    code = """\
import asyncio

async def run():
    task = asyncio.create_task(coro())
    task.add_done_callback(handle_exception)
"""
    violations = _check(code)
    assert len(violations) == 0


def test_create_task_unassigned():
    code = """\
import asyncio

async def run():
    asyncio.create_task(coro())
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 4


def test_create_task_stored_in_set_is_clean():
    code = """\
import asyncio

async def run():
    tasks = set()
    task = asyncio.create_task(coro())
    tasks.add(task)
"""
    violations = _check(code)
    assert len(violations) == 0


def test_multiple_create_tasks_mixed():
    code = """\
import asyncio

async def run():
    t1 = asyncio.create_task(a())
    t1.add_done_callback(handler)
    t2 = asyncio.create_task(b())
    await something()
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 6
