## Agent instructions silently truncated

When providing long instructions to an Agent, content exceeding approximately 860 characters is silently truncated without warning, causing subsequent rules or instructions to be ignored by the model.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py
```

Reproduced here: **yes** (exit code 1)

### Expected

All instructions (40 rules) should be received by the model.

### Actual

instructions: 2159 chars, 40 rules; last rule present in any model request: 16
FAIL: rules 17-40 never reached the model and the caller got no warning

<details><summary>Output (tail)</summary>

```text
instructions: 2159 chars, 40 rules; last rule present in any model request: 16
FAIL: rules 17-40 never reached the model and the caller got no warning
```

</details>

### Environment

Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64

### Possible duplicates

- #811 https://github.com/openminion/openminion/issues/811: Same symptom: silent truncation of Agent instructions beyond ~860 characters.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 181.0, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_8130724290450390492"}}, {"tool": "find_existing_issues", "args": {"query": "instructions truncated model request"}}, {"tool": "find_existing_issues", "args": {"query": "instructions limit warning missing"}}, {"tool": "find_related_prs", "args": {"query": "instructions truncation fix"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811"}}, {"tool": "find_existing_issues", "args": {"query": "instructions truncation model"}}, {"tool": "find_related_prs", "args": {"query": "Agent instructions truncation fix"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811"}}], "checks": ["ok"], "hunter_verdicts": [{"811": "DUP"}, {"811": "DUP"}], "consensus": {"811": "DUP"}, "handoff_used": false, "signature": null, "stream_events": 29, "writer_retries": ["ProviderError: EMPTY_PROVIDER_RESPONSE: Provider returned no usable entry response after configured retries"], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T094518-2", "report": {"title": "Agent instructions silently truncated", "summary": "When providing long instructions to an Agent, content exceeding approximately 860 characters is silently truncated without warning, causing subsequent rules or instructions to be ignored by the model.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py", "reproduced": true, "exit_code": 1, "expected": "All instructions (40 rules) should be received by the model.", "actual": "instructions: 2159 chars, 40 rules; last rule present in any model request: 16\nFAIL: rules 17-40 never reached the model and the caller got no warning", "environment": "Python 3.11.18, openminion 0.1.27, Linux-7.0.0-48-generic-x86_64", "possible_duplicates": [{"number": 811, "url": "https://github.com/openminion/openminion/issues/811", "why": "Same symptom: silent truncation of Agent instructions beyond ~860 characters."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
