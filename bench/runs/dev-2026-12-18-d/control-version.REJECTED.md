## cli: openminion version --json fails or requires more details

The user reported that openminion version --json fails, but reproduction showed it exited with 0 and successfully returned JSON.

### Reproduce

```bash
openminion version --json
```

Reproduced here: **no** (exit code 0)

### Expected

JSON version output

### Actual

{
  "package": "openminion",
  "version": "0.1.27"
}

<details><summary>Output (tail)</summary>

```text
{
  "package": "openminion",
  "version": "0.1.27"
}
```

</details>

### Environment

openminion 0.1.27

### Possible duplicates

- none found

### Severity

minor

### Suggested fix

unknown

### Questions for the reporter (did not reproduce)

```json
{
"task_update": {
"expected_revision": 0,
"objective": "Write 3 short questions for the reporter (version, config, exact output) that would let a maintainer reproduce it.",
"operation": "start",
"user_quote": "The reproduction command `openminion version --json` exited with exit code 0 and successfully printed the version JSON. Please clarify what failure or error you encountered, or provide additional reproduction steps."
}
}
```[
"1. What version of openminion and its dependencies were installed when you encountered the issue?",
"2. Could you share the relevant configuration file or environment setup used during reproduction?",
"3. What is the exact output or stack trace (if any) produced when the failure occurs?"
]

<!-- repro-scribe trace: {"seconds": 113.1, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion version --json"}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "call_18016921964512181873"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version json"}}, {"tool": "find_existing_issues", "args": {"query": "version json failure"}}, {"tool": "find_related_prs", "args": {"query": "version json"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version --json fail"}}, {"tool": "find_related_prs", "args": {"query": "version --json fails"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["environment was never captured, so the report's environment line is the model's guess"], "hunter_verdicts": [{}, {}], "consensus": {}, "handoff_used": true, "signature": null, "stream_events": 35, "writer_retries": [], "session_id": "repro-scribe-writer-20261218T092546-1", "report": {"title": "cli: openminion version --json fails or requires more details", "summary": "The user reported that openminion version --json fails, but reproduction showed it exited with 0 and successfully returned JSON.", "reproduction_command": "openminion version --json", "reproduced": false, "exit_code": 0, "expected": "JSON version output", "actual": "{\n  \"package\": \"openminion\",\n  \"version\": \"0.1.27\"\n}", "environment": "openminion 0.1.27", "possible_duplicates": [], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
