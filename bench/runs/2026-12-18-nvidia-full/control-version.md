## cli: version --json reported failing but returns valid JSON (not reproduced)

The reporter states `openminion version --json` fails, but reproduction against the captured environment showed no failure: the command exited 0 and printed the expected JSON object {"package": "openminion", "version": "0.1.27"} with empty stderr. The symptom is likely specific to the reporter's environment or invocation; no defect was observed here. Hunter marked #1088 as RELATED only.

### Reproduce

```bash
openminion version --json
```

Reproduced here: **no** (exit code 0)

### Expected

A JSON object on stdout containing the package name and version, with exit code 0.

### Actual

No failure occurred; the command succeeded with valid JSON. Decisive output line: "version": "0.1.27" (full stdout tail: {\n  "package": "openminion",\n  "version": "0.1.27"\n}, exit_code 0, empty stderr).

<details><summary>Output (tail)</summary>

```text
{
  "package": "openminion",
  "version": "0.1.27"
}
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1088 https://github.com/openminion/openminion/issues/1088: Related only (hunter-confirmed RELATED): #1088 is `openminion doctor --json` emitting non-JSON output, while `version --json` here emits valid JSON.

### Severity

minor

### Suggested fix

unknown

### Questions for the reporter (did not reproduce)

**Triage decision:** The reported failure did not reproduce on a clean install — `openminion version --json` exits 0 there and emits the expected JSON:

```json
{
  "package": "openminion",
  "version": "0.1.27"
}
```

**Three questions for the reporter** (so a maintainer can reproduce):

1. **Version:** What exact version of openminion is installed on your machine (`openminion --version` or `pip show openminion`), and how was it installed (pip, pipx, from source)? A clean install of 0.1.27 works, so we need to know if you're on a different version.

2. **Config:** What is your environment — OS, Python version, and any relevant config or environment variables (e.g., custom config files, proxy/telemetry settings, output redirection, or shell wrappers) that differ from a stock setup?

3. **Exact output:** Please paste the exact command line you ran, the full verbatim stdout/stderr, and the exit code when it fails ("fails" — does it error, exit non-zero, hang, or print malformed output?).

**Environment:** no environment line was provided with the report — please ask the reporter to include theirs (e.g., from `openminion doctor` or `uname -a` + Python version).

**possible_duplicates:** [] — no issues were confirmed by the hunters.

<!-- repro-scribe trace: {"seconds": 1742.3, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion version --json"}}, {"tool": "approval", "args": {"tool": "transfer_to_needs_info", "id": "chatcmpl-tool-945814f6a3b215a9"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "version --json fails"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version json error"}}, {"tool": "find_related_prs", "args": {"query": "version json flag fix"}}, {"tool": "find_existing_issues", "args": {"query": "version subcommand crash json output"}}, {"tool": "find_existing_issues", "args": {"query": "cli version package metadata lookup failure"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #1088"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version json fails"}}, {"tool": "find_existing_issues", "args": {"query": "\"version --json\" openminion"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version command fails"}}, {"tool": "find_related_prs", "args": {"query": "version json openminion"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version json fails"}}, {"tool": "find_existing_issues", "args": {"query": "\"version --json\" openminion"}}, {"tool": "find_existing_issues", "args": {"query": "openminion version command json output"}}, {"tool": "find_related_prs", "args": {"query": "version json cli fix"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{"1088": "RELATED"}, {}], "consensus": {"1088": "RELATED"}, "handoff_used": true, "signature": null, "stream_events": 37, "writer_retries": [], "model_skipped": ["transfer_to_needs_info"], "step_failures": ["dup_hunter_2 try 1/3: TurnTimeoutError: Turn execution timed out after 900.00 seconds."], "session_id": "repro-scribe-writer-20261218T154537-1", "report": {"title": "cli: version --json reported failing but returns valid JSON (not reproduced)", "summary": "The reporter states `openminion version --json` fails, but reproduction against the captured environment showed no failure: the command exited 0 and printed the expected JSON object {\"package\": \"openminion\", \"version\": \"0.1.27\"} with empty stderr. The symptom is likely specific to the reporter's environment or invocation; no defect was observed here. Hunter marked #1088 as RELATED only.", "reproduction_command": "openminion version --json", "reproduced": false, "exit_code": 0, "expected": "A JSON object on stdout containing the package name and version, with exit code 0.", "actual": "No failure occurred; the command succeeded with valid JSON. Decisive output line: \"version\": \"0.1.27\" (full stdout tail: {\\n  \"package\": \"openminion\",\\n  \"version\": \"0.1.27\"\\n}, exit_code 0, empty stderr).", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1088, "url": "https://github.com/openminion/openminion/issues/1088", "why": "Related only (hunter-confirmed RELATED): #1088 is `openminion doctor --json` emitting non-JSON output, while `version --json` here emits valid JSON."}], "severity": "minor", "suggested_fix": "unknown"}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
