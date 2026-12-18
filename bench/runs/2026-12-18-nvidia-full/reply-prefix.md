## Agent.run reply text is prefixed with the agent label 'openminion: '

Agent.run(...).text returns the model's reply with the agent label prepended ('openminion: ok' instead of 'ok'), so callers that parse the reply (JSON parsing, exact match) break.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py
```

Reproduced here: **yes** (exit code 1)

### Expected

result.text equals the model's reply without any label (e.g., 'ok').

### Actual

The run returns the reply with the agent label attached; the repro prints "result.text = 'openminion: ok'" and then "FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break" (exit code 1).

<details><summary>Output (tail)</summary>

```text
result.text = 'openminion: ok'
FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1022 https://github.com/openminion/openminion/issues/1022: Same symptom: result.text is prefixed with "openminion: ", which breaks JSON parsing of answers (hunter verdict: DUP).
- #567 https://github.com/openminion/openminion/issues/567: Related: the same 'openminion: ' prefix breaks Agent.run(output_type=...) on the console channel, though that issue reports the structured-output failure path (hunter verdict: RELATED).

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 991.3, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "agent label prefix reply"}}, {"tool": "find_existing_issues", "args": {"query": "openminion label text output"}}, {"tool": "find_related_prs", "args": {"query": "agent label reply prefix"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1022\nDUP #567"}}, {"tool": "find_existing_issues", "args": {"query": "agent label openminion reply prefix"}}, {"tool": "find_existing_issues", "args": {"query": "result.text prefixed openminion JSON parsing"}}, {"tool": "find_related_prs", "args": {"query": "openminion prefix result.text JSON parsing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1022\nRELATED #567"}}], "checks": ["ok"], "hunter_verdicts": [{"1022": "DUP", "567": "DUP"}, {"1022": "DUP", "567": "RELATED"}], "consensus": {"567": "RELATED", "1022": "DUP"}, "handoff_used": false, "signature": null, "stream_events": 20, "writer_retries": [], "model_skipped": ["capture_environment"], "step_failures": ["investigator: ProviderError: TIMEOUT: The configured model provider timed out before it could return a decision (openai timeout: TimeoutError: The read operation timed out). Please retry."], "session_id": "repro-scribe-writer-20261218T132636-1", "report": {"title": "Agent.run reply text is prefixed with the agent label 'openminion: '", "summary": "Agent.run(...).text returns the model's reply with the agent label prepended ('openminion: ok' instead of 'ok'), so callers that parse the reply (JSON parsing, exact match) break.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py", "reproduced": true, "exit_code": 1, "expected": "result.text equals the model's reply without any label (e.g., 'ok').", "actual": "The run returns the reply with the agent label attached; the repro prints \"result.text = 'openminion: ok'\" and then \"FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break\" (exit code 1).", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1022, "url": "https://github.com/openminion/openminion/issues/1022", "why": "Same symptom: result.text is prefixed with \"openminion: \", which breaks JSON parsing of answers (hunter verdict: DUP)."}, {"number": 567, "url": "https://github.com/openminion/openminion/issues/567", "why": "Related: the same 'openminion: ' prefix breaks Agent.run(output_type=...) on the console channel, though that issue reports the structured-output failure path (hunter verdict: RELATED)."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
