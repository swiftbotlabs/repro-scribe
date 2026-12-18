## cli: openminion doctor --json exits with error when config file is missing instead of JSON output

When running `openminion doctor --json` with a missing configuration file, the CLI exits with code 2 and prints an error message on stderr instead of returning JSON.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

JSON output on stdout even when the configuration file is missing

### Actual

openminion: config file not found: /data/cortensor-hack5/tmp/repro-jx82mwtv/home/.openminion/agents.json

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-jx82mwtv/home/.openminion/agents.json
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- #976 https://github.com/openminion/openminion/issues/976: Related issue regarding agents.json configuration file path and setup behavior.

### Severity

minor

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 256.7, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "config file not found openminion agents json"}}, {"tool": "find_related_prs", "args": {"query": "config file not found agents.json"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "openminion config file not found agents.json"}}, {"tool": "find_related_prs", "args": {"query": "openminion config file not found agents.json"}}, {"tool": "record_verdict", "args": {"lines": "DUP #976"}}], "checks": ["ok"], "hunter_verdicts": [{}, {"976": "DUP"}], "consensus": {"976": "RELATED"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "session_id": "repro-scribe-writer", "report": {"title": "cli: openminion doctor --json exits with error when config file is missing instead of JSON output", "summary": "When running `openminion doctor --json` with a missing configuration file, the CLI exits with code 2 and prints an error message on stderr instead of returning JSON.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "JSON output on stdout even when the configuration file is missing", "actual": "openminion: config file not found: /data/cortensor-hack5/tmp/repro-jx82mwtv/home/.openminion/agents.json", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [{"number": 976, "url": "https://github.com/openminion/openminion/issues/976", "why": "Related issue regarding agents.json configuration file path and setup behavior."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/try1/ledger.jsonl"} -->
