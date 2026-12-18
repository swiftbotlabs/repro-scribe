## openminion doctor --json emits non-JSON output when config is missing

When running `openminion doctor --json` with a missing configuration file, openminion raises an unhandled error to stderr instead of returning a JSON-formatted response.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

JSON-formatted output on stdout even when the config is missing.

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-j_00w_1k/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-j_00w_1k/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: Same symptom: openminion doctor --json emits non-JSON output when config is missing.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 102.8, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config file not found"}}, {"tool": "find_existing_issues", "args": {"query": "doctor json config file not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json config file not found"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_existing_issues", "args": {"query": "config file not found doctor"}}, {"tool": "find_related_prs", "args": {"query": "doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "DUP"}, {"1088": "DUP"}], "consensus": {"1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T093115-1", "report": {"title": "openminion doctor --json emits non-JSON output when config is missing", "summary": "When running `openminion doctor --json` with a missing configuration file, openminion raises an unhandled error to stderr instead of returning a JSON-formatted response.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "JSON-formatted output on stdout even when the config is missing.", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-j_00w_1k/home/.openminion/agents.json", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "Same symptom: openminion doctor --json emits non-JSON output when config is missing."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
