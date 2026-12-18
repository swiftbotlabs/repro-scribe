## cli: sessions list fails on fresh install due to missing agents.json

The `openminion sessions list` command crashes with a startup error on a fresh install because it expects a configuration file (`agents.json`) to exist rather than gracefully initializing or returning an empty state.

### Reproduce

```bash
openminion sessions list
```

Reproduced here: **yes** (exit code 1)

### Expected

The command should return an empty list or provide a clear initialization prompt, exiting with code 0.

### Actual

openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-2viji6rz/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion sessions: startup error — config file not found: /data/cortensor-hack5/tmp/repro-2viji6rz/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1103 https://github.com/openminion/openminion/issues/1103: Related failure on fresh config initialization.
- #976 https://github.com/openminion/openminion/issues/976: Related to issues locating/creating the .openminion/agents.json file.
- #874 https://github.com/openminion/openminion/issues/874: Related configuration file management error.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 95.0, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion sessions list"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list error"}}, {"tool": "find_existing_issues", "args": {"query": "agents.json file not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion sessions config error"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #1103\nRELATED #976\nRELATED #874"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list config"}}, {"tool": "find_existing_issues", "args": {"query": "agents.json not found"}}, {"tool": "find_related_prs", "args": {"query": "sessions list config error"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{"1103": "RELATED", "976": "RELATED", "874": "RELATED"}, {}], "consensus": {"874": "RELATED", "976": "RELATED", "1103": "RELATED"}, "handoff_used": false, "signature": "fb6e690c165b5107", "stream_events": 32, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T085119-1", "report": {"title": "cli: sessions list fails on fresh install due to missing agents.json", "summary": "The `openminion sessions list` command crashes with a startup error on a fresh install because it expects a configuration file (`agents.json`) to exist rather than gracefully initializing or returning an empty state.", "reproduction_command": "openminion sessions list", "reproduced": true, "exit_code": 1, "expected": "The command should return an empty list or provide a clear initialization prompt, exiting with code 0.", "actual": "openminion sessions: startup error \u2014 config file not found: /data/cortensor-hack5/tmp/repro-2viji6rz/home/.openminion/agents.json", "environment": "Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1103, "url": "https://github.com/openminion/openminion/issues/1103", "why": "Related failure on fresh config initialization."}, {"number": 976, "url": "https://github.com/openminion/openminion/issues/976", "why": "Related to issues locating/creating the .openminion/agents.json file."}, {"number": 874, "url": "https://github.com/openminion/openminion/issues/874", "why": "Related configuration file management error."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
