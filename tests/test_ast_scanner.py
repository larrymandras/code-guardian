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
