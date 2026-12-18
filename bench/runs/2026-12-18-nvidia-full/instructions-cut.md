## prompts: Agent(instructions=...) silently truncated; rules 17-40 never reach the model

With openminion 0.1.27, a 2159-char Agent(instructions=...) containing 40 numbered rules is silently cut during prompt assembly: only rules 1-16 appear in any model request, rules 17-40 are dropped, and the caller receives no warning or error. Per the reporter, all of Agent(instructions=...) should reach the model, or the caller should be told. Hunter-confirmed duplicate of #811; #1184 is related.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py
```

Reproduced here: **yes** (exit code 1)

### Expected

All of Agent(instructions=...) should reach the model, or the caller should be told.

### Actual

The repro failed (exit code 1) with: "instructions: 2159 chars, 40 rules; last rule present in any model request: 16" followed by "FAIL: rules 17-40 never reached the model and the caller got no warning".

<details><summary>Output (tail)</summary>

```text
instructions: 2159 chars, 40 rules; last rule present in any model request: 16
FAIL: rules 17-40 never reached the model and the caller got no warning
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #811 https://github.com/openminion/openminion/issues/811: Same symptom: Agent(instructions=...) longer than ~860 characters is truncated silently and later rules never reach the model (hunter-confirmed DUP).
- #1184 https://github.com/openminion/openminion/issues/1184: Only related: a selected skill is also cut to ~120 tokens before reaching the model, but via the skill path rather than Agent(instructions=...) (hunter-confirmed RELATED).

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 628.5, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "instructions cut never reached model"}}, {"tool": "find_existing_issues", "args": {"query": "Agent instructions truncated silently"}}, {"tool": "find_existing_issues", "args": {"query": "rules truncated no warning caller"}}, {"tool": "find_related_prs", "args": {"query": "instructions truncation warning"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811\nRELATED #1184"}}, {"tool": "find_existing_issues", "args": {"query": "instructions cut rules model warning"}}, {"tool": "find_existing_issues", "args": {"query": "instructions_cut.py rules truncated silently"}}, {"tool": "find_related_prs", "args": {"query": "instructions truncated silently rules model"}}, {"tool": "record_verdict", "args": {"lines": "DUP #811\nRELATED #1184\nNONE"}}], "checks": ["ok"], "hunter_verdicts": [{"811": "DUP", "1184": "RELATED"}, {"811": "DUP", "1184": "RELATED"}], "consensus": {"811": "DUP", "1184": "RELATED"}, "handoff_used": false, "signature": null, "stream_events": 32, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T134422-1", "report": {"title": "prompts: Agent(instructions=...) silently truncated; rules 17-40 never reach the model", "summary": "With openminion 0.1.27, a 2159-char Agent(instructions=...) containing 40 numbered rules is silently cut during prompt assembly: only rules 1-16 appear in any model request, rules 17-40 are dropped, and the caller receives no warning or error. Per the reporter, all of Agent(instructions=...) should reach the model, or the caller should be told. Hunter-confirmed duplicate of #811; #1184 is related.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/instructions_cut.py", "reproduced": true, "exit_code": 1, "expected": "All of Agent(instructions=...) should reach the model, or the caller should be told.", "actual": "The repro failed (exit code 1) with: \"instructions: 2159 chars, 40 rules; last rule present in any model request: 16\" followed by \"FAIL: rules 17-40 never reached the model and the caller got no warning\".", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 811, "url": "https://github.com/openminion/openminion/issues/811", "why": "Same symptom: Agent(instructions=...) longer than ~860 characters is truncated silently and later rules never reach the model (hunter-confirmed DUP)."}, {"number": 1184, "url": "https://github.com/openminion/openminion/issues/1184", "why": "Only related: a selected skill is also cut to ~120 tokens before reaching the model, but via the skill path rather than Agent(instructions=...) (hunter-confirmed RELATED)."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
