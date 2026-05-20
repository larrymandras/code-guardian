# Code Guardian Phase 2 — AST Scanner + Pre-commit Hook

**Date:** 2026-05-20
**Status:** Approved
**Repo:** `larrymandras/code-guardian`
**Parent spec:** `astridr-repo/docs/superpowers/specs/2026-05-20-code-guardian-design.md`

## Scope

Phase 2 adds an AST scanner for Python, 7 AST-based rules, a CLI entry point, and pre-commit framework integration. The Claude Code hook (Layer 1) remains regex-only.

## Architecture

### AST Scanner (`scanners/ast_scanner.py`)

Mirrors the regex scanner interface. Returns the same `Finding` dataclass.

```python
def scan_text(text: str, rules: list[Rule], filename: str = "") -> list[Finding]:
    """Parse text as Python AST, run all AST checkers, return findings."""

def scan_file(file_path: Path, rules: list[Rule]) -> list[Finding]:
    """Read file, parse AST, run checkers filtered by language."""
```

Internally:
1. `ast.parse(text)` — Python stdlib, no new dependencies
2. For each AST rule, dynamically import the checker via `importlib.import_module(rule.checker)`
3. Call `checker.check(tree, source_lines)` which returns `list[tuple[int, str]]` (line_number, line_content)
4. Wrap results into `Finding` objects using the rule's metadata
5. Filter suppressed lines (`cg-ok: RULE-ID` in comment on same line)

Suppression is handled by the scanner, not individual checkers — checkers just report violations.

### Checker Function Contract

```python
# checkers/<rule>.py

import ast

def check(tree: ast.AST, source_lines: list[str]) -> list[tuple[int, str]]:
    """
    Walk the AST and return violations as (line_number, line_content) tuples.
    line_number is 1-indexed. line_content is the stripped source line.
    """
```

Each checker is a single module in `checkers/`. Receives the parsed AST and source lines. Returns raw violations — the scanner handles suppression and Finding construction.

### Rule YAML Extension

AST rules use `checker` instead of `pattern`:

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
message: "asyncio.create_task() without add_done_callback in the same scope."
fix_hint: "Add task.add_done_callback(handle_exception) after create_task()"
```

The `pattern` field is kept empty for schema compatibility. The `checker` field is a dotted Python module path. The rule loader is extended with an optional `checker` field (defaults to `""`).

### Rule Loader Changes (`scanners/rule_loader.py`)

The `Rule` dataclass gains one field:

```python
@dataclass(frozen=True)
class Rule:
    # ... existing fields ...
    checker: str = ""  # dotted module path, e.g. "checkers.sec001"
```

`load_rules()` reads the optional `checker` key from YAML, defaulting to `""`. Regex rules continue to use `pattern`; AST rules use `checker`. No other changes.

## The 7 AST Rules

### CG-SEC-001: Untracked Async Task (HIGH)

**Detects:** `asyncio.create_task()` calls where the returned task is not followed by `add_done_callback()` in the same scope.

**Checker logic:** Walk for `ast.Call` nodes matching `create_task`. If the result is assigned (e.g., `task = create_task(...)`), check whether `task.add_done_callback(...)` appears later in the same scope. If unassigned or no callback found, flag.

### CG-SEC-003: Path Traversal via Unresolved Path (HIGH)

**Detects:** `Path(x).is_relative_to(y)` or `path.is_relative_to(y)` without a preceding `.resolve()` call on the same variable.

**Checker logic:** Walk for `ast.Call` where func is `is_relative_to`. Trace the receiver back through assignments. Flag if no `.resolve()` call appears in the chain.

### CG-SEC-005: Fail-Open Auth (CRITICAL)

**Detects:** Auth guard patterns where a missing credential causes the check to be skipped rather than denied. Patterns: `if not api_key: return`, `if not token: continue`, `if key is None: pass`.

**Checker logic:** Walk `ast.If` nodes where the test is `not <name>` or `<name> is None`, the name contains auth-related keywords (api_key, token, secret, credential, auth, password), and the body is a single `return`, `continue`, or `pass` statement.

### CG-REL-001: Fake Success Stub (MEDIUM)

**Detects:** Methods that return fake success values (`True`, `{}`, `"ok"`, `"success"`) when a dependency is `None`, masking broken wiring.

**Checker logic:** Walk `ast.If` nodes inside methods where the test is `self.X is None` or `not self.X`, and the body returns a literal truthy value (`True`, empty dict, success strings).

### CG-REL-002: Subprocess Without Timeout (HIGH)

**Detects:** `asyncio.create_subprocess_exec/shell()` calls not wrapped in `asyncio.wait_for(..., timeout=)`.

**Checker logic:** Walk for `ast.Call` matching `create_subprocess_exec` or `create_subprocess_shell`. Check if the enclosing `await` expression is inside an `asyncio.wait_for()` call. Flag if not.

### CG-REL-003: Unbounded Cache in Handler (MEDIUM)

**Detects:** `defaultdict(...)` or `{}` assigned to `self.*` inside a class that handles requests (inherits from handler/view base classes or has handle/dispatch methods), creating an unbounded in-memory cache.

**Checker logic:** Walk `ast.ClassDef` nodes. If the class has methods named `handle`, `dispatch`, `post`, `get`, `__call__`, or inherits from common handler bases, check `__init__` for `self.X = defaultdict(...)` or `self.X = {}` assignments. Flag them.

### CG-INP-001: Shell Injection via F-string (CRITICAL)

**Detects:** `subprocess.run()`, `subprocess.call()`, `subprocess.Popen()`, `os.system()` called with an f-string argument.

**Checker logic:** Walk `ast.Call` matching subprocess/os.system functions. Check if any argument is an `ast.JoinedStr` (f-string). Flag if so.

## CLI (`code_guardian/`)

### Entry Point

```bash
python -m code_guardian scan <path> [--staged] [--json] [--severity HIGH]
```

- `scan <path>` — scan file or directory recursively (`.py`, `.js`, `.ts` files)
- `--staged` — scan only git-staged files (`git diff --cached --name-only`)
- `--json` — output findings as JSON array
- `--severity` — minimum severity to report (default: all)
- Exit code: 1 if any findings at or above `HIGH`, 0 otherwise

### Implementation

- `code_guardian/__main__.py` — `python -m` entry point, calls `cli.main()`
- `code_guardian/cli.py` — argument parsing, orchestrates regex + AST scanners, formats output

The CLI loads rules from the package's `rules/` directory (or `--rules-dir` override), runs both scanners on each file, deduplicates findings, and outputs results.

## Pre-commit Integration

### `.pre-commit-hooks.yaml` (repo root)

```yaml
- id: code-guardian
  name: Code Guardian
  entry: python -m code_guardian scan --staged
  language: python
  types_or: [python, javascript, ts]
  pass_filenames: false
