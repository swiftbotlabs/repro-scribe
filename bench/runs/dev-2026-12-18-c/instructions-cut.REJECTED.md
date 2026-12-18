## Agent instructions truncated silently

Long instruction strings passed to Agent(instructions=...) are silently truncated before reaching the model, causing later rules to be missing without any warning to the caller.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py
```

Reproduced here: **yes** (exit code 1)

### Expected

All 40 rules provided in the instruction string should reach the model.

### Actual

FAIL: rules 17-40 never reached the model and the caller got no warning

<details><summary>Output (tail)</summary>

```text
instructions: 2159 chars, 40 rules; last rule present in any model request: 16
FAIL: rules 17-40 never reached the model and the caller got no warning
```

</details>

### Environment

openminion environment at /data/cortensor-hack5/tmp/gwhome5

### Possible duplicates

- #811 https://github.com/openminion/openminion/issues/811: Identical symptom where instructions are truncated silently and later rules are lost.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 105.3, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py"}}, {"tool": "find_existing_issues", "args": {"query": "instructions cut rules model"}}, {"tool": "find_existing_issues", "args": {"query": "instructions cut rules truncation"}}, {"tool": "find_related_prs", "args": {"query": "instructions cut rules truncation"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811"}}, {"tool": "find_existing_issues", "args": {"query": "instructions cut rules missing"}}, {"tool": "find_related_prs", "args": {"query": "instructions truncation rules missing"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811"}}], "checks": ["environment was never captured, so the report's environment line is the model's guess"], "hunter_verdicts": [{"811": "DUP"}, {"811": "DUP"}], "consensus": {"811": "DUP"}, "handoff_used": false, "signature": null, "stream_events": 25, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T085751-1", "report": {"title": "Agent instructions truncated silently", "summary": "Long instruction strings passed to Agent(instructions=...) are silently truncated before reaching the model, causing later rules to be missing without any warning to the caller.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py", "reproduced": true, "exit_code": 1, "expected": "All 40 rules provided in the instruction string should reach the model.", "actual": "FAIL: rules 17-40 never reached the model and the caller got no warning", "environment": "openminion environment at /data/cortensor-hack5/tmp/gwhome5", "possible_duplicates": [{"number": 811, "url": "https://github.com/openminion/openminion/issues/811", "why": "Identical symptom where instructions are truncated silently and later rules are lost."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
