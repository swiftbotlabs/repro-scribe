## cli: openminion verify unit fails on pip/wheel install (tests directory not found)

Running `openminion verify` on a normal pip-installed environment (openminion 0.1.27) fails the whole verify suite (unit, smoke, skills) and exits 1. The unit step fails because the tests directory is not present in a pip/wheel install, and the reporter's expectation is that verify should pass or skip its unit step on a normal pip install. The duplicate hunter confirmed this is the same issue as #1023 ('cli: openminion verify unit fails unconditionally in pip/wheel installs (tests directory not found)').

### Reproduce

```bash
openminion verify
```

Reproduced here: **yes** (exit code 1)

### Expected

`openminion verify` should pass, or skip its unit step, on a normal pip install (per the reporter's note).

### Actual

`openminion verify` exited 1 with 'verify: FAIL suite=all'; the decisive line is "verify unit: tests directory not found: /data/cortensor-hack5/.venv127/lib/python3.11/tests", and the output also shows 'verify skills: fail (skills=0 warnings=0 errors=1)' plus failing doctor and agent-check smoke steps.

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

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1023 https://github.com/openminion/openminion/issues/1023: Same symptom: verify unit fails unconditionally in pip/wheel installs with 'tests directory not found'; confirmed as a duplicate by the hunter (DUP #1023).

### Severity

major

### Suggested fix

In the `openminion verify` command's unit step, detect a pip/wheel install where the tests directory is absent and skip (rather than fail) the unit check; see #1023 for the same symptom.

<!-- repro-scribe trace: {"seconds": 1147.6, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion verify"}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "chatcmpl-tool-bad67a42c1fff948"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "verify skills fail"}}, {"tool": "find_existing_issues", "args": {"query": "skills=0 errors=1"}}, {"tool": "find_existing_issues", "args": {"query": "verify unit step pip install"}}, {"tool": "find_related_prs", "args": {"query": "verify skills unit step"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1023"}}, {"tool": "find_existing_issues", "args": {"query": "verify skills fail errors"}}, {"tool": "find_existing_issues", "args": {"query": "openminion verify skills fail"}}, {"tool": "find_existing_issues", "args": {"query": "\"Failure to look up\" verify skills"}}, {"tool": "find_related_prs", "args": {"query": "verify unit fails pip wheel install"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1023"}}], "checks": ["ok"], "hunter_verdicts": [{"1023": "DUP"}, {"1023": "DUP"}], "consensus": {"1023": "DUP"}, "handoff_used": false, "signature": "6f25de1e82b02d06", "stream_events": 22, "writer_retries": ["ProviderError: TIMEOUT: The configured model provider timed out before it could return a decision (openai timeout: TimeoutError: The read operation timed out). Please retry."], "model_skipped": ["capture_environment"], "step_failures": [], "session_id": "repro-scribe-writer-20261218T130606-2", "report": {"title": "cli: openminion verify unit fails on pip/wheel install (tests directory not found)", "summary": "Running `openminion verify` on a normal pip-installed environment (openminion 0.1.27) fails the whole verify suite (unit, smoke, skills) and exits 1. The unit step fails because the tests directory is not present in a pip/wheel install, and the reporter's expectation is that verify should pass or skip its unit step on a normal pip install. The duplicate hunter confirmed this is the same issue as #1023 ('cli: openminion verify unit fails unconditionally in pip/wheel installs (tests directory not found)').", "reproduction_command": "openminion verify", "reproduced": true, "exit_code": 1, "expected": "`openminion verify` should pass, or skip its unit step, on a normal pip install (per the reporter's note).", "actual": "`openminion verify` exited 1 with 'verify: FAIL suite=all'; the decisive line is \"verify unit: tests directory not found: /data/cortensor-hack5/.venv127/lib/python3.11/tests\", and the output also shows 'verify skills: fail (skills=0 warnings=0 errors=1)' plus failing doctor and agent-check smoke steps.", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1023, "url": "https://github.com/openminion/openminion/issues/1023", "why": "Same symptom: verify unit fails unconditionally in pip/wheel installs with 'tests directory not found'; confirmed as a duplicate by the hunter (DUP #1023)."}], "severity": "major", "suggested_fix": "In the `openminion verify` command's unit step, detect a pip/wheel install where the tests directory is absent and skip (rather than fail) the unit check; see #1023 for the same symptom."}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
