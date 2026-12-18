## cli: openminion doctor --json exits with error when config is missing

The `openminion doctor --json` command fails to return JSON when the configuration file is missing, instead exiting with status code 2 and printing an error message to stderr.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

JSON output on stdout indicating the configuration status.

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-348bznvl/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-348bznvl/home/.openminion/agents.json
```

</details>

### Environment

Linux-7.0.0-48-generic-x86_64-with-glibc2.43 (Python 3.11.18, openminion 0.1.27)

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: This issue reports identical behavior where non-JSON output is emitted when the config is missing.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 107.4, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config"}}, {"tool": "find_existing_issues", "args": {"query": "openminion config not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}, {"tool": "find_existing_issues", "args": {"query": "config file not found doctor json"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config missing"}}, {"tool": "find_related_prs", "args": {"query": "doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "DUP"}, {"1088": "DUP"}], "consensus": {"1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "session_id": "repro-scribe-writer", "report": {"title": "cli: openminion doctor --json exits with error when config is missing", "summary": "The `openminion doctor --json` command fails to return JSON when the configuration file is missing, instead exiting with status code 2 and printing an error message to stderr.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "JSON output on stdout indicating the configuration status.", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-348bznvl/home/.openminion/agents.json", "environment": "Linux-7.0.0-48-generic-x86_64-with-glibc2.43 (Python 3.11.18, openminion 0.1.27)", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "This issue reports identical behavior where non-JSON output is emitted when the config is missing."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
