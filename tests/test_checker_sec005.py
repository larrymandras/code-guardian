import ast
from checkers.sec005 import check


def _check(code: str):
    tree = ast.parse(code)
    lines = code.split("\n")
    return check(tree, lines)


def test_not_api_key_return():
    code = """\
def verify(api_key):
    if not api_key:
        return
    validate(api_key)
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 2


def test_token_is_none_continue():
    code = """\
for req in requests:
    token = req.get("token")
    if token is None:
        continue
    verify(token)
"""
    violations = _check(code)
    assert len(violations) == 1
    assert violations[0][0] == 3


def test_not_auth_header_return_none():
    code = """\
def check_auth(auth_header):
    if not auth_header:
        return None
"""
    violations = _check(code)
    assert len(violations) == 1


def test_raise_on_missing_is_clean():
    code = """\
def verify(api_key):
    if not api_key:
        raise AuthError("Missing API key")
    validate(api_key)
"""
    violations = _check(code)
    assert len(violations) == 0


def test_non_auth_variable_is_clean():
    code = """\
def process(data):
    if not data:
        return
    handle(data)
"""
    violations = _check(code)
    assert len(violations) == 0


def test_secret_variable_detected():
    code = """\
def verify(secret):
    if not secret:
        return
"""
    violations = _check(code)
    assert len(violations) == 1


def test_credential_is_none_pass():
    code = """\
def check(credential):
    if credential is None:
        pass
"""
    violations = _check(code)
    assert len(violations) == 1
