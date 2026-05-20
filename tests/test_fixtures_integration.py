import pytest
from pathlib import Path
from scanners.rule_loader import load_rules
from scanners.regex_scanner import scan_file


@pytest.fixture
def regex_rules(rules_dir):
    return load_rules(rules_dir, scanner_type="regex")


RULE_IDS = ["CG-SEC-002", "CG-SEC-004", "CG-SEC-006", "CG-RES-002", "CG-INP-002"]


@pytest.mark.parametrize("rule_id", RULE_IDS)
def test_fail_fixtures_trigger_rule(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    fail_files = list(fixture_dir.glob("fail.*"))
    assert len(fail_files) > 0, f"No fail fixtures for {rule_id}"
    for fail_file in fail_files:
        findings = scan_file(fail_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) > 0, f"{fail_file.name} should trigger {rule_id}"


@pytest.mark.parametrize("rule_id", RULE_IDS)
def test_pass_fixtures_are_clean(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    pass_files = list(fixture_dir.glob("pass.*"))
    assert len(pass_files) > 0, f"No pass fixtures for {rule_id}"
    for pass_file in pass_files:
        findings = scan_file(pass_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{pass_file.name} should NOT trigger {rule_id}: {matching}"


@pytest.mark.parametrize("rule_id", RULE_IDS)
def test_suppress_fixtures_are_suppressed(rule_id, regex_rules, fixtures_dir):
    fixture_dir = fixtures_dir / rule_id.lower()
    suppress_files = list(fixture_dir.glob("suppress.*"))
    assert len(suppress_files) > 0, f"No suppress fixtures for {rule_id}"
    for suppress_file in suppress_files:
        findings = scan_file(suppress_file, regex_rules)
        matching = [f for f in findings if f.rule_id == rule_id]
        assert len(matching) == 0, f"{suppress_file.name} suppression should work for {rule_id}"
