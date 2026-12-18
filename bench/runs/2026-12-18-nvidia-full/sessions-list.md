## sessions list: trailing `--` triggers argparse error (exit 2) instead of an empty-list result on a fresh install

Running `openminion sessions list --` on a fresh install (openminion 0.1.27) fails before any session-listing logic runs: the subcommand's argument parser does not accept a bare `--` terminator, so argparse exits with code 2 and no stdout. The reporter expected an empty list (or a clear next step) with the same exit code as other commands. No stdout was produced; the error went to stderr. On a fresh install with no sessions there is no empty-list output or next-step hint at all.

### Reproduce

```bash
openminion sessions list --
```

Reproduced here: **yes** (exit code 2)

### Expected

On a fresh install, the command prints an empty session list (or a clear next-step hint) and exits with 0, like the other commands.

### Actual

The CLI aborts with an argparse error before listing any sessions: "openminion: error: unrecognized arguments: --" (exit code 2, empty stdout, usage text on stderr).

<details><summary>Output (tail)</summary>

```text
usage: openminion [-h] [--version] [--home-root HOME_ROOT]
                  [--data-root DATA_ROOT] [--generated-root GENERATED_ROOT]
                  [--config CONFIG] [--no-interactive]
                  [--allow-unsandboxed-exec] [--profile AGENT]
                  [--session SESSION] [--resume RESUME_NAME] [--dir DIR]
                  [--add-dir ADD_DIR] [--theme THEME]
                  [--color {auto,always,never}] [--demo] [--no-context]
                  [--no-update-check]
                  [--animation-provider ANIMATION_PROVIDER]
                  [--animation ANIMATION] [--verbosity {quiet,normal,verbose}]
                  [--progress {full,minimal,off}] [--no-progress]
                  [--no-activity-indicator] [--plain-spinner]
                  {sessions,session} ...
openminion: error: unrecognized arguments: --
```

</details>

### Environment

openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43

### Possible duplicates

- #1103 https://github.com/openminion/openminion/issues/1103: Only related (hunter verdict: RELATED): also a fresh-install CLI failure, but on `agent list` with a DB OperationalError rather than argparse rejecting a trailing `--`.

### Severity

minor

### Suggested fix

In the `sessions list` subcommand's argparse setup, tolerate/strip a trailing `--` (e.g., parse_known_args or an ignored-positional guard) so the shell-style terminator does not hard-fail parsing, and when the session store is empty print an empty list and exit 0.

<!-- repro-scribe trace: {"seconds": 666.7, "backend": "openai", "tool_calls": [{"tool": "reproduce", "args": {"command": "openminion sessions list --"}}, {"tool": "capture_environment", "args": {}}, {"tool": "find_existing_issues", "args": {"query": "sessions list unrecognized arguments"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list error"}}, {"tool": "find_existing_issues", "args": {"query": "unrecognized arguments sessions"}}, {"tool": "find_related_prs", "args": {"query": "sessions list arguments parsing"}}, {"tool": "record_verdict", "args": {"lines": "RELATED #1103"}}, {"tool": "find_existing_issues", "args": {"query": "openminion sessions list unrecognized arguments"}}, {"tool": "find_existing_issues", "args": {"query": "unrecognized arguments -- openminion"}}, {"tool": "find_existing_issues", "args": {"query": "\"unrecognized arguments\" sessions list"}}, {"tool": "find_related_prs", "args": {"query": "openminion sessions list unrecognized arguments"}}, {"tool": "record_verdict", "args": {"lines": "NONE"}}], "checks": ["ok"], "hunter_verdicts": [{"1103": "RELATED"}, {}], "consensus": {"1103": "RELATED"}, "handoff_used": false, "signature": "03d042c273987769", "stream_events": 35, "writer_retries": [], "model_skipped": [], "step_failures": [], "session_id": "repro-scribe-writer-20261218T125250-1", "report": {"title": "sessions list: trailing `--` triggers argparse error (exit 2) instead of an empty-list result on a fresh install", "summary": "Running `openminion sessions list --` on a fresh install (openminion 0.1.27) fails before any session-listing logic runs: the subcommand's argument parser does not accept a bare `--` terminator, so argparse exits with code 2 and no stdout. The reporter expected an empty list (or a clear next step) with the same exit code as other commands. No stdout was produced; the error went to stderr. On a fresh install with no sessions there is no empty-list output or next-step hint at all.", "reproduction_command": "openminion sessions list --", "reproduced": true, "exit_code": 2, "expected": "On a fresh install, the command prints an empty session list (or a clear next-step hint) and exits with 0, like the other commands.", "actual": "The CLI aborts with an argparse error before listing any sessions: \"openminion: error: unrecognized arguments: --\" (exit code 2, empty stdout, usage text on stderr).", "environment": "openminion 0.1.27, pydantic 2.14.4, httpx 0.29.0, Python 3.11.18, Linux-7.0.0-48-generic-x86_64-with-glibc2.43", "possible_duplicates": [{"number": 1103, "url": "https://github.com/openminion/openminion/issues/1103", "why": "Only related (hunter verdict: RELATED): also a fresh-install CLI failure, but on `agent list` with a DB OperationalError rather than argparse rejecting a trailing `--`."}], "severity": "minor", "suggested_fix": "In the `sessions list` subcommand's argparse setup, tolerate/strip a trailing `--` (e.g., parse_known_args or an ignored-positional guard) so the shell-style terminator does not hard-fail parsing, and when the session store is empty print an empty list and exit 0."}, "ledger": "bench/runs/2026-12-18-nvidia-full/ledger.jsonl"} -->
