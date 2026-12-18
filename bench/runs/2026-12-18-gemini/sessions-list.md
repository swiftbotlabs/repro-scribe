## openminion sessions list: startup error due to missing agents.json on fresh install

Running `openminion sessions list` on a fresh installation fails during startup because the CLI expects the configuration file `agents.json` to be present, but it is not automatically created.

### Reproduce

```bash
openminion sessions list
```

Reproduced here: **yes** (exit code 1)

### Expected

An empty list or clear next step on a fresh install, with exit code 0.

### Actual

openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-gbf5x27l/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-gbf5x27l/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- none found

### Severity

major

### Suggested fix

Implement automatic creation of default configuration files/directories during CLI startup or when invoking commands that require them.

<!-- repro-scribe trace: {"seconds": 202.9, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion sessions list"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions config file not found"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list agents.json missing"}}, {"tool": "find_existing_issues", "args": {"query": "sessions list agents.json"}}, {"tool": "find_related_prs", "args": {"query": "openminion sessions list agents.json"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions config missing"}}, {"tool": "find_existing_issues", "args": {"query": "sessions list agents.json missing"}}, {"tool": "find_related_prs", "args": {"query": "sessions list config missing"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": false, "signature": "fb6e690c165b5107", "stream_events": 32, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T093331-1", "report": {"title": "openminion sessions list: startup error due to missing agents.json on fresh install", "summary": "Running `openminion sessions list` on a fresh installation fails during startup because the CLI expects the configuration file `agents.json` to be present, but it is not automatically created.", "reproduction_command": "openminion sessions list", "reproduced": true, "exit_code": 1, "expected": "An empty list or clear next step on a fresh install, with exit code 0.", "actual": "openminion sessions: startup error \u2014 config file not found: /data/cortensor-hack5/tmp/repro-gbf5x27l/home/.openminion/agents.json", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [], "severity": "major", "suggested_fix": "Implement automatic creation of default configuration files/directories during CLI startup or when invoking commands that require them."}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
