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
