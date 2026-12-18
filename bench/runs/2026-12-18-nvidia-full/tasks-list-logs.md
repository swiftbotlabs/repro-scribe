## cli: plain `tasks list` prints 67 INFO bootstrap log lines before the list

Running a plain `tasks list` command floods stderr with 67 INFO-level bootstrap log lines from tool registration (e.g., "File: registered via REGISTRAR") before the actual list output. The list itself is produced on stdout (5 lines, exit 0), but the unconditional INFO logging in openminion.modules.tool.bootstrap is not suppressed for plain list commands, so the command output is buried in bootstrap noise. Related to #882 (doctor --json emitting INFO bootstrap logs to stderr), which is the same root cause surfacing in another CLI path.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py
```

Reproduced here: **yes** (exit code 1)

### Expected

A plain `tasks list` prints only the task list, with no INFO bootstrap log lines before the answer.

### Actual

The run failed the expected-output check. Decisive output: "tasks list: exit 0; stdout 5 lines; stderr 67 INFO log lines" followed by "FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer", with lines such as "2026-12-18 20:11:40,649 INFO openminion.modules.tool.bootstrap: File: registered via REGISTRAR (openminion.tools.file)".

<details><summary>Output (tail)</summary>

```text
tasks list: exit 0; stdout 5 lines; stderr 67 INFO log lines
  2026-12-18 20:11:40,649 INFO openminion.modules.tool.bootstrap: File: registered via REGISTRAR (openminion.tools.file)
  2026-12-18 20:11:40,658 INFO openminion.modules.tool.bootstrap: Code: registered via REGISTRAR (openminion.tools.code)
FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #882 https://github.com/openminion/openminion/issues/882: Related, not the same command: doctor --json emits the same INFO bootstrap logs to stderr instead of clean output.
- #1088 https://github.com/openminion/openminion/issues/1088: Related: doctor --json emits non-JSON output for the same class of bootstrap-log contamination, but via a different CLI path.

### Severity

minor

### Suggested fix

In openminion.modules.tool.bootstrap, the per-tool registration messages (e.g., "File: registered via REGISTRAR") are logged at INFO unconditionally at startup; demote them to DEBUG or gate them behind a verbose/debug flag so plain CLI list commands only print the list. Same fix area as #882 (suppress INFO bootstrap logs on the CLI path).

<!-- repro-scribe trace: {"seconds": 3725.6, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "tasks list INFO log lines"}}, {"tool": "find_existing_issues", "args": {"query": "bootstrap log lines tool registration"}}, {"tool": "find_existing_issues", "args": {"query": "CLI output log noise INFO stderr"}}, {"tool": "find_related_prs", "args": {"query": "suppress INFO bootstrap logs CLI"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #882\nRELATED #1088"}}, {"tool": "find_existing_issues", "args": {"query": "tasks list INFO bootstrap log lines"}}, {"tool": "find_existing_issues", "args": {"query": "tool registration INFO bootstrap logs"}}, {"tool": "find_existing_issues", "args": {"query": "excessive INFO logging tasks list"}}, {"tool": "find_related_prs", "args": {"query": "tasks list INFO bootstrap logging"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #882\nNONE"}}, {"tool": "find_existing_issues", "args": {"query": "tasks list INFO bootstrap log lines"}}, {"tool": "find_existing_issues", "args": {"query": "bootstrap log tool registration INFO"}}, {"tool": "find_existing_issues", "args": {"query": "tasks list excessive logging"}}, {"tool": "find_related_prs", "args": {"query": "tasks list bootstrap log INFO"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #882\nNONE"}}], "checks": ["ok"], "hunter_verdicts": [{"882": "RELATED", "1088": "RELATED"}, {"882": "RELATED"}], "consensus": {"882": "RELATED", "1088": "RELATED"}, "handoff_used": false, "signature": null, "stream_events": 32, "writer_retries": ["I could not safely update the task conditions. Please restate the current task and its required conditions."], "model_skipped": [], "step_failures": ["dup_hunter_2 try 1/3: ProviderError: TIMEOUT: The configured model provider timed out before it could return a decision (openai timeout: TimeoutError: The read operation timed out). Please retry.", "dup_hunter_2 try 2/3: TurnTimeoutError: Turn execution timed out after 900.00 seconds."], "session_id": "repro-scribe-writer-20261218T144045-2", "report": {"title": "cli: plain `tasks list` prints 67 INFO bootstrap log lines before the list", "summary": "Running a plain `tasks list` command floods stderr with 67 INFO-level bootstrap log lines from tool registration (e.g., \"File: registered via REGISTRAR\") before the actual list output. The list itself is produced on stdout (5 lines, exit 0), but the unconditional INFO logging in openminion.modules.tool.bootstrap is not suppressed for plain list commands, so the command output is buried in bootstrap noise. Related to #882 (doctor --json emitting INFO bootstrap logs to stderr), which is the same root cause surfacing in another CLI path.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py", "reproduced": true, "exit_code": 1, "expected": "A plain `tasks list` prints only the task list, with no INFO bootstrap log lines before the answer.", "actual": "The run failed the expected-output check. Decisive output: \"tasks list: exit 0; stdout 5 lines; stderr 67 INFO log lines\" followed by \"FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer\", with lines such as \"2026-12-18 20:11:40,649 INFO openminion.modules.tool.bootstrap: File: registered via REGISTRAR (openminion.tools.file)\".", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 882, "url": "https://github.com/openminion/openminion/issues/882", "why": "Related, not the same command: doctor --json emits the same INFO bootstrap logs to stderr instead of clean output."}, {"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "Related: doctor --json emits non-JSON output for the same class of bootstrap-log contamination, but via a different CLI path."}], "severity": "minor", "suggested_fix": "In openminion.modules.tool.bootstrap, the per-tool registration messages (e.g., \"File: registered via REGISTRAR\") are logged at INFO unconditionally at startup; demote them to DEBUG or gate them behind a verbose/debug flag so plain CLI list commands only print the list. Same fix area as #882 (suppress INFO bootstrap logs on the CLI path)."}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
