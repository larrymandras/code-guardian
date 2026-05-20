# Code Guardian Phase 2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add an AST scanner for Python with 7 checker-function rules, a CLI entry point, and pre-commit framework integration.

**Architecture:** Each AST rule is a Python module in `checkers/` with a `check(tree, source_lines)` function. The AST scanner (`scanners/ast_scanner.py`) dynamically imports checkers, runs them, handles suppression, and returns the same `Finding` dataclass as the regex scanner. A CLI (`code_guardian/cli.py`) orchestrates both scanners for pre-commit and manual use.

**Tech Stack:** Python 3.11+ stdlib `ast` module, existing `pyyaml` dependency, `argparse` for CLI.

**Spec:** `docs/superpowers/specs/2026-05-20-code-guardian-phase2-design.md`

---

## File Structure

### New Files

| Path | Responsibility |
|---|---|
| `checkers/__init__.py` | Package init (empty) |
| `checkers/sec001.py` | CG-SEC-001: untracked `create_task()` |
| `checkers/sec003.py` | CG-SEC-003: `is_relative_to()` without `resolve()` |
| `checkers/sec005.py` | CG-SEC-005: fail-open auth guard |
| `checkers/rel001.py` | CG-REL-001: fake success stub |
| `checkers/rel002.py` | CG-REL-002: subprocess without timeout |
| `checkers/rel003.py` | CG-REL-003: unbounded cache in handler |
| `checkers/inp001.py` | CG-INP-001: shell injection via f-string |
| `scanners/ast_scanner.py` | AST scanner — imports checkers, handles suppression |
| `code_guardian/__init__.py` | CLI package init (empty) |
| `code_guardian/__main__.py` | `python -m code_guardian` entry point |
| `code_guardian/cli.py` | CLI arg parsing, orchestrates both scanners |
| `.pre-commit-hooks.yaml` | Pre-commit framework hook definition |
| `rules/cg-sec-001-untracked-tasks.yaml` | Rule YAML for CG-SEC-001 |
| `rules/cg-sec-003-path-traversal.yaml` | Rule YAML for CG-SEC-003 |
| `rules/cg-sec-005-fail-open-auth.yaml` | Rule YAML for CG-SEC-005 |
| `rules/cg-rel-001-fake-success-stub.yaml` | Rule YAML for CG-REL-001 |
| `rules/cg-rel-002-subprocess-no-timeout.yaml` | Rule YAML for CG-REL-002 |
| `rules/cg-rel-003-unbounded-cache.yaml` | Rule YAML for CG-REL-003 |
| `rules/cg-inp-001-shell-injection.yaml` | Rule YAML for CG-INP-001 |
| `tests/fixtures/cg-sec-001/fail.py` | Fixture: code that triggers CG-SEC-001 |
| `tests/fixtures/cg-sec-001/pass.py` | Fixture: clean code for CG-SEC-001 |
| `tests/fixtures/cg-sec-001/suppress.py` | Fixture: suppressed violation for CG-SEC-001 |
| `tests/fixtures/cg-sec-003/fail.py` | (same pattern for each rule) |
| `tests/fixtures/cg-sec-003/pass.py` | |
| `tests/fixtures/cg-sec-003/suppress.py` | |
| `tests/fixtures/cg-sec-005/fail.py` | |
| `tests/fixtures/cg-sec-005/pass.py` | |
| `tests/fixtures/cg-sec-005/suppress.py` | |
| `tests/fixtures/cg-rel-001/fail.py` | |
| `tests/fixtures/cg-rel-001/pass.py` | |
| `tests/fixtures/cg-rel-001/suppress.py` | |
| `tests/fixtures/cg-rel-002/fail.py` | |
| `tests/fixtures/cg-rel-002/pass.py` | |
| `tests/fixtures/cg-rel-002/suppress.py` | |
| `tests/fixtures/cg-rel-003/fail.py` | |
| `tests/fixtures/cg-rel-003/pass.py` | |
| `tests/fixtures/cg-rel-003/suppress.py` | |
| `tests/fixtures/cg-inp-001/fail.py` | |
| `tests/fixtures/cg-inp-001/pass.py` | |
| `tests/fixtures/cg-inp-001/suppress.py` | |
| `tests/test_ast_scanner.py` | AST scanner unit tests |
| `tests/test_checker_sec001.py` | CG-SEC-001 checker unit tests |
| `tests/test_checker_sec003.py` | CG-SEC-003 checker unit tests |
| `tests/test_checker_sec005.py` | CG-SEC-005 checker unit tests |
| `tests/test_checker_rel001.py` | CG-REL-001 checker unit tests |
| `tests/test_checker_rel002.py` | CG-REL-002 checker unit tests |
| `tests/test_checker_rel003.py` | CG-REL-003 checker unit tests |
| `tests/test_checker_inp001.py` | CG-INP-001 checker unit tests |
| `tests/test_cli.py` | CLI unit tests |

### Modified Files

| Path | Change |
|---|---|
| `scanners/rule_loader.py:10-20` | Add `checker: str = ""` field to `Rule` dataclass |
| `scanners/rule_loader.py:41-52` | Add `checker=data.get("checker", "")` to `load_rules()` |
| `tests/test_rule_loader.py:7` | Update rule count assertion from 5 to 12 |
| `tests/test_rule_loader.py:26-27` | Update AST rule count assertion from 0 to 7 |
| `tests/test_rule_loader.py:39-42` | Update language filter count assertions |
| `tests/test_fixtures_integration.py` | Add AST rule IDs and AST scanner integration |
| `pyproject.toml:15` | Add `checkers` and `code_guardian` to packages |
| `rules/index.yaml` | Add 7 AST rule entries |

---

## Task 1: Extend Rule Loader with `checker` Field

