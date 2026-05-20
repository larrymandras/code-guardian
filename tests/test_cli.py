import json
from pathlib import Path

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
