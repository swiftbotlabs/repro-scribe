## cli: read-only `status` command spawns an OpenMinion daemon that outlives the command

Running the read-only status command (via the reproduction script status_tools_daemon.py) completes successfully — "status tools: exit 0; status tools: ok=True source=daemon total=106 available=106 blocked=0 disabled=0" — but it starts a background OpenMinion daemon (`python3.11 -m openminion.daemon serve --config .../home/.openminion/agents.json --host 1`, pid 1013566) that is still running after the command exits, leaking one background process from a command that should be read-only.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py
```

Reproduced here: **yes** (exit code 1)

### Expected

A read-only status command should obtain its status (from an already-running daemon or in-process) and exit without leaving any background daemon process running.

### Actual

The status call itself succeeded (exit 0, "ok=True source=daemon total=106 available=106 blocked=0 disabled=0"), but the harness observed "still running after the command exited: pid 1013566: /data/cortensor-hack5/.venv127/bin/python3.11 -m openminion.daemon serve --config /data/cortensor-hack5/tmp/repro-g7k6r2q0/home/.openminion/agents.json --host 1" and reported "FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it" (left_running_after_exit=1).

<details><summary>Output (tail)</summary>

```text
status tools: exit 0; status tools: ok=True source=daemon total=106 available=106 blocked=0 disabled=0
still running after the command exited: pid 1013566: /data/cortensor-hack5/.venv127/bin/python3.11 -m openminion.daemon serve --config /data/cortensor-hack5/tmp/repro-g7k6r2q0/home/.openminion/agents.json --host 1
FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #591 https://github.com/openminion/openminion/issues/591: Only related: the same `status` command is reported there for resolving a different config file than other commands, pointing at divergent handling in this command's path, but it does not report a leaked daemon.
- #603 https://github.com/openminion/openminion/issues/603: Only related: it covers cli/daemon routing side effects after a daemon-routed turn, not a daemon outliving a read-only status command.
- #1255 https://github.com/openminion/openminion/issues/1255: Only related: it concerns runtime.process_mode config deciding whether commands run as daemon or in-process, which governs how the status command routes, but it does not report the outliving daemon process.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 1497.7, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "read-only status daemon"}}, {"tool": "find_existing_issues", "args": {"query": "daemon outlives status command"}}, {"tool": "find_existing_issues", "args": {"query": "background process leak status"}}, {"tool": "find_related_prs", "args": {"query": "status command daemon background"}}, {"tool": "find_existing_issues", "args": {"query": "status command spawns daemon"}}, {"tool": "find_existing_issues", "args": {"query": "read-only command starts process"}}, {"tool": "find_existing_issues", "args": {"query": "status leaves daemon running"}}, {"tool": "find_existing_issues", "args": {"query": "background process not cleaned up"}}, {"tool": "find_related_prs", "args": {"query": "status command background daemon leak"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "read-only status command background daemon"}}, {"tool": "find_existing_issues", "args": {"query": "read-only status command background daemon"}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon background process"}}, {"tool": "find_existing_issues", "args": {"query": "read-only status command background daemon"}}, {"tool": "find_existing_issues", "args": {"query": "status command daemon background process"}}, {"tool": "find_existing_issues", "args": {"query": "status leaves daemon running"}}, {"tool": "find_related_prs", "args": {"query": "status command daemon background process"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #591 - cli: `status` and `service` resolve a different config file than every other command (could cause status to run in daemon mode)\nRELATED #1255 - config: an unknown runtime.process_mode silently runs as daemon (in_process included)\nRELATED #603 - cli/daemon: in-process runs fail with a session-ownership ValueError after any daemon-routed turn\nNONE - no exact duplicate for \"read-only status command leaves background daemon running\""}}], "checks": ["ok"], "hunter_verdicts": [{}, {"591": "RELATED", "1255": "RELATED", "603": "RELATED"}], "consensus": {"591": "RELATED", "603": "RELATED", "1255": "RELATED"}, "handoff_used": false, "signature": null, "stream_events": 40, "writer_retries": [], "model_skipped": [], "step_failures": ["dup_hunter_2 try 1/3: ProviderError: RATE_LIMITED: The configured model provider could not continue this turn because it reported a quota, billing, or rate-limit block (openai rate limited: HTTP 42", "dup_hunter_2 try 2/3: ProviderError: RATE_LIMITED: The configured model provider could not continue this turn because it reported a quota, billing, or rate-limit block (openai rate limited: HTTP 42"], "session_id": "repro-scribe-writer-20261218T141409-1", "report": {"title": "cli: read-only `status` command spawns an OpenMinion daemon that outlives the command", "summary": "Running the read-only status command (via the reproduction script status_tools_daemon.py) completes successfully \u2014 \"status tools: exit 0; status tools: ok=True source=daemon total=106 available=106 blocked=0 disabled=0\" \u2014 but it starts a background OpenMinion daemon (`python3.11 -m openminion.daemon serve --config .../home/.openminion/agents.json --host 1`, pid 1013566) that is still running after the command exits, leaking one background process from a command that should be read-only.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/status_tools_daemon.py", "reproduced": true, "exit_code": 1, "expected": "A read-only status command should obtain its status (from an already-running daemon or in-process) and exit without leaving any background daemon process running.", "actual": "The status call itself succeeded (exit 0, \"ok=True source=daemon total=106 available=106 blocked=0 disabled=0\"), but the harness observed \"still running after the command exited: pid 1013566: /data/cortensor-hack5/.venv127/bin/python3.11 -m openminion.daemon serve --config /data/cortensor-hack5/tmp/repro-g7k6r2q0/home/.openminion/agents.json --host 1\" and reported \"FAIL: a read-only status command started 1 background process(es) (an OpenMinion daemon) that outlive it\" (left_running_after_exit=1).", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 591, "url": "https://github.com/openminion/openminion/issues/591", "why": "Only related: the same `status` command is reported there for resolving a different config file than other commands, pointing at divergent handling in this command's path, but it does not report a leaked daemon."}, {"number": 603, "url": "https://github.com/openminion/openminion/issues/603", "why": "Only related: it covers cli/daemon routing side effects after a daemon-routed turn, not a daemon outliving a read-only status command."}, {"number": 1255, "url": "https://github.com/openminion/openminion/issues/1255", "why": "Only related: it concerns runtime.process_mode config deciding whether commands run as daemon or in-process, which governs how the status command routes, but it does not report the outliving daemon process."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
