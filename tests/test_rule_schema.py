import yaml
from pathlib import Path

REQUIRED_FIELDS = {"id", "name", "severity", "category", "languages", "scanner", "pattern", "suppress_comment", "message", "fix_hint"}
VALID_SEVERITIES = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
VALID_SCANNERS = {"regex", "ast", "cross_file"}

def test_all_rule_files_have_required_fields():
    rules_dir = Path(__file__).parent.parent / "rules"
    rule_files = list(rules_dir.glob("cg-*.yaml"))
    assert len(rule_files) > 0, "No rule files found"
    for rule_file in rule_files:
        with open(rule_file) as f:
            rule = yaml.safe_load(f)
        missing = REQUIRED_FIELDS - set(rule.keys())
        assert not missing, f"{rule_file.name} missing fields: {missing}"
        assert rule["severity"] in VALID_SEVERITIES, f"{rule_file.name}: invalid severity {rule['severity']}"
        assert rule["scanner"] in VALID_SCANNERS, f"{rule_file.name}: invalid scanner {rule['scanner']}"
        assert isinstance(rule["languages"], list), f"{rule_file.name}: languages must be a list"

def test_index_yaml_matches_rule_files():
    rules_dir = Path(__file__).parent.parent / "rules"
    with open(rules_dir / "index.yaml") as f:
        index = yaml.safe_load(f)
    rule_files = sorted(rules_dir.glob("cg-*.yaml"))
    assert len(index["rules"]) == len(rule_files)
    index_ids = {r["id"] for r in index["rules"]}
    for rule_file in rule_files:
        with open(rule_file) as f:
            rule = yaml.safe_load(f)
        assert rule["id"] in index_ids, f"{rule['id']} missing from index"