**Files:**
- Modify: `scanners/rule_loader.py:10-20` (Rule dataclass), `scanners/rule_loader.py:41-52` (load_rules)
- Modify: `tests/test_rule_loader.py`

- [ ] **Step 1: Write failing test for checker field**

Add to `tests/test_rule_loader.py`:

```python
def test_load_rules_includes_checker_field(rules_dir):
    rules = load_rules(rules_dir)
    for rule in rules:
        assert hasattr(rule, "checker")
    regex_rule = next(r for r in rules if r.id == "CG-SEC-002")
    assert regex_rule.checker == ""
```

- [ ] **Step 2: Run test to verify it fails**

Run: `pytest tests/test_rule_loader.py::test_load_rules_includes_checker_field -v`
Expected: FAIL with `TypeError` (Rule missing `checker` field)

- [ ] **Step 3: Add `checker` field to Rule dataclass**

In `scanners/rule_loader.py`, change the `Rule` dataclass to:

```python
@dataclass(frozen=True)
class Rule:
    id: str
    name: str
    severity: str
    category: str
    languages: list[str]
    scanner: str
    pattern: str
    suppress_comment: str
    message: str
    fix_hint: str
    checker: str = ""
```

And update `load_rules()` to include the checker field in the Rule constructor:

```python
        rules.append(Rule(
            id=data["id"],
            name=data["name"],
            severity=data["severity"],
            category=data["category"],
            languages=data["languages"],
            scanner=data["scanner"],
            pattern=data.get("pattern", ""),
            suppress_comment=data["suppress_comment"],
            message=data["message"],
            fix_hint=data["fix_hint"],
            checker=data.get("checker", ""),
        ))
```

Note: `pattern` also uses `.get()` now since AST rules have no pattern.

- [ ] **Step 4: Run test to verify it passes**

Run: `pytest tests/test_rule_loader.py -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add scanners/rule_loader.py tests/test_rule_loader.py
git commit -m "feat: add checker field to Rule dataclass for AST rules"
```

---

## Task 2: AST Scanner Core

**Files:**
- Create: `scanners/ast_scanner.py`
- Create: `tests/test_ast_scanner.py`
- Create: `checkers/__init__.py`

This task builds the AST scanner with a dummy checker to validate the framework before writing real rules.

- [ ] **Step 1: Create checkers package**

Create `checkers/__init__.py`:

```python
"""Code Guardian AST checker functions."""
```

- [ ] **Step 2: Write failing test for ast_scanner.scan_text**

Create `tests/test_ast_scanner.py`:

```python
import ast
from unittest.mock import patch
from scanners.ast_scanner import scan_text
from scanners.rule_loader import Rule


MOCK_AST_RULE = Rule(
    id="CG-TEST-001",
    name="Test AST Rule",
    severity="HIGH",
    category="security",
    languages=["python"],
    scanner="ast",
    pattern="",
    suppress_comment="# cg-ok: CG-TEST-001",
    message="Test violation found.",
    fix_hint="Fix the test issue.",
    checker="checkers._test_checker",
)


def test_scan_text_returns_findings_from_checker():
    code = "x = 1\ny = 2\n"
    with patch("importlib.import_module") as mock_import:
        mock_module = type("M", (), {
            "check": staticmethod(lambda tree, lines: [(1, "x = 1")])
        })()
        mock_import.return_value = mock_module
        findings = scan_text(code, [MOCK_AST_RULE])
    assert len(findings) == 1
    assert findings[0].rule_id == "CG-TEST-001"
    assert findings[0].line_number == 1
    assert findings[0].severity == "HIGH"


def test_scan_text_handles_suppression():
    code = "x = 1  # cg-ok: CG-TEST-001 — reason\ny = 2\n"
    with patch("importlib.import_module") as mock_import:
        mock_module = type("M", (), {
            "check": staticmethod(lambda tree, lines: [(1, "x = 1  # cg-ok: CG-TEST-001 — reason")])
        })()
        mock_import.return_value = mock_module
        findings = scan_text(code, [MOCK_AST_RULE])
    assert len(findings) == 0


def test_scan_text_skips_non_ast_rules():
    regex_rule = Rule(
        id="CG-SEC-002",
        name="Regex Rule",
        severity="HIGH",
        category="security",
        languages=["python"],
        scanner="regex",
        pattern=r"query\s*=",
        suppress_comment="# cg-ok: CG-SEC-002",
        message="Regex match.",
        fix_hint="Fix it.",
        checker="",
    )
    code = "x = 1\n"
    findings = scan_text(code, [regex_rule])
    assert len(findings) == 0


def test_scan_text_handles_syntax_error_gracefully():
    code = "def foo(\n"  # invalid Python
    findings = scan_text(code, [MOCK_AST_RULE])
    assert len(findings) == 0


def test_scan_text_empty_input():
    findings = scan_text("", [MOCK_AST_RULE])
    assert len(findings) == 0
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `pytest tests/test_ast_scanner.py -v`
Expected: FAIL with `ModuleNotFoundError` (ast_scanner doesn't exist yet)

- [ ] **Step 4: Implement ast_scanner.py**

Create `scanners/ast_scanner.py`:

```python
from __future__ import annotations

import ast
import importlib
from pathlib import Path

from .regex_scanner import Finding, _ext_to_language, _is_suppressed
from .rule_loader import Rule


