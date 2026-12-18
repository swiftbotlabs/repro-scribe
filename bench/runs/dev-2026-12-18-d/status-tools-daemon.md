## cli: read-only status command leaves background OpenMinion daemon running

A read-only status command implicitly spawns a background OpenMinion daemon to query status or availability, but fails to clean it up upon exit, leaving the daemon process running.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The status command exits cleanly without leaving any background daemon processes running.

### Actual

FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it

<details><summary>Output (tail)</summary>

```text
status tools: exit 0; status tools: ok=True source=daemon total=106 available=106 blocked=0 disabled=0
still running after the command exited: pid 33013: /data/cortensor-hack5/.venv127/bin/python3.11 -m openminion.daemon serve --config /data/cortensor-hack5/tmp/repro-fp0a6f60/home/.openminion/agents.json --host 1
FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- none found

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 125.7, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_7373852053843301308"}}, {"tool": "find_existing_issues", "args": {"query": "read-only status command background daemon"}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon background"}}, {"tool": "find_related_prs", "args": {"query": "status command daemon"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon outlive"}}, {"tool": "find_existing_issues", "args": {"query": "read-only status command leaves daemon"}}, {"tool": "find_related_prs", "args": {"query": "daemon background process status command"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": true, "signature": null, "stream_events": 39, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T091930-1", "report": {"title": "cli: read-only status command leaves background OpenMinion daemon running", "summary": "A read-only status command implicitly spawns a background OpenMinion daemon to query status or availability, but fails to clean it up upon exit, leaving the daemon process running.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py", "reproduced": true, "exit_code": 1, "expected": "The status command exits cleanly without leaving any background daemon processes running.", "actual": "FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
