## cli: doctor --json emits no JSON on stdout when the config file is missing

With no config file present, `openminion doctor --json` exits with code 2 and prints a plain-text error to stderr while stdout stays empty. Config loading fail-fasts before the doctor command's `--json` handling, so --json consumers never receive a structured error payload and cannot parse the failure.

### Reproduce

```bash
openminion doctor --json
```

Reproduced here: **yes** (exit code 2)

### Expected

With --json, JSON is written to stdout (a structured error payload describing the missing config) even when the config file is absent.

### Actual

Exit code 2 with empty stdout; the plain-text message goes to stderr instead: `openminion: config file not found: /data/cortensor-hack5/tmp/repro-gprd99ld/home/.openminion/agents.json`

<details><summary>Output (tail)</summary>

```text
openminion: config file not found: /data/cortensor-hack5/tmp/repro-gprd99ld/home/.openminion/agents.json
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: Same symptom: doctor --json emits non-JSON output when the config is missing.
- #882 https://github.com/openminion/openminion/issues/882: Only related: doctor --json pollutes output with bootstrap/alembic logs on stderr, but not this missing-config, empty-stdout failure.

### Severity

major

### Suggested fix

In the CLI startup path, make the missing-config fail-fast aware of --json: route the config-not-found error through the doctor command's JSON formatter so a structured error payload is emitted on stdout, instead of config loading printing plain text to stderr and exiting 2 before the JSON handling runs.

<!-- repro-scribe trace: {"seconds": 723.1, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion doctor --json --"}}, {"tool": "reproduce", "args": {"command": "openminion doctor --json"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "doctor json config not found"}}, {"tool": "find_existing_issues", "args": {"query": "agents.json missing config"}}, {"tool": "find_existing_issues", "args": {"query": "doctor --json stdout error"}}, {"tool": "find_related_prs", "args": {"query": "doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088\nRELATED #882"}}, {"tool": "find_existing_issues", "args": {"query": "openminion doctor json config file not found"}}, {"tool": "find_related_prs", "args": {"query": "openminion doctor json config missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1088\nRELATED #882\nNONE"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "DUP", "882": "RELATED"}, {"1088": "DUP", "882": "RELATED"}], "consensus": {"882": "RELATED", "1088": "DUP"}, "handoff_used": false, "signature": "49f5fa54761491ff", "stream_events": 32, "writer_retries": [], "model_skipped": ["capture_environment"], "step_failures": [], "session_id": "repro-scribe-writer-20261218T123949-1", "report": {"title": "cli: doctor --json emits no JSON on stdout when the config file is missing", "summary": "With no config file present, `openminion doctor --json` exits with code 2 and prints a plain-text error to stderr while stdout stays empty. Config loading fail-fasts before the doctor command's `--json` handling, so --json consumers never receive a structured error payload and cannot parse the failure.", "reproduction_command": "openminion doctor --json", "reproduced": true, "exit_code": 2, "expected": "With --json, JSON is written to stdout (a structured error payload describing the missing config) even when the config file is absent.", "actual": "Exit code 2 with empty stdout; the plain-text message goes to stderr instead: `openminion: config file not found: /data/cortensor-hack5/tmp/repro-gprd99ld/home/.openminion/agents.json`", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "Same symptom: doctor --json emits non-JSON output when the config is missing."}, {"number": 882, "url": "https://github.com/openminion/openminion/issues/882", "why": "Only related: doctor --json pollutes output with bootstrap/alembic logs on stderr, but not this missing-config, empty-stdout failure."}], "severity": "major", "suggested_fix": "In the CLI startup path, make the missing-config fail-fast aware of --json: route the config-not-found error through the doctor command's JSON formatter so a structured error payload is emitted on stdout, instead of config loading printing plain text to stderr and exiting 2 before the JSON handling runs."}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
