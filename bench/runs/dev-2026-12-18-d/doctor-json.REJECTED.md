## cli: openminion doctor --json emits plain-text error when config is missing

When running `openminion doctor --json` with a missing configuration file, the CLI outputs a plain-text error message to stderr and exits with a non-zero code instead of returning structured JSON.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

JSON output on stdout indicating the missing configuration error.

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-f2tfiosc/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-f2tfiosc/home/.openminion/agents.json
```

</details>

### Environment

Linux/x86_64, missing ~/.openminion/agents.json

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: Identical issue where doctor --json emits non-JSON output when configuration is missing.

### Severity

minor

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 107.5, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config file not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_related_prs", "args": {"query": "doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}], "checks": ["environment was never captured, so the report's environment line is the model's guess"], "hunter_verdicts": [{"1088": "DUP"}, {"1088": "DUP"}], "consensus": {"1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 25, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T090538-1", "report": {"title": "cli: openminion doctor --json emits plain-text error when config is missing", "summary": "When running `openminion doctor --json` with a missing configuration file, the CLI outputs a plain-text error message to stderr and exits with a non-zero code instead of returning structured JSON.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "JSON output on stdout indicating the missing configuration error.", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-f2tfiosc/home/.openminion/agents.json", "environment": "Linux/x86_64, missing ~/.openminion/agents.json", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "Identical issue where doctor --json emits non-JSON output when configuration is missing."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
