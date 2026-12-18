## agent: output_type schema not injected into model request, so replies fail validation

With Agent(output_type=...) set, OpenMinion never tells the model the output schema: no request to the model mentions the output_type field 'zebra_crossing_count'. The model therefore replies with free-form text, and the reply fails validation against the Answer model with AgentOutputValidationError (Invalid JSON: expected value at line 1 column 1), making structured output unusable.

### Reproduce

```bash
python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py
```

Reproduced here: **yes** (exit code 1)

### Expected

The request sent to the model includes the output_type JSON schema (so it mentions the field 'zebra_crossing_count'), and the model returns JSON that validates against Answer.

### Actual

The schema never reaches the model: "FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema", and the free-form reply then fails validation: "run raised AgentOutputValidationError: Reply did not validate against Answer: ... Invalid JSON: expected value at line 1 column 1 [type=json_invalid ...]".

<details><summary>Output (tail)</summary>

```text
run raised AgentOutputValidationError: Reply did not validate against Answer: 1 validation error for Answer
  Invalid JSON: expected value at line 1 column 1 [type=json_invalid, input_value='openmini
FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #853 https://github.com/openminion/openminion/issues/853: Same symptom: #853 reports that Agent(output_type=Model) does not tell the model the schema, so replies fail validation.

### Severity

major

### Suggested fix

Look at the prompt/request construction path used when output_type is set: the output model's JSON schema should be injected into the model request but is not (likely cause per the investigation); #853 tracks the same root cause.

<!-- repro-scribe trace: {"seconds": 956.7, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "output_type schema not sent to model"}}, {"tool": "find_existing_issues", "args": {"query": "output_type field schema model request"}}, {"tool": "find_existing_issues", "args": {"query": "model never told schema"}}, {"tool": "find_related_prs", "args": {"query": "output_type schema request model"}}, {"tool": "record_verdict", "args": {"lines": "DUP #853"}}], "checks": ["ok"], "hunter_verdicts": [{"853": "DUP"}, {}], "consensus": {"853": "RELATED"}, "handoff_used": false, "signature": "3a11c09e51255566", "stream_events": 25, "writer_retries": [], "model_skipped": ["capture_environment"], "step_failures": [], "session_id": "repro-scribe-writer-20261218T135554-1", "report": {"title": "agent: output_type schema not injected into model request, so replies fail validation", "summary": "With Agent(output_type=...) set, OpenMinion never tells the model the output schema: no request to the model mentions the output_type field 'zebra_crossing_count'. The model therefore replies with free-form text, and the reply fails validation against the Answer model with AgentOutputValidationError (Invalid JSON: expected value at line 1 column 1), making structured output unusable.", "reproduction_command": "python /data/cortensor-hack5/repro-scribe/bench/cases/output_type_schema.py", "reproduced": true, "exit_code": 1, "expected": "The request sent to the model includes the output_type JSON schema (so it mentions the field 'zebra_crossing_count'), and the model returns JSON that validates against Answer.", "actual": "The schema never reaches the model: \"FAIL: no request to the model mentions the output_type field 'zebra_crossing_count', so the model is never told the schema\", and the free-form reply then fails validation: \"run raised AgentOutputValidationError: Reply did not validate against Answer: ... Invalid JSON: expected value at line 1 column 1 [type=json_invalid ...]\".", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 853, "url": "https://github.com/openminion/openminion/issues/853", "why": "Same symptom: #853 reports that Agent(output_type=Model) does not tell the model the schema, so replies fail validation."}], "severity": "major", "suggested_fix": "Look at the prompt/request construction path used when output_type is set: the output model's JSON schema should be injected into the model request but is not (likely cause per the investigation); #853 tracks the same root cause."}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
