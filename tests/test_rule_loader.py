from scanners.rule_loader import load_rules, Rule


def test_load_rules_returns_all_rules(rules_dir):
    rules = load_rules(rules_dir)
    assert len(rules) == 12
    assert all(isinstance(r, Rule) for r in rules)


def test_load_rules_parses_fields(rules_dir):
    rules = load_rules(rules_dir)
    sec002 = next(r for r in rules if r.id == "CG-SEC-002")
    assert sec002.name == "PostgREST Query Injection"
    assert sec002.severity == "HIGH"
    assert sec002.category == "security"
    assert sec002.languages == ["python"]
    assert sec002.scanner == "regex"
    assert "query" in sec002.pattern
    assert sec002.suppress_comment == "# cg-ok: CG-SEC-002"


def test_load_rules_filters_by_scanner_type(rules_dir):
    regex_rules = load_rules(rules_dir, scanner_type="regex")
    assert len(regex_rules) == 5
    assert all(r.scanner == "regex" for r in regex_rules)
    ast_rules = load_rules(rules_dir, scanner_type="ast")
    assert len(ast_rules) == 7


def test_load_rules_filters_disabled_rules(rules_dir):
    rules = load_rules(rules_dir, disabled_rules=["CG-SEC-002", "CG-SEC-004"])
    assert len(rules) == 10
    ids = {r.id for r in rules}
    assert "CG-SEC-002" not in ids
    assert "CG-SEC-004" not in ids


def test_load_rules_filters_by_language(rules_dir):
    py_rules = load_rules(rules_dir, language="python")
    assert len(py_rules) == 12  # all 12 rules include python
    js_rules = load_rules(rules_dir, language="javascript")
    assert len(js_rules) == 2  # CG-SEC-004 and CG-INP-002


def test_load_rules_includes_checker_field(rules_dir):
    rules = load_rules(rules_dir)
    for rule in rules:
        assert hasattr(rule, "checker")
    regex_rule = next(r for r in rules if r.id == "CG-SEC-002")
    assert regex_rule.checker == ""
