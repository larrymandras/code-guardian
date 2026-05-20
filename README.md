# Code Guardian

Universal code quality enforcement toolkit. Prevents known-bad patterns at write-time (Claude Code hook), commit-time (pre-commit), and merge-time (GitHub Action).

## Phase 1: Regex Scanner + Claude Code Hook

Five regex rules covering PostgREST injection, wildcard CORS, unsanitized filenames, unbounded body reads, and missing env crash guards.

### Install (Claude Code hook)

```bash
cd code-guardian
npm install
node hooks/install.js --global
```

### Run scanner (Python)

```bash
pip install -e ".[dev]"
pytest
```
