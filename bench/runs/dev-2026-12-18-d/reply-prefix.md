## Agent.run output prefixed with agent label

The `Agent.run(...).text` result includes an 'openminion: ' prefix, which interferes with automated parsing of the model's actual reply.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py
```

Reproduced here: **yes** (exit code 1)

### Expected

Model reply without agent label

### Actual

FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break

<details><summary>Output (tail)</summary>

```text
result.text = 'openminion: ok'
FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break
```

</details>

### Environment

Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64

### Possible duplicates

- #1022 https://github.com/openminion/openminion/issues/1022: Identical issue describing JSON parsing failures due to the prefix.
- #567 https://github.com/openminion/openminion/issues/567: Related issue where the console channel fails because of the prefix.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 108.2, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "openminion reply prefix"}}, {"tool": "find_existing_issues", "args": {"query": "reply prefix test case reply_prefix.py"}}, {"tool": "find_related_prs", "args": {"query": "reply prefix openminion"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1022\nRELATED #567"}}, {"tool": "find_existing_issues", "args": {"query": "agent label reply prefix"}}, {"tool": "find_related_prs", "args": {"query": "agent label prefix"}}, {"tool": "record_verdict", "args": {"lines": "DUP #567"}}], "checks": ["ok"], "hunter_verdicts": [{"1022": "DUP", "567": "RELATED"}, {"567": "DUP"}], "consensus": {"567": "RELATED", "1022": "RELATED"}, "handoff_used": false, "signature": null, "stream_events": 32, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T091257-1", "report": {"title": "Agent.run output prefixed with agent label", "summary": "The `Agent.run(...).text` result includes an 'openminion: ' prefix, which interferes with automated parsing of the model's actual reply.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py", "reproduced": true, "exit_code": 1, "expected": "Model reply without agent label", "actual": "FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break", "environment": "Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64", "possible_duplicates": [{"number": 1022, "url": "https://github.com/openminion/openminion/issues/1022", "why": "Identical issue describing JSON parsing failures due to the prefix."}, {"number": 567, "url": "https://github.com/openminion/openminion/issues/567", "why": "Related issue where the console channel fails because of the prefix."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
