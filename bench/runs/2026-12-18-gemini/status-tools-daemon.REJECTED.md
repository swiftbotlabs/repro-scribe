## cli: status command leaves background daemon process running

A read-only status command unintentionally spawns and leaves behind an OpenMinion daemon process upon completion.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The status command should execute without spawning or leaving any background daemon processes running.

### Actual

FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it

<details><summary>Output (tail)</summary>

```text
status tools: exit 0; status tools: ok=True source=daemon total=106 available=106 blocked=0 disabled=0
still running after the command exited: pid 143824: /data/cortensor-hack5/.venv127/bin/python3.11 -m openminion.daemon serve --config /data/cortensor-hack5/tmp/repro-pr6rl473/home/.openminion/agents.json --host 1
FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1255 https://github.com/openminion/openminion/issues/1255: Related to incorrect runtime process mode causing unexpected daemon behavior.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 279.5, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon background"}}, {"tool": "find_related_prs", "args": {"query": "status daemon background process"}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon"}}, {"tool": "find_related_prs", "args": {"query": "status command daemon"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["environment says something other than openminion 0.1.27 (from capture_environment)", "duplicate #1255 was not confirmed by the duplicate hunter"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": false, "signature": null, "stream_events": 20, "writer_retries": [], "model_skipped": ["capture_environment"], "step_failures": ["investigator: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo", "dup_hunter_1: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo", "dup_hunter_2: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo"], "session_id": "repro-scribe-writer-20261218T095525-1", "report": {"title": "cli: status command leaves background daemon process running", "summary": "A read-only status command unintentionally spawns and leaves behind an OpenMinion daemon process upon completion.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py", "reproduced": true, "exit_code": 1, "expected": "The status command should execute without spawning or leaving any background daemon processes running.", "actual": "FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1255, "url": "https://github.com/openminion/openminion/issues/1255", "why": "Related to incorrect runtime process mode causing unexpected daemon behavior."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
