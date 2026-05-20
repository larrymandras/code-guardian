import ast
from checkers.rel003 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_defaultdict_in_handler_init():
    code = """\
from collections import defaultdict

class RequestHandler:
    def __init__(self):
        self.cache = defaultdict(list)

    def handle(self, request):
        self.cache[request.id].append(request)
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 5


def test_empty_dict_in_handler_init():
    code = """\
class WebHandler:
    def __init__(self):
        self.sessions = {}

    def dispatch(self, request):
        self.sessions[request.id] = request
"""
    violations = _check(code)
    assert len(violations) == 1


def test_handler_with_post_method():
    code = """\
class ViewHandler:
    def __init__(self):
        self.data = {}

    def post(self, request):
        pass
"""
    violations = _check(code)
    assert len(violations) == 1


def test_non_handler_class_is_clean():
    code = """\
from collections import defaultdict

class Config:
    def __init__(self):
        self.cache = defaultdict(list)

    def load(self):
        pass
"""
    violations = _check(code)
    assert len(violations) == 0


def test_handler_without_self_dict_is_clean():
    code = """\
class RequestHandler:
    def __init__(self):
        self.name = "handler"

    def handle(self, request):
        pass
"""
    violations = _check(code)
    assert len(violations) == 0


def test_dict_with_initial_values_is_clean():
    code = """\
class RequestHandler:
    def __init__(self):
        self.config = {"max_size": 100}

    def handle(self, request):
        pass
"""
    violations = _check(code)
    assert len(violations) == 0
