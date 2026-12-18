## Agent output_type fails to provide schema for structured output

When using `output_type` to enforce a schema, the model is not provided with the definition of the requested field, causing it to generate non-conforming, invalid JSON and triggering an `AgentOutputValidationError`.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The model should be aware of the schema and output valid JSON conforming to it.

### Actual

run raised AgentOutputValidationError: Reply did not validate against Answer: 1 validation error for Answer
  Invalid JSON: expected value at line 1 column 1 [type=json_invalid, input_value='openmini
FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema

<details><summary>Output (tail)</summary>

```text
run raised AgentOutputValidationError: Reply did not validate against Answer: 1 validation error for Answer
  Invalid JSON: expected value at line 1 column 1 [type=json_invalid, input_value='openmini
FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema
```

</details>

### Environment

Python 3.11.18, openminion 0.1.27, pydantic 2.14.4

### Possible duplicates

- #1171 https://github.com/openminion/openminion/issues/1171: Related symptom of AgentOutputValidationError: json_invalid when handling agent output.
- #1170 https://github.com/openminion/openminion/issues/1170: Related issue regarding brain closure and invalid structured output handling.
- #803 https://github.com/openminion/openminion/issues/803: Related issue regarding AgentOutputValidationError when JSON fails schema validation.

### Severity

major

### Suggested fix

unknown

<!-- repro-scribe trace: {"seconds": 123.0, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "invalid JSON expected value"}}, {"tool": "find_related_prs", "args": {"query": "output_type schema json_invalid"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #1171\nRELATED #1170\nRELATED #803"}}, {"tool": "find_existing_issues", "args": {"query": "invalid JSON expected value"}}, {"tool": "find_related_prs", "args": {"query": "output_type schema json invalid"}}, {"tool": "record_verdict", "args": {"lines": "DUP #1171"}}], "checks": ["ok"], "hunter_verdicts": [{"1171": "RELATED", "1170": "RELATED", "803": "RELATED"}, {"1171": "DUP"}], "consensus": {"803": "RELATED", "1170": "RELATED", "1171": "RELATED"}, "handoff_used": false, "signature": "3a11c09e51255566", "stream_events": 27, "writer_retries": [], "model_skipped": [], "step_failures": ["investigator: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo", "dup_hunter_1: ProviderError: PROVIDER_ERROR: The configured model provider failed before it could return a decision (openai response returned an unsupported tool). Please retry or switch mo"], "session_id": "repro-scribe-writer-20261218T095054-1", "report": {"title": "Agent output_type fails to provide schema for structured output", "summary": "When using `output_type` to enforce a schema, the model is not provided with the definition of the requested field, causing it to generate non-conforming, invalid JSON and triggering an `AgentOutputValidationError`.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py", "reproduced": true, "exit_code": 1, "expected": "The model should be aware of the schema and output valid JSON conforming to it.", "actual": "run raised AgentOutputValidationError: Reply did not validate against Answer: 1 validation error for Answer\n  Invalid JSON: expected value at line 1 column 1 [type=json_invalid, input_value='openmini\nFAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema", "environment": "Python 3.11.18, openminion 0.1.27, pydantic 2.14.4", "possible_duplicates": [{"number": 1171, "url": "https://github.com/openminion/openminion/issues/1171", "why": "Related symptom of AgentOutputValidationError: json_invalid when handling agent output."}, {"number": 1170, "url": "https://github.com/openminion/openminion/issues/1170", "why": "Related issue regarding brain closure and invalid structured output handling."}, {"number": 803, "url": "https://github.com/openminion/openminion/issues/803", "why": "Related issue regarding AgentOutputValidationError when JSON fails schema validation."}], "severity": "major", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-gemini/ledger.jsonl"} -->
