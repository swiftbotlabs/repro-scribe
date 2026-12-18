## Agent.run text property includes agent label prefix

Agent.run(...).text returns the model reply prefixed with the agent label (e.g. 'openminion: '), which breaks JSON parsing and exact match checks.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py
```

Reproduced here: **yes** (exit code 1)

### Expected

result.text should contain only the model's clean reply without the agent label prefix.

### Actual

FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break

<details><summary>Output (tail)</summary>

```text
result.text = 'openminion: ok'
FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break
```

</details>

### Environment

Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27

### Possible duplicates

- #1022 https://github.com/openminion/openminion/issues/1022: result.text is prefixed with "openminion: ", which breaks JSON parsing of answers
- #567 https://github.com/openminion/openminion/issues/567: Agent.run(output_type=...) fails on the console channel because of the 'openminion: ' prefix

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 125.2, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_16818318729569379281"}}, {"tool": "find_existing_issues", "args": {"query": "reply prefix openminion"}}, {"tool": "find_existing_issues", "args": {"query": "result.text openminion reply prefix"}}, {"tool": "find_related_prs", "args": {"query": "reply prefix openminion"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1022"}}, {"tool": "find_existing_issues", "args": {"query": "agent label reply prefix"}}, {"tool": "find_related_prs", "args": {"query": "Agent.run output prefix"}}, {"tool": "record_verdict", "args": {"lines": "DUP #567"}}], "checks": ["ok"], "hunter_verdicts": [{"1022": "DUP"}, {"567": "DUP"}], "consensus": {"567": "RELATED", "1022": "RELATED"}, "handoff_used": true, "signature": null, "stream_events": 42, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T085526-1", "report": {"title": "Agent.run text property includes agent label prefix", "summary": "Agent.run(...).text returns the model reply prefixed with the agent label (e.g. 'openminion: '), which breaks JSON parsing and exact match checks.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py", "reproduced": true, "exit_code": 1, "expected": "result.text should contain only the model's clean reply without the agent label prefix.", "actual": "FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break", "environment": "Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43, openminion 0.1.27", "possible_duplicates": [{"number": 1022, "url": "https://github.com/openminion/openminion/issues/1022", "why": "result.text is prefixed with \"openminion: \", which breaks JSON parsing of answers"}, {"number": 567, "url": "https://github.com/openminion/openminion/issues/567", "why": "Agent.run(output_type=...) fails on the console channel because of the 'openminion: ' prefix"}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
