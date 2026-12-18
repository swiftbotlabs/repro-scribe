## Agent.run output prefixed with 'openminion: ' breaks downstream parsing

The `result.text` property from `Agent.run()` includes an 'openminion: ' prefix, which causes failures in callers that expect clean, machine-parseable output (such as JSON).

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The agent's reply should be the raw content without the 'openminion: ' label.

### Actual

result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break

<details><summary>Output (tail)</summary>

```text
result.text = 'openminion: ok'
FAIL: result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break
```

</details>

### Environment

python 3.11.18, openminion 0.1.27

### Possible duplicates

- #1022 https://github.com/openminion/openminion/issues/1022: This issue explicitly identifies that the 'openminion: ' prefix breaks JSON parsing.
- #567 https://github.com/openminion/openminion/issues/567: This issue reports that the same prefix causes failures in the console channel.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 314.6, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "agent label reply prefix"}}, {"tool": "find_related_prs", "args": {"query": "Agent.run prefix openminion"}}, {"tool": "record_verdict", "args": {"lines": "DUP #567"}}, {"tool": "find_existing_issues", "args": {"query": "reply_prefix.py openminion ok"}}, {"tool": "find_existing_issues", "args": {"query": "result.text starts with the agent label"}}, {"tool": "find_related_prs", "args": {"query": "agent label prefix result text"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1022\nRELATED #567"}}], "checks": ["ok"], "hunter_verdicts": [{"567": "DUP"}, {"1022": "DUP", "567": "RELATED"}], "consensus": {"567": "RELATED", "1022": "RELATED"}, "handoff_used": false, "signature": null, "stream_events": 27, "writer_retries": ["ProviderError: EMPTY_PROVIDER_RESPONSE: Provider returned no usable entry response after configured retries"], "model_skipped": [], "step_failures": ["investigator: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo"], "session_id": "repro-scribe-writer-20261218T093941-2", "report": {"title": "Agent.run output prefixed with 'openminion: ' breaks downstream parsing", "summary": "The `result.text` property from `Agent.run()` includes an 'openminion: ' prefix, which causes failures in callers that expect clean, machine-parseable output (such as JSON).", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/reply_prefix.py", "reproduced": true, "exit_code": 1, "expected": "The agent's reply should be the raw content without the 'openminion: ' label.", "actual": "result.text starts with the agent label 'openminion: ', so callers that parse the reply (JSON, exact match) break", "environment": "python 3.11.18, openminion 0.1.27", "possible_duplicates": [{"number": 1022, "url": "https://github.com/openminion/openminion/issues/1022", "why": "This issue explicitly identifies that the 'openminion: ' prefix breaks JSON parsing."}, {"number": 567, "url": "https://github.com/openminion/openminion/issues/567", "why": "This issue reports that the same prefix causes failures in the console channel."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
