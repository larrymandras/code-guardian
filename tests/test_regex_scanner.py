import re
from scanners.regex_scanner import scan_text, Finding
from scanners.rule_loader import Rule


MOCK_RULE = Rule(
    id="CG-SEC-002",
    name="PostgREST Query Injection",
    severity="HIGH",
    category="security",
    languages=["python"],
    scanner="regex",
    pattern=r'query\s*=\s*f["\x27]',
    suppress_comment="# cg-ok: CG-SEC-002",
    message="Raw f-string in PostgREST query parameter.",
    fix_hint="Use postgrest_filter() instead.",
)


def test_scan_text_finds_violation():
    text = 'result = client.execute(query=f"slug=eq.{slug}")'
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 1
    assert findings[0].rule_id == "CG-SEC-002"
    assert findings[0].line_number == 1
    assert findings[0].severity == "HIGH"


def test_scan_text_clean_code_returns_empty():
    text = 'result = client.execute(query="slug=eq.test")'
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 0


def test_scan_text_respects_suppression():
    text = 'result = client.execute(query=f"slug=eq.{slug}")  # cg-ok: CG-SEC-002 — validated'
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 0


def test_scan_text_suppression_requires_matching_rule_id():
    text = 'result = client.execute(query=f"slug=eq.{slug}")  # cg-ok: CG-SEC-999 — wrong id'
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 1


def test_scan_text_reports_correct_line_numbers():
    text = "line1\nline2\nquery = f'bad'\nline4"
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 1
    assert findings[0].line_number == 3
    assert "query" in findings[0].line_content


def test_scan_text_multiple_violations():
    text = 'query=f"a"\nclean\nquery=f"b"'
    findings = scan_text(text, [MOCK_RULE])
    assert len(findings) == 2
    assert findings[0].line_number == 1
    assert findings[1].line_number == 3


def test_scan_text_multiple_rules():
    medium_rule = Rule(
        id="CG-RES-002",
        name="Unbounded Body Read",
        severity="MEDIUM",
        category="resource",
        languages=["python"],
        scanner="regex",
        pattern=r"(?:request|body|stream)\.read\(\s*\)",
        suppress_comment="# cg-ok: CG-RES-002",
        message="Reading without size limit.",
        fix_hint="Pass max size.",
    )
    text = 'query=f"bad"\ndata = request.read()'
    findings = scan_text(text, [MOCK_RULE, medium_rule])
    assert len(findings) == 2
    ids = {f.rule_id for f in findings}
    assert ids == {"CG-SEC-002", "CG-RES-002"}
