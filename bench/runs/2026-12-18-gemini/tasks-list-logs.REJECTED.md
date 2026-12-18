## CLI: `tasks list` emits INFO bootstrap logs to stderr

Running `tasks list` in the CLI causes the tool to print 67 lines of INFO bootstrap logs (tool registration) to stderr before displaying the actual task list output.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The `tasks list` command should only output the list of tasks without cluttering stderr with bootstrap/registration logs.

### Actual

FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer

<details><summary>Output (tail)</summary>

```text
tasks list: exit 0; stdout 5 lines; stderr 67 INFO log lines
  2026-12-18 15:31:39,123 INFO openminion.modules.tool.bootstrap: File: registered via REGISTRAR (openminion.tools.file)
  2026-12-18 15:31:39,132 INFO openminion.modules.tool.bootstrap: Code: registered via REGISTRAR (openminion.tools.code)
FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer
```

</details>

### Environment

python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- #882 https://github.com/openminion/openminion/issues/882: Reports similar behavior where CLI commands (`doctor --json`) emit INFO bootstrap and alembic logs to stderr.

### Severity

minor

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 290.1, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "tasks list bootstrap logs"}}, {"tool": "find_related_prs", "args": {"query": "bootstrap INFO logs tasks list"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "tasks list info logs"}}, {"tool": "find_related_prs", "args": {"query": "cli bootstrap logs"}}], "checks": ["duplicate #882 was not confirmed by the duplicate hunter"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": false, "signature": null, "stream_events": 20, "writer_retries": [], "model_skipped": ["capture_environment"], "step_failures": ["investigator: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo", "dup_hunter_2: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo"], "session_id": "repro-scribe-writer-20261218T100024-1", "report": {"title": "CLI: `tasks list` emits INFO bootstrap logs to stderr", "summary": "Running `tasks list` in the CLI causes the tool to print 67 lines of INFO bootstrap logs (tool registration) to stderr before displaying the actual task list output.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/list_info_logs.py", "reproduced": true, "exit_code": 1, "expected": "The `tasks list` command should only output the list of tasks without cluttering stderr with bootstrap/registration logs.", "actual": "FAIL: every plain `tasks list` prints 67 INFO bootstrap log lines (tool registration) before the answer", "environment": "python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [{"number": 882, "url": "https://github.com/openminion/openminion/issues/882", "why": "Reports similar behavior where CLI commands (`doctor --json`) emit INFO bootstrap and alembic logs to stderr."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
