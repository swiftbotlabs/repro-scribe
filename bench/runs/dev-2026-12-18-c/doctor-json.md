## CLI: doctor --json fails to output JSON when config file is missing

The `openminion doctor --json` command emits a plain-text error message to stderr instead of a structured JSON object when the configuration file is missing, failing to respect the requested output format.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

A structured JSON object on stdout.

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-2klrxkkn/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-2klrxkkn/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: This issue directly describes the same symptom where doctor --json outputs non-JSON content when config is missing.

### Severity

minor

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 105.3, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_related_prs", "args": {"query": "doctor json missing config"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_related_prs", "args": {"query": "doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "DUP"}, {"1088": "DUP"}], "consensus": {"1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T084845-1", "report": {"title": "CLI: doctor --json fails to output JSON when config file is missing", "summary": "The `openminion doctor --json` command emits a plain-text error message to stderr instead of a structured JSON object when the configuration file is missing, failing to respect the requested output format.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "A structured JSON object on stdout.", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-2klrxkkn/home/.openminion/agents.json", "environment": "Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "This issue directly describes the same symptom where doctor --json outputs non-JSON content when config is missing."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
