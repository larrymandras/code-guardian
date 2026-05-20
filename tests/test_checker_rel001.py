import ast
from checkers.rel001 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_self_attr_is_none_return_true():
    code = """\
class Service:
    def send(self):
        if self.client is None:
            return True
        return self.client.send()
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 3


def test_not_self_attr_return_dict():
    code = """\
class Handler:
    def process(self):
        if not self.executor:
            return {}
        return self.executor.run()
"""
    violations = _check(code)
    assert len(violations) == 1


def test_return_ok_string():
    code = """\
class API:
    def call(self):
        if self.backend is None:
            return "ok"
"""
    violations = _check(code)
    assert len(violations) == 1


def test_return_success_string():
    code = """\
class API:
    def call(self):
        if not self.backend:
            return "success"
"""
    violations = _check(code)
    assert len(violations) == 1


def test_raise_on_none_is_clean():
    code = """\
class Service:
    def send(self):
        if self.client is None:
            raise RuntimeError("Client not initialized")
"""
    violations = _check(code)
    assert len(violations) == 0


def test_return_false_is_clean():
    code = """\
class Service:
    def send(self):
        if self.client is None:
            return False
"""
    violations = _check(code)
    assert len(violations) == 0


def test_non_self_check_is_clean():
    code = """\
class Service:
    def check(self, value):
        if value is None:
            return True
"""
    violations = _check(code)
    assert len(violations) == 0