```

### Consumer usage

```yaml
# .pre-commit-config.yaml in consuming repo
- repo: https://github.com/larrymandras/code-guardian
  rev: v0.2.0
  hooks:
    - id: code-guardian
```

No shell script wrapper needed — pre-commit handles Python package installation and invokes the CLI directly.

## Testing

### Test Structure

```
tests/
├── fixtures/
│   ├── cg-sec-001/          # NEW
│   │   ├── fail.py
│   │   ├── pass.py
│   │   └── suppress.py
│   ├── cg-sec-003/          # NEW
│   ├── cg-sec-005/          # NEW
│   ├── cg-rel-001/          # NEW
│   ├── cg-rel-002/          # NEW
│   ├── cg-rel-003/          # NEW
│   ├── cg-inp-001/          # NEW
│   └── ... (existing regex fixtures)
├── test_ast_scanner.py       # scan_text/scan_file with AST rules
├── test_checker_sec001.py    # unit test for checker function
├── test_checker_sec003.py
├── test_checker_sec005.py
├── test_checker_rel001.py
├── test_checker_rel002.py
├── test_checker_rel003.py
├── test_checker_inp001.py
├── test_cli.py               # CLI argument parsing + output formatting
├── test_fixtures_integration.py  # MODIFIED — add AST rule IDs
└── ... (existing tests unchanged)
```

Each checker gets:
- Unit tests calling `check(tree, lines)` directly
- Fixture-based integration tests via the existing parametrized test pattern
- Suppression tests verifying `cg-ok` works through the AST scanner

### Test Count Estimate

- 7 checkers x ~5 unit tests = ~35
- 7 rules x 3 fixture tests = 21
- AST scanner tests: ~8
- CLI tests: ~6
- Total new: ~70 tests

## File Inventory

### New Files

| Path | Purpose |
|---|---|
| `checkers/__init__.py` | Package init |
| `checkers/sec001.py` | CG-SEC-001 checker |
| `checkers/sec003.py` | CG-SEC-003 checker |
| `checkers/sec005.py` | CG-SEC-005 checker |
| `checkers/rel001.py` | CG-REL-001 checker |
| `checkers/rel002.py` | CG-REL-002 checker |
| `checkers/rel003.py` | CG-REL-003 checker |
| `checkers/inp001.py` | CG-INP-001 checker |
| `scanners/ast_scanner.py` | AST scanner (mirrors regex_scanner) |
| `code_guardian/__init__.py` | CLI package init |
| `code_guardian/__main__.py` | `python -m` entry point |
| `code_guardian/cli.py` | CLI implementation |
| `.pre-commit-hooks.yaml` | Pre-commit framework hook definition |
| `rules/cg-sec-001-*.yaml` | 7 new AST rule YAML files |
| `rules/cg-sec-003-*.yaml` | |
| `rules/cg-sec-005-*.yaml` | |
| `rules/cg-rel-001-*.yaml` | |
| `rules/cg-rel-002-*.yaml` | |
| `rules/cg-rel-003-*.yaml` | |
| `rules/cg-inp-001-*.yaml` | |
| `tests/fixtures/cg-sec-001/` | 7 new fixture directories (fail/pass/suppress each) |
| `tests/test_ast_scanner.py` | AST scanner tests |
| `tests/test_checker_*.py` | 7 checker unit test files |
| `tests/test_cli.py` | CLI tests |

### Modified Files

| Path | Change |
|---|---|
| `scanners/rule_loader.py` | Add optional `checker` field to `Rule` dataclass |
| `tests/test_fixtures_integration.py` | Add AST rule IDs, call AST scanner for `scanner: ast` rules |
| `pyproject.toml` | Add `checkers` and `code_guardian` packages, add console_scripts entry |
| `rules/index.yaml` | Add 7 AST rule entries |

## Dependencies

No new dependencies. `ast` is Python stdlib. The existing `pyyaml` handles YAML loading.

## Performance

- AST parsing: ~50ms per file for typical modules
- 7 checkers per file: ~10ms total (single AST walk, lightweight node matching)
- Expected: <200ms per file, <2s for a typical project scan
- Claude Code hook is NOT affected — stays regex-only at ~45ms

## Deliverables

- AST scanner + 7 checkers with full test coverage
- CLI: `python -m code_guardian scan`
- Pre-commit hook registered in `.pre-commit-hooks.yaml`
- All existing Phase 1 tests continue to pass
- Tagged as `v0.2.0`
