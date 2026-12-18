## cli: openminion doctor --json outputs plain text instead of JSON when config is missing

When the openminion configuration file is missing, running `openminion doctor --json` results in a plain text error message on stderr rather than a JSON response.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

JSON output on stdout indicating the error or status.

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-sgwis139/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-sgwis139/home/.openminion/agents.json
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: The reported symptom matches exactly.

### Severity

minor

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 232.3, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "DUP"}, {"1088": "DUP"}], "consensus": {"1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T101734-1", "report": {"title": "cli: openminion doctor --json outputs plain text instead of JSON when config is missing", "summary": "When the openminion configuration file is missing, running `openminion doctor --json` results in a plain text error message on stderr rather than a JSON response.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "JSON output on stdout indicating the error or status.", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-sgwis139/home/.openminion/agents.json", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "The reported symptom matches exactly."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini-run2/ledger.jsonl"} -->