def scan_text(text: str, rules: list[Rule], filename: str = "") -> list[Finding]:
    ast_rules = [r for r in rules if r.scanner == "ast"]
    if not ast_rules or not text.strip():
        return []

    try:
        tree = ast.parse(text, filename=filename or "<string>")
    except SyntaxError:
        return []

    source_lines = text.split("\n")
    findings: list[Finding] = []

    for rule in ast_rules:
        module = importlib.import_module(rule.checker)
        violations = module.check(tree, source_lines)
        for line_number, line_content in violations:
            if _is_suppressed(source_lines[line_number - 1], rule.id):
                continue
            findings.append(Finding(
                rule_id=rule.id,
                rule_name=rule.name,
                severity=rule.severity,
                category=rule.category,
                line_number=line_number,
                line_content=line_content.strip(),
                message=rule.message,
                fix_hint=rule.fix_hint,
            ))

    findings.sort(key=lambda f: f.line_number)
    return findings


def scan_file(file_path: Path, rules: list[Rule]) -> list[Finding]:
    language = _ext_to_language(file_path.suffix)
    if language != "python":
        return []
    filtered = [r for r in rules if language in r.languages]
    text = file_path.read_text(encoding="utf-8", errors="replace")
    return scan_text(text, filtered, filename=str(file_path))
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `pytest tests/test_ast_scanner.py -v`
Expected: All PASS

- [ ] **Step 6: Run all existing tests to verify no regressions**

Run: `pytest tests/ -v`
Expected: All PASS (existing 40 tests + 5 new)

- [ ] **Step 7: Commit**

```bash
git add checkers/__init__.py scanners/ast_scanner.py tests/test_ast_scanner.py
git commit -m "feat: add AST scanner core with checker dispatch and suppression"
```

---

## Task 3: Checker CG-INP-001 — Shell Injection via F-string

**Files:**
- Create: `checkers/inp001.py`
- Create: `tests/test_checker_inp001.py`
- Create: `tests/fixtures/cg-inp-001/fail.py`
- Create: `tests/fixtures/cg-inp-001/pass.py`
- Create: `tests/fixtures/cg-inp-001/suppress.py`
- Create: `rules/cg-inp-001-shell-injection.yaml`

Starting with this rule because it's the most straightforward AST check — good for validating the end-to-end flow.

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_inp001.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_inp001.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/inp001.py`:

```python
from __future__ import annotations

import ast

DANGEROUS_FUNCS = {
    ("subprocess", "run"),
    ("subprocess", "call"),
    ("subprocess", "Popen"),
    ("subprocess", "check_output"),
    ("subprocess", "check_call"),
    ("os", "system"),
    ("os", "popen"),
}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not _is_dangerous_func(node.func):
            continue
        for arg in node.args:
            if isinstance(arg, ast.JoinedStr):
                violations.append((node.lineno, source_lines[node.lineno - 1].strip()))
                break
    return violations


