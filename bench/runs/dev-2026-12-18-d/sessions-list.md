## openminion sessions list: startup error when configuration file is missing

Running `openminion sessions list` on a fresh install attempts to read `agents.json` before it is initialized, causing a startup error instead of gracefully handling the missing configuration.

### Reproduce

```bash
openminion sessions list
```

Reproduced here: **yes** (exit code 1)

### Expected

An empty list or a clear next step, with the same exit code as other commands.

### Actual

openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-px5vig2p/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-px5vig2p/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, platform Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- none found

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 131.1, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion sessions list"}}, {"tool": "capture_environment", "args": {}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_967680406310062969"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions config file not found"}}, {"tool": "find_existing_issues", "args": {"query": "sessions agents.json"}}, {"tool": "find_related_prs", "args": {"query": "openminion sessions agents.json"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions config missing"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list config file not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion sessions config file not found"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": true, "signature": "fb6e690c165b5107", "stream_events": 39, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T090752-1", "report": {"title": "openminion sessions list: startup error when configuration file is missing", "summary": "Running `openminion sessions list` on a fresh install attempts to read `agents.json` before it is initialized, causing a startup error instead of gracefully handling the missing configuration.", "reproduction_command": "openminion sessions list", "reproduced": true, "exit_code": 1, "expected": "An empty list or a clear next step, with the same exit code as other commands.", "actual": "openminion sessions: startup error \u2014 config file not found: /data/cortensor-hack5/tmp/repro-px5vig2p/home/.openminion/agents.json", "environment": "Python 3.11.18, platform Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
