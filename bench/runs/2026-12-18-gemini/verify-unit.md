## cli: openminion verify fails unit, smoke, and skills checks on standard pip install due to missing test directory

Running `openminion verify` on a standard pip installation fails with exit code 1 because the unit test directory is missing from the package layout, leading to cascading failures in unit, smoke, and skills verification suites.

### Reproduce

```bash
openminion verify
```

Reproduced here: **yes** (exit code 1)

### Expected

`openminion verify` should pass or gracefully skip its unit step on a normal pip install.

### Actual

verify unit: tests directory not found: /data/cortensor-hack5/.venv127/lib/python3.11/tests

<details><summary>Output (tail)</summary>

```text
verify unit: tests directory not found: /data/cortensor-hack5/.venv127/lib/python3.11/tests
verify smoke: doctor => fail
verify smoke: protocol => ok
verify smoke: agent-check => fail
verify skills: fail (skills=0 warnings=0 errors=1)
verify: FAIL suite=all
- unit: fail
- smoke: fail
- skills: fail
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- #1023 https://github.com/openminion/openminion/issues/1023: Identical symptom where `openminion verify unit` fails unconditionally in pip/wheel installs because the tests directory is not found.

### Severity

major

### Suggested fix

Update the verification logic to check if the test directory exists before running unit tests, or package the tests with the wheel installation.

<!-- repro-scribe trace: {"seconds": 102.8, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion verify"}}, {"tool": "capture_environment", "args": {}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_14025599870156720273"}}, {"tool": "find_existing_issues", "args": {"query": "verify skills fail"}}, {"tool": "find_existing_issues", "args": {"query": "openminion verify unit fails pip"}}, {"tool": "find_related_prs", "args": {"query": "verify unit fails pip"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1023"}}, {"tool": "find_existing_issues", "args": {"query": "openminion verify fail"}}, {"tool": "find_related_prs", "args": {"query": "verify unit fails pip"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1023"}}], "checks": ["ok"], "hunter_verdicts": [{"1023": "DUP"}, {"1023": "DUP"}], "consensus": {"1023": "DUP"}, "handoff_used": false, "signature": "6f25de1e82b02d06", "stream_events": 29, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T093733-1", "report": {"title": "cli: openminion verify fails unit, smoke, and skills checks on standard pip install due to missing test directory", "summary": "Running `openminion verify` on a standard pip installation fails with exit code 1 because the unit test directory is missing from the package layout, leading to cascading failures in unit, smoke, and skills verification suites.", "reproduction_command": "openminion verify", "reproduced": true, "exit_code": 1, "expected": "`openminion verify` should pass or gracefully skip its unit step on a normal pip install.", "actual": "verify unit: tests directory not found: /data/cortensor-hack5/.venv127/lib/python3.11/tests", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [{"number": 1023, "url": "https://github.com/openminion/openminion/issues/1023", "why": "Identical symptom where `openminion verify unit` fails unconditionally in pip/wheel installs because the tests directory is not found."}], "severity": "major", "suggested_fix": "Update the verification logic to check if the test directory exists before running unit tests, or package the tests with the wheel installation."}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