def _is_dangerous_func(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
        return (node.value.id, node.attr) in DANGEROUS_FUNCS
    return False
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_inp001.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-inp-001-shell-injection.yaml`:

```yaml
id: CG-INP-001
name: Shell Injection via F-string
severity: CRITICAL
category: input
languages: [python]
scanner: ast
checker: checkers.inp001
pattern: ""
suppress_comment: "# cg-ok: CG-INP-001"
message: "User input interpolated into shell command via f-string. Use subprocess with list args instead."
fix_hint: "Replace subprocess.run(f\"cmd {arg}\") with subprocess.run([\"cmd\", arg])"
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-inp-001/fail.py`:

```python
import subprocess
import os

user_input = "test"
subprocess.run(f"ls {user_input}", shell=True)
os.system(f"echo {user_input}")
```

Create `tests/fixtures/cg-inp-001/pass.py`:

```python
import subprocess
import os

user_input = "test"
subprocess.run(["ls", user_input])
os.system("echo hello")
subprocess.run("ls -la", shell=True)
```

Create `tests/fixtures/cg-inp-001/suppress.py`:

```python
import subprocess

user_input = "test"
subprocess.run(f"ls {user_input}", shell=True)  # cg-ok: CG-INP-001 — validated input
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/inp001.py rules/cg-inp-001-shell-injection.yaml tests/test_checker_inp001.py tests/fixtures/cg-inp-001/
git commit -m "feat: add CG-INP-001 shell injection via f-string checker"
```

---

## Task 4: Checker CG-SEC-001 — Untracked Async Task

**Files:**
- Create: `checkers/sec001.py`
- Create: `tests/test_checker_sec001.py`
- Create: `tests/fixtures/cg-sec-001/fail.py`
- Create: `tests/fixtures/cg-sec-001/pass.py`
- Create: `tests/fixtures/cg-sec-001/suppress.py`
- Create: `rules/cg-sec-001-untracked-tasks.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_sec001.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_sec001.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/sec001.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_sec001.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-sec-001-untracked-tasks.yaml`:

```yaml
id: CG-SEC-001
name: Untracked Async Task
severity: HIGH
category: security
languages: [python]
scanner: ast
checker: checkers.sec001
pattern: ""
suppress_comment: "# cg-ok: CG-SEC-001"
message: "asyncio.create_task() without add_done_callback. Exceptions will be silently swallowed."
fix_hint: "Add task.add_done_callback(handle_exception) or store the task for tracking."
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-sec-001/fail.py`:

```python
import asyncio


async def run():
    task = asyncio.create_task(some_coro())
    await asyncio.sleep(1)
```

Create `tests/fixtures/cg-sec-001/pass.py`:

```python
import asyncio


async def run():
    task = asyncio.create_task(some_coro())
    task.add_done_callback(handle_exception)
    await asyncio.sleep(1)
```

Create `tests/fixtures/cg-sec-001/suppress.py`:

```python
import asyncio


async def run():
    task = asyncio.create_task(some_coro())  # cg-ok: CG-SEC-001 — tracked by TaskManager
    await asyncio.sleep(1)
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/sec001.py rules/cg-sec-001-untracked-tasks.yaml tests/test_checker_sec001.py tests/fixtures/cg-sec-001/
git commit -m "feat: add CG-SEC-001 untracked async task checker"
```

---

## Task 5: Checker CG-SEC-003 — Path Traversal via Unresolved Path

**Files:**
- Create: `checkers/sec003.py`
- Create: `tests/test_checker_sec003.py`
- Create: `tests/fixtures/cg-sec-003/fail.py`
- Create: `tests/fixtures/cg-sec-003/pass.py`
- Create: `tests/fixtures/cg-sec-003/suppress.py`
- Create: `rules/cg-sec-003-path-traversal.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_sec003.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_sec003.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/sec003.py`:

```python
from __future__ import annotations

import ast


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    resolved_vars: set[str] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if isinstance(target, ast.Name) and _has_resolve(node.value):
                resolved_vars.add(target.id)

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not (isinstance(node.func, ast.Attribute) and node.func.attr == "is_relative_to"):
            continue
        receiver = node.func.value
        if _chain_has_resolve(receiver):
            continue
        if isinstance(receiver, ast.Name) and receiver.id in resolved_vars:
            continue
        violations.append((node.lineno, source_lines[node.lineno - 1].strip()))

    return violations


def _chain_has_resolve(node: ast.expr) -> bool:
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "resolve":
            return True
        return _chain_has_resolve(node.func.value)
    return False


def _has_resolve(node: ast.expr) -> bool:
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
        if node.func.attr == "resolve":
            return True
        return _has_resolve(node.func.value)
    return False
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_sec003.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-sec-003-path-traversal.yaml`:

```yaml
id: CG-SEC-003
name: Path Traversal via Unresolved Path
severity: HIGH
category: security
languages: [python]
scanner: ast
checker: checkers.sec003
pattern: ""
suppress_comment: "# cg-ok: CG-SEC-003"
message: "is_relative_to() called without resolve(). Symlinks and .. can bypass the check."
fix_hint: "Call .resolve() before .is_relative_to() to canonicalize the path."
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-sec-003/fail.py`:

```python
from pathlib import Path

user_path = Path(user_input)
if user_path.is_relative_to(base_dir):
    content = user_path.read_text()
```

Create `tests/fixtures/cg-sec-003/pass.py`:

```python
from pathlib import Path

user_path = Path(user_input).resolve()
if user_path.is_relative_to(base_dir):
    content = user_path.read_text()
```

Create `tests/fixtures/cg-sec-003/suppress.py`:

```python
from pathlib import Path

user_path = Path(user_input)
if user_path.is_relative_to(base_dir):  # cg-ok: CG-SEC-003 — input validated upstream
    content = user_path.read_text()
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/sec003.py rules/cg-sec-003-path-traversal.yaml tests/test_checker_sec003.py tests/fixtures/cg-sec-003/
git commit -m "feat: add CG-SEC-003 path traversal via unresolved path checker"
```

---

## Task 6: Checker CG-SEC-005 — Fail-Open Auth

**Files:**
- Create: `checkers/sec005.py`
- Create: `tests/test_checker_sec005.py`
- Create: `tests/fixtures/cg-sec-005/fail.py`
- Create: `tests/fixtures/cg-sec-005/pass.py`
- Create: `tests/fixtures/cg-sec-005/suppress.py`
- Create: `rules/cg-sec-005-fail-open-auth.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_sec005.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_sec005.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/sec005.py`:

```python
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_sec005.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-sec-005-fail-open-auth.yaml`:

```yaml
id: CG-SEC-005
name: Fail-Open Auth Guard
severity: CRITICAL
category: security
languages: [python]
scanner: ast
checker: checkers.sec005
pattern: ""
suppress_comment: "# cg-ok: CG-SEC-005"
message: "Missing auth credential causes check to be skipped (fail-open). Should deny access instead."
fix_hint: "Replace 'if not token: return' with 'if not token: raise AuthError(...)'"
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-sec-005/fail.py`:

```python
def verify_request(api_key):
    if not api_key:
        return
    result = validate(api_key)
    return result
```

Create `tests/fixtures/cg-sec-005/pass.py`:

```python
def verify_request(api_key):
    if not api_key:
        raise AuthError("Missing API key")
    result = validate(api_key)
    return result
```

Create `tests/fixtures/cg-sec-005/suppress.py`:

```python
def verify_request(api_key):
    if not api_key:  # cg-ok: CG-SEC-005 — optional auth for public endpoints
        return
    result = validate(api_key)
    return result
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/sec005.py rules/cg-sec-005-fail-open-auth.yaml tests/test_checker_sec005.py tests/fixtures/cg-sec-005/
git commit -m "feat: add CG-SEC-005 fail-open auth guard checker"
```

---

## Task 7: Checker CG-REL-001 — Fake Success Stub

**Files:**
- Create: `checkers/rel001.py`
- Create: `tests/test_checker_rel001.py`
- Create: `tests/fixtures/cg-rel-001/fail.py`
- Create: `tests/fixtures/cg-rel-001/pass.py`
- Create: `tests/fixtures/cg-rel-001/suppress.py`
- Create: `rules/cg-rel-001-fake-success-stub.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_rel001.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_rel001.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/rel001.py`:

```python
from __future__ import annotations

import ast

FAKE_SUCCESS_STRINGS = {"ok", "success", "done", "completed"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []

    for node in ast.walk(tree):
        if not isinstance(node, ast.ClassDef):
            continue
        for item in ast.walk(node):
            if not isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            if not item.args.args or item.args.args[0].arg != "self":
                continue
            _check_method(item, source_lines, violations)

    return violations


def _check_method(
    method: ast.FunctionDef | ast.AsyncFunctionDef,
    source_lines: list[str],
    violations: list[tuple[int, str]],
) -> None:
    for stmt in ast.iter_child_nodes(method):
        if not isinstance(stmt, ast.If):
            continue
        if not _is_self_none_check(stmt.test):
            continue
        for body_stmt in stmt.body:
            if isinstance(body_stmt, ast.Return) and _is_fake_success(body_stmt.value):
                violations.append((stmt.lineno, source_lines[stmt.lineno - 1].strip()))
                break


def _is_self_none_check(test: ast.expr) -> bool:
    if isinstance(test, ast.UnaryOp) and isinstance(test.op, ast.Not):
        return _is_self_attr(test.operand)
    if isinstance(test, ast.Compare) and len(test.comparators) == 1:
        if (
            isinstance(test.ops[0], ast.Is)
            and isinstance(test.comparators[0], ast.Constant)
            and test.comparators[0].value is None
        ):
            return _is_self_attr(test.left)
    return False


def _is_self_attr(node: ast.expr) -> bool:
    return isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "self"


def _is_fake_success(value: ast.expr | None) -> bool:
    if value is None:
        return False
    if isinstance(value, ast.Constant):
        if value.value is True:
            return True
        if isinstance(value.value, str) and value.value.lower() in FAKE_SUCCESS_STRINGS:
            return True
    if isinstance(value, ast.Dict) and len(value.keys) == 0:
        return True
    return False
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_rel001.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-rel-001-fake-success-stub.yaml`:

```yaml
id: CG-REL-001
name: Fake Success Stub
severity: MEDIUM
category: reliability
languages: [python]
scanner: ast
checker: checkers.rel001
pattern: ""
suppress_comment: "# cg-ok: CG-REL-001"
message: "Method returns fake success when dependency is None. This masks broken wiring."
fix_hint: "Raise an error or return a failure indicator when the dependency is unavailable."
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-rel-001/fail.py`:

```python
class EmailService:
    def __init__(self, client=None):
        self.client = client

    def send(self, msg):
        if self.client is None:
            return True
        return self.client.send(msg)
```

Create `tests/fixtures/cg-rel-001/pass.py`:

```python
class EmailService:
    def __init__(self, client=None):
        self.client = client

    def send(self, msg):
        if self.client is None:
            raise RuntimeError("Email client not configured")
        return self.client.send(msg)
```

Create `tests/fixtures/cg-rel-001/suppress.py`:

```python
class EmailService:
    def send(self, msg):
        if self.client is None:  # cg-ok: CG-REL-001 — optional in dev mode
            return True
        return self.client.send(msg)
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/rel001.py rules/cg-rel-001-fake-success-stub.yaml tests/test_checker_rel001.py tests/fixtures/cg-rel-001/
git commit -m "feat: add CG-REL-001 fake success stub checker"
```

---

## Task 8: Checker CG-REL-002 — Subprocess Without Timeout

**Files:**
- Create: `checkers/rel002.py`
- Create: `tests/test_checker_rel002.py`
- Create: `tests/fixtures/cg-rel-002/fail.py`
- Create: `tests/fixtures/cg-rel-002/pass.py`
- Create: `tests/fixtures/cg-rel-002/suppress.py`
- Create: `rules/cg-rel-002-subprocess-no-timeout.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_rel002.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_rel002.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/rel002.py`:

```python
from __future__ import annotations

import ast

SUBPROCESS_FUNCS = {"create_subprocess_exec", "create_subprocess_shell"}


def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    violations: list[tuple[int, str]] = []
    wait_for_targets: set[int] = set()

    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_wait_for(node.func):
            for arg in node.args:
                if isinstance(arg, ast.Call) and _is_subprocess_call(arg.func):
                    wait_for_targets.add(id(arg))
            if node.args and isinstance(node.args[0], ast.Attribute):
                pass

    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        if not _is_subprocess_call(node.func):
            continue
        if id(node) in wait_for_targets:
            continue
        if _parent_is_wait_for(tree, node):
            continue
        violations.append((node.lineno, source_lines[node.lineno - 1].strip()))

    return violations


def _is_subprocess_call(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and node.attr in SUBPROCESS_FUNCS:
        return True
    if isinstance(node, ast.Name) and node.id in SUBPROCESS_FUNCS:
        return True
    return False


def _is_wait_for(node: ast.expr) -> bool:
    if isinstance(node, ast.Attribute) and node.attr == "wait_for":
        return True
    if isinstance(node, ast.Name) and node.id == "wait_for":
        return True
    return False


def _parent_is_wait_for(tree: ast.AST, target: ast.Call) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and _is_wait_for(node.func):
            for arg in node.args:
                if isinstance(arg, ast.Await) and isinstance(arg.value, ast.Call):
                    if arg.value is target:
                        return True
                if arg is target:
                    return True
    return False
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_rel002.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-rel-002-subprocess-no-timeout.yaml`:

```yaml
id: CG-REL-002
name: Subprocess Without Timeout
severity: HIGH
category: reliability
languages: [python]
scanner: ast
checker: checkers.rel002
pattern: ""
suppress_comment: "# cg-ok: CG-REL-002"
message: "create_subprocess_exec/shell() without asyncio.wait_for() timeout. Process may hang forever."
fix_hint: "Wrap in asyncio.wait_for(create_subprocess_exec(...), timeout=N)"
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-rel-002/fail.py`:

```python
import asyncio


async def run_command():
    proc = await asyncio.create_subprocess_exec("ffmpeg", "-i", "input.mp4")
    await proc.wait()
```

Create `tests/fixtures/cg-rel-002/pass.py`:

```python
import asyncio


async def run_command():
    proc = await asyncio.wait_for(
        asyncio.create_subprocess_exec("ffmpeg", "-i", "input.mp4"),
        timeout=60
    )
```

Create `tests/fixtures/cg-rel-002/suppress.py`:

```python
import asyncio


async def run_command():
    proc = await asyncio.create_subprocess_exec("ffmpeg")  # cg-ok: CG-REL-002 — monitored by watchdog
    await proc.wait()
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/rel002.py rules/cg-rel-002-subprocess-no-timeout.yaml tests/test_checker_rel002.py tests/fixtures/cg-rel-002/
git commit -m "feat: add CG-REL-002 subprocess without timeout checker"
```

---

## Task 9: Checker CG-REL-003 — Unbounded Cache in Handler

**Files:**
- Create: `checkers/rel003.py`
- Create: `tests/test_checker_rel003.py`
- Create: `tests/fixtures/cg-rel-003/fail.py`
- Create: `tests/fixtures/cg-rel-003/pass.py`
- Create: `tests/fixtures/cg-rel-003/suppress.py`
- Create: `rules/cg-rel-003-unbounded-cache.yaml`

- [ ] **Step 1: Write checker unit tests**

Create `tests/test_checker_rel003.py`:

```python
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_checker_rel003.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Implement checker**

Create `checkers/rel003.py`:

```python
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
                if not (isinstance(target, ast.Attribute) and isinstance(target.value, ast.Name) and target.value.id == "self"):
                    continue
                if _is_unbounded_container(stmt.value):
                    violations.append((stmt.lineno, source_lines[stmt.lineno - 1].strip()))

    return violations


def _is_handler_class(node: ast.ClassDef) -> bool:
    if any(kw in node.name.lower() for kw in HANDLER_NAME_KEYWORDS):
        return True
    method_names = {
        item.name for item in ast.iter_child_nodes(node)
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `pytest tests/test_checker_rel003.py -v`
Expected: All PASS

- [ ] **Step 5: Create rule YAML**

Create `rules/cg-rel-003-unbounded-cache.yaml`:

```yaml
id: CG-REL-003
name: Unbounded Cache in Handler
severity: MEDIUM
category: reliability
languages: [python]
scanner: ast
checker: checkers.rel003
pattern: ""
suppress_comment: "# cg-ok: CG-REL-003"
message: "defaultdict or empty dict assigned to self in request handler. Memory grows without bound."
fix_hint: "Use an LRU cache with max size, or move the cache outside the handler with TTL eviction."
```

- [ ] **Step 6: Create test fixtures**

Create `tests/fixtures/cg-rel-003/fail.py`:

```python
from collections import defaultdict


class RequestHandler:
    def __init__(self):
        self.cache = defaultdict(list)

    def handle(self, request):
        self.cache[request.id].append(request.data)
```

Create `tests/fixtures/cg-rel-003/pass.py`:

```python
from functools import lru_cache


class RequestHandler:
    def __init__(self):
        self.name = "handler"

    def handle(self, request):
        return self._process(request.id)

    @lru_cache(maxsize=128)
    def _process(self, request_id):
        return lookup(request_id)
```

Create `tests/fixtures/cg-rel-003/suppress.py`:

```python
from collections import defaultdict


class RequestHandler:
    def __init__(self):
        self.cache = defaultdict(list)  # cg-ok: CG-REL-003 — evicted by hourly cron

    def handle(self, request):
        self.cache[request.id].append(request.data)
```

- [ ] **Step 7: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 8: Commit**

```bash
git add checkers/rel003.py rules/cg-rel-003-unbounded-cache.yaml tests/test_checker_rel003.py tests/fixtures/cg-rel-003/
git commit -m "feat: add CG-REL-003 unbounded cache in handler checker"
```

---

## Task 10: Fixture Integration Tests for AST Rules

**Files:**
- Modify: `tests/test_fixtures_integration.py`

- [ ] **Step 1: Update integration tests to cover AST rules**

Replace `tests/test_fixtures_integration.py` with:

```python
import pytest
from pathlib import Path
from scanners.rule_loader import load_rules
from scanners.regex_scanner import scan_file as regex_scan_file
from scanners.ast_scanner import scan_file as ast_scan_file


@pytest.fixture
def regex_rules(rules_dir):
    return load_rules(rules_dir, scanner_type="regex")


@pytest.fixture
def ast_rules(rules_dir):
    return load_rules(rules_dir, scanner_type="ast")


REGEX_RULE_IDS = ["CG-SEC-002", "CG-SEC-004", "CG-SEC-006", "CG-RES-002", "CG-INP-002"]
AST_RULE_IDS = ["CG-SEC-001", "CG-SEC-003", "CG-SEC-005", "CG-REL-001", "CG-REL-002", "CG-REL-003", "CG-INP-001"]


def _scan_file(file_path, regex_rules, ast_rules):
    if file_path.suffix == ".py":
        return regex_scan_file(file_path, regex_rules) + ast_scan_file(file_path, ast_rules)
    return regex_scan_file(file_path, regex_rules)


@pytest.mark.parametrize("rule_id", REGEX_RULE_IDS)
def test_regex_fail_fixtures_trigger_rule(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    fail_files = list(fixture_dir.glob("fail.*"))
    assert len(fail_files) > 0, f"No fail fixtures for {rule_id}"
    for fail_file in fail_files:
        findings = regex_scan_file(fail_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) > 0, f"{fail_file.name} should trigger {rule_id}"


@pytest.mark.parametrize("rule_id", REGEX_RULE_IDS)
def test_regex_pass_fixtures_are_clean(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    pass_files = list(fixture_dir.glob("pass.*"))
    assert len(pass_files) > 0, f"No pass fixtures for {rule_id}"
    for pass_file in pass_files:
        findings = regex_scan_file(pass_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{pass_file.name} should NOT trigger {rule_id}: {matching}"


@pytest.mark.parametrize("rule_id", REGEX_RULE_IDS)
def test_regex_suppress_fixtures_are_suppressed(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    suppress_files = list(fixture_dir.glob("suppress.*"))
    assert len(suppress_files) > 0, f"No suppress fixtures for {rule_id}"
    for suppress_file in suppress_files:
        findings = regex_scan_file(suppress_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{suppress_file.name} suppression should work for {rule_id}"


@pytest.mark.parametrize("rule_id", AST_RULE_IDS)
def test_ast_fail_fixtures_trigger_rule(rule_id, ast_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    fail_files = list(fixture_dir.glob("fail.py"))
    assert len(fail_files) > 0, f"No fail fixtures for {rule_id}"
    for fail_file in fail_files:
        findings = ast_scan_file(fail_file, ast_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) > 0, f"{fail_file.name} should trigger {rule_id}"


@pytest.mark.parametrize("rule_id", AST_RULE_IDS)
def test_ast_pass_fixtures_are_clean(rule_id, ast_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    pass_files = list(fixture_dir.glob("pass.py"))
    assert len(pass_files) > 0, f"No pass fixtures for {rule_id}"
    for pass_file in pass_files:
        findings = ast_scan_file(pass_file, ast_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{pass_file.name} should NOT trigger {rule_id}: {matching}"


@pytest.mark.parametrize("rule_id", AST_RULE_IDS)
def test_ast_suppress_fixtures_are_suppressed(rule_id, ast_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    suppress_files = list(fixture_dir.glob("suppress.py"))
    assert len(suppress_files) > 0, f"No suppress fixtures for {rule_id}"
    for suppress_file in suppress_files:
        findings = ast_scan_file(suppress_file, ast_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{suppress_file.name} suppression should work for {rule_id}"
```

- [ ] **Step 2: Run integration tests**

Run: `pytest tests/test_fixtures_integration.py -v`
Expected: All PASS (15 regex + 21 AST = 36 tests)

- [ ] **Step 3: Update rule loader test assertions**

In `tests/test_rule_loader.py`, update the count assertions:

- `test_load_rules_returns_all_rules`: change `assert len(rules) == 5` to `assert len(rules) == 12`
- `test_load_rules_filters_by_scanner_type`: change `assert len(regex_rules) == 5` (unchanged), change `assert len(ast_rules) == 0` to `assert len(ast_rules) == 7`
- `test_load_rules_filters_by_language`: change `assert len(py_rules) == 5` to `assert len(py_rules) == 12`, change `assert len(js_rules) == 2` (unchanged)

- [ ] **Step 4: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 5: Commit**

```bash
git add tests/test_fixtures_integration.py tests/test_rule_loader.py
git commit -m "test: update integration tests for AST rules and new rule counts"
```

---

## Task 11: CLI Package

**Files:**
- Create: `code_guardian/__init__.py`
- Create: `code_guardian/__main__.py`
- Create: `code_guardian/cli.py`
- Create: `tests/test_cli.py`
- Modify: `pyproject.toml`

- [ ] **Step 1: Write CLI tests**

Create `tests/test_cli.py`:

```python
import json
import subprocess
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from code_guardian.cli import collect_files, run_scan, format_text, format_json, SEVERITY_RANK


@pytest.fixture
def sample_py(tmp_path):
    f = tmp_path / "bad.py"
    f.write_text('import subprocess\nsubprocess.run(f"ls {user_input}", shell=True)\n')
    return f


@pytest.fixture
def clean_py(tmp_path):
    f = tmp_path / "clean.py"
    f.write_text('x = 1\ny = 2\n')
    return f


def test_collect_files_single_file(sample_py):
    files = collect_files(sample_py)
    assert files == [sample_py]


def test_collect_files_directory(tmp_path):
    (tmp_path / "a.py").write_text("x = 1")
    (tmp_path / "b.js").write_text("x = 1")
    (tmp_path / "c.txt").write_text("x = 1")
    files = collect_files(tmp_path)
    extensions = {f.suffix for f in files}
    assert ".py" in extensions
    assert ".js" in extensions
    assert ".txt" not in extensions


def test_run_scan_finds_violations(sample_py):
    rules_dir = Path(__file__).parent.parent / "rules"
    findings = run_scan([sample_py], rules_dir)
    assert len(findings) > 0
    assert any(f.rule_id == "CG-INP-001" for f in findings)


def test_run_scan_clean_file(clean_py):
    rules_dir = Path(__file__).parent.parent / "rules"
    findings = run_scan([clean_py], rules_dir)
    assert len(findings) == 0


def test_format_json_output(sample_py):
    rules_dir = Path(__file__).parent.parent / "rules"
    findings = run_scan([sample_py], rules_dir)
    output = format_json(findings)
    parsed = json.loads(output)
    assert isinstance(parsed, list)
    assert len(parsed) > 0
    assert "rule_id" in parsed[0]


def test_severity_rank_ordering():
    assert SEVERITY_RANK["CRITICAL"] > SEVERITY_RANK["HIGH"]
    assert SEVERITY_RANK["HIGH"] > SEVERITY_RANK["MEDIUM"]
    assert SEVERITY_RANK["MEDIUM"] > SEVERITY_RANK["LOW"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `pytest tests/test_cli.py -v`
Expected: FAIL with `ModuleNotFoundError`

- [ ] **Step 3: Create CLI package**

Create `code_guardian/__init__.py`:

```python
"""Code Guardian — Universal code quality enforcement toolkit."""
```

Create `code_guardian/__main__.py`:

```python
from code_guardian.cli import main

if __name__ == "__main__":
    main()
```

Create `code_guardian/cli.py`:

```python
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from scanners.rule_loader import load_rules
from scanners.regex_scanner import scan_file as regex_scan_file, Finding
from scanners.ast_scanner import scan_file as ast_scan_file

SCAN_EXTENSIONS = {".py", ".js", ".ts", ".jsx", ".tsx"}
SEVERITY_RANK = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
EXIT_THRESHOLD = SEVERITY_RANK["HIGH"]


def collect_files(path: Path) -> list[Path]:
    if path.is_file():
        return [path]
    return sorted(
        f for f in path.rglob("*")
        if f.is_file() and f.suffix in SCAN_EXTENSIONS
    )


def run_scan(
    files: list[Path],
    rules_dir: Path,
    disabled_rules: list[str] | None = None,
) -> list[Finding]:
    regex_rules = load_rules(rules_dir, scanner_type="regex", disabled_rules=disabled_rules)
    ast_rules = load_rules(rules_dir, scanner_type="ast", disabled_rules=disabled_rules)
    findings: list[Finding] = []

    for file_path in files:
        findings.extend(regex_scan_file(file_path, regex_rules))
        if file_path.suffix == ".py":
            findings.extend(ast_scan_file(file_path, ast_rules))

    findings.sort(key=lambda f: (SEVERITY_RANK.get(f.severity, 0) * -1, f.line_number))
    return findings


def format_text(findings: list[Finding]) -> str:
    if not findings:
        return "No findings."
    lines: list[str] = []
    for f in findings:
        lines.append(f"[{f.rule_id} {f.severity}] {f.rule_name}")
        lines.append(f"  Line {f.line_number}: {f.line_content}")
        lines.append(f"  Fix: {f.fix_hint}")
        lines.append(f"  Suppress: # cg-ok: {f.rule_id} — reason")
        lines.append("")
    return "\n".join(lines)


def format_json(findings: list[Finding]) -> str:
    return json.dumps(
        [
            {
                "rule_id": f.rule_id,
                "rule_name": f.rule_name,
                "severity": f.severity,
                "category": f.category,
                "line_number": f.line_number,
                "line_content": f.line_content,
                "message": f.message,
                "fix_hint": f.fix_hint,
            }
            for f in findings
        ],
        indent=2,
    )


def main() -> None:
    parser = argparse.ArgumentParser(prog="code-guardian", description="Code Guardian scanner")
    sub = parser.add_subparsers(dest="command")

    scan_parser = sub.add_parser("scan", help="Scan files for violations")
    scan_parser.add_argument("path", type=Path, help="File or directory to scan")
    scan_parser.add_argument("--json", action="store_true", dest="json_output", help="Output as JSON")
    scan_parser.add_argument("--rules-dir", type=Path, default=None, help="Path to rules directory")
    scan_parser.add_argument("--severity", default=None, help="Minimum severity to report")

    args = parser.parse_args()
    if args.command != "scan":
        parser.print_help()
        sys.exit(1)

    rules_dir = args.rules_dir or Path(__file__).parent.parent / "rules"
    files = collect_files(args.path)
    findings = run_scan(files, rules_dir)

    if args.severity:
        min_rank = SEVERITY_RANK.get(args.severity.upper(), 0)
        findings = [f for f in findings if SEVERITY_RANK.get(f.severity, 0) >= min_rank]

    if args.json_output:
        print(format_json(findings))
    else:
        print(format_text(findings), file=sys.stderr)

    has_blocking = any(SEVERITY_RANK.get(f.severity, 0) >= EXIT_THRESHOLD for f in findings)
    sys.exit(1 if has_blocking else 0)
```

- [ ] **Step 4: Update pyproject.toml**

Replace `pyproject.toml` with:

```toml
[project]
name = "code-guardian"
version = "0.2.0"
description = "Universal code quality enforcement toolkit"
requires-python = ">=3.11"
license = "MIT"
dependencies = ["pyyaml>=6.0"]

[project.optional-dependencies]
dev = ["pytest>=7.0"]

[project.scripts]
code-guardian = "code_guardian.cli:main"

[tool.pytest.ini_options]
testpaths = ["tests"]

[tool.setuptools]
packages = ["scanners", "checkers", "code_guardian"]

[tool.setuptools.package-data]
"*" = ["../rules/*.yaml"]
```

- [ ] **Step 5: Run CLI tests**

Run: `pytest tests/test_cli.py -v`
Expected: All PASS

- [ ] **Step 6: Run all tests**

Run: `pytest tests/ -v`
Expected: All PASS

- [ ] **Step 7: Commit**

```bash
git add code_guardian/ tests/test_cli.py pyproject.toml
git commit -m "feat: add CLI package with scan command and text/JSON output"
```

---

## Task 12: Pre-commit Hook + Index + Final Validation

**Files:**
- Create: `.pre-commit-hooks.yaml`
- Modify: `rules/index.yaml`

- [ ] **Step 1: Create pre-commit hooks file**

Create `.pre-commit-hooks.yaml` at repo root:

```yaml
- id: code-guardian
  name: Code Guardian
  entry: python -m code_guardian scan
  language: python
  types_or: [python, javascript, ts]
  pass_filenames: true
  require_serial: false
```

- [ ] **Step 2: Regenerate index.yaml**

Run: `node scripts/build-index.js`

Verify the output includes all 12 rules (5 regex + 7 AST).

- [ ] **Step 3: Run the full test suite**

Run: `pytest tests/ -v`
Expected: All PASS (~110 tests)

- [ ] **Step 4: Run the CLI end-to-end against test fixtures**

Run: `python -m code_guardian scan tests/fixtures/cg-inp-001/fail.py`
Expected: Exit code 1, output shows CG-INP-001 CRITICAL finding

Run: `python -m code_guardian scan tests/fixtures/cg-inp-001/pass.py`
Expected: Exit code 0, "No findings."

Run: `python -m code_guardian scan tests/fixtures/ --json`
Expected: JSON array with findings from all fail fixtures

- [ ] **Step 5: Commit**

```bash
git add .pre-commit-hooks.yaml rules/index.yaml
git commit -m "feat: add pre-commit hook config and regenerate rule index"
```

- [ ] **Step 6: Tag release**

```bash
git tag v0.2.0
git push origin master --tags
```
