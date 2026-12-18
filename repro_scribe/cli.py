"""repro-scribe: run one failing command, check it, search for duplicates, and write a ready-to-file bug report.

  repro-scribe --command "openminion doctor --json" --note "doctor crashes without a config"            # your OpenMinion setup
  repro-scribe --backend portal --consensus 2 --command "..."     # Cortensor Portal via the routing gateway, 2-model consensus
  repro-scribe --backend loopback --approve yes --command "..."   # offline: the full pipeline with a scripted model, no key
  repro-scribe probe --backend loopback                           # the building-block probe matrix (see probe.py)

Pipeline (all OpenMinion SDK): investigator Agent (tools, forced reproduce, streamed progress, Handoff to a needs-info peer when
the failure does not reproduce) -> duplicate-hunter subagent(s) with read-only tools, one per model when --consensus 2 -> writer
Agent with output_type=BugReport -> deterministic self-check against the recorded tool calls -> publisher Agent whose only tool
writes, so OpenMinion's action policy asks a human (approval_callback) -> MemoryBundle of drafts for cross-run dedup.
"""
from __future__ import annotations

import argparse
import contextlib
import json
import os
import re
import sys
import time
from pathlib import Path

from .report import BugReport, to_markdown
from . import memory
from .tools import (CALLS, PENDING, capture_environment, environment, find_existing_issues, find_related_prs, record_verdict,
                    reproduce, run_command, save_draft)

# Kept under ~600 characters on purpose: OpenMinion caps Agent instructions at a small identity token budget and cuts the rest
# with "...[truncated]" (finding F3, issue #811). The full rules live in the tool docstrings and the BugReport schema.
INSTRUCTIONS = """You investigate OpenMinion bugs. Steps: 1) capture_environment; 2) reproduce with exactly the given command;
3) only if reproduce exited 0, transfer_to_needs_info. Then summarise in 3-4 lines: did it fail, the decisive output line,
likely cause. Facts only. Environment: copy the given environment line as is. possible_duplicates: only issues the hunters confirmed, else [].
A task_update with operation start must include objective."""
NEEDS_INFO = """The reported failure did not reproduce on a clean install. Write 3 short questions for the reporter (version,
config, exact output) that would let a maintainer reproduce it. Environment: copy the given environment line as is. possible_duplicates: only issues the hunters confirmed, else [].
A task_update with operation start must include objective."""
HUNTER = """You look for existing reports of one failure. Call find_existing_issues 2-3 times with different 2-5 word
queries: the command's own words plus the symptom, then distinctive words from the error. Call find_related_prs once, then record_verdict once with one line per real match: "DUP #<number>" (same symptom) or
"RELATED #<number>" (related, or a fix in flight), or "NONE". Only numbers your searches returned.
Environment: copy the given environment line as is. possible_duplicates: only issues the hunters confirmed, else [].
A task_update with operation start must include objective."""
PUBLISHER = """Call save_draft exactly once with a one-line reason, then reply with what it returned.
Environment: copy the given environment line as is. possible_duplicates: only issues the hunters confirmed, else [].
A task_update with operation start must include objective."""
WRITER = """Turn the tool results into one bug report. Reply with only a JSON object that matches the given schema. Use only facts
from the tool results; quote the decisive output line; list only duplicates that the search returned; unknown fix = "unknown".
Environment: copy the given environment line as is. possible_duplicates: only issues the hunters confirmed, else [].
A task_update with operation start must include objective."""


CANNED = "could not safely update the task conditions"
WRITER_BUDGET = 11500   # characters per writer request (the SDK refuses more than 12,000: F15)
SNAPSHOT = Path(__file__).with_name("fixtures") / "openminion-issues-2026-12-18.json"


def check(report: BugReport) -> list[str]:
    """Cross-check the model's report with what the tools really returned. Returns problems (empty = consistent)."""
    problems = []
    runs = [c for c in CALLS if c["tool"] == "reproduce"]
    if not runs:
        problems.append("the model never ran the reproduction")
    else:
        last = runs[-1]["result"]
        if report.reproduced and last.get("exit_code") == 0:
            problems.append("report says reproduced, but the command succeeded")
        if report.exit_code is not None and last.get("exit_code") is not None and report.exit_code != last["exit_code"]:
            problems.append(f"exit code {report.exit_code} in the report, {last['exit_code']} from the tool")
        if not report.reproduced and last.get("exit_code") not in (0, None):
            problems.append(f"report says not reproduced, but the command failed with exit code {last['exit_code']}")
    envs = [c["result"] for c in CALLS if c["tool"] == "capture_environment"]
    if not envs:
        problems.append("environment was never captured, so the report's environment line is the model's guess")
    else:
        want = str(envs[-1].get("packages", {}).get("openminion", ""))
        if want and want not in report.environment:
            problems.append(f"environment says something other than openminion {want} (from capture_environment)")
    if not any(c["tool"] in ("find_existing_issues", "find_related_prs") for c in CALLS):
        problems.append("the duplicate search never ran, so 'no duplicates' is unverified")
    seen = {i["number"]: i["url"] for c in CALLS if c["tool"] in ("find_existing_issues", "find_related_prs")
            for i in c["result"].get("items", [])}
    for d in report.possible_duplicates:
        if seen.get(d.number) != d.url:
            problems.append(f"duplicate #{d.number} was not a search result")
    return problems


def hunter_numbers(text: str, calls: list[dict] | None = None) -> dict[int, str]:
    """One hunter's verdict {number: DUP|RELATED}, from its record_verdict call (or its reply text), keeping only numbers that
    its own searches returned."""
    calls = CALLS if calls is None else calls
    seen = {i["number"] for c in calls if c["tool"] in ("find_existing_issues", "find_related_prs") for i in c["result"].get("items", [])}
    recorded = "\n".join(c["args"]["lines"] for c in calls if c["tool"] == "record_verdict")
    out: dict[int, str] = {}
    for kind, num in re.findall(r"\b(DUP|RELATED)\s*#?(\d+)", (recorded or "") + "\n" + (text or ""), re.I):
        if int(num) in seen and out.get(int(num)) != "DUP":
            out[int(num)] = kind.upper()
    return out


def consensus(verdicts: list[dict[int, str]]) -> dict[int, str]:
    """Combine independent hunters (one per model), like redundant miners on Cortensor: a number is DUP only if every hunter
    says DUP; any number at least one hunter confirmed stays RELATED."""
    if not verdicts:
        return {}
    numbers = set().union(*verdicts)
    return {n: "DUP" if all(v.get(n) == "DUP" for v in verdicts) else "RELATED" for n in sorted(numbers)}


def disagreements(report: BugReport, verdict: dict[int, str]) -> list[str]:
    """The writer may list only duplicates the independent hunter(s) confirmed (DUP or RELATED)."""
    return [f"duplicate #{d.number} was not confirmed by the duplicate hunter" for d in report.possible_duplicates
            if d.number not in verdict]


def ask_human(mode: str):
    """approval_callback for OpenMinion: --approve yes|no, or ask on the terminal (no terminal = no)."""
    def cb(tool_name: str, args: dict, approval_id: str) -> bool:
        if mode in ("yes", "no"):
            ok = mode == "yes"
        elif not sys.stdin.isatty():
            ok = False
        else:
            ok = input(f"\nSave the draft '{PENDING.get('title', '?')}' to {PENDING.get('path', '?')}? [y/N] ").strip().lower() in ("y", "yes")
        CALLS.append({"tool": "approval", "args": {"tool": tool_name, "id": approval_id}, "result": {"approved": ok, "mode": mode}})
        return ok
    return cb


def speech(text: str) -> str:
    """OpenMinion prefixes every reply with "<agent id>: " (e.g. "openminion: ..."); drop it for reports."""
    return re.sub(r"^[\w.-]{1,40}:\s", "", (text or "").strip(), count=1)


def allow_only(*names: str):
    """approval_callback that allows only the named tools (logged), and denies every other tool."""
    def cb(tool_name: str, args: dict, approval_id: str) -> bool:
        ok = tool_name in names
        CALLS.append({"tool": "approval", "args": {"tool": tool_name, "id": approval_id}, "result": {"approved": ok, "mode": "policy"}})
        return ok
    return cb


def gate_handoff():
    """approval_callback for the investigator: the needs-info Handoff is approved only when the tool evidence says the command
    did NOT fail (last reproduce exit code 0). The model's wish alone is not enough; every decision is logged."""
    def cb(tool_name: str, args: dict, approval_id: str) -> bool:
        runs = [c for c in CALLS if c["tool"] == "reproduce"]
        ok = tool_name == "transfer_to_needs_info" and bool(runs) and runs[-1]["result"].get("exit_code") == 0
        CALLS.append({"tool": "approval", "args": {"tool": tool_name, "id": approval_id},
                      "result": {"approved": ok, "mode": "evidence-gated"}})
        return ok
    return cb


class _Notes:
    def __init__(self, text: str):
        self.text = text


class Progress:
    """on_delta sink for Agent.run_stream: one terminal line per runtime event, and a count for the trace."""

    def __init__(self, label: str, quiet: bool = False):
        self.label, self.quiet, self.events, self.t0 = label, quiet, [], time.monotonic()

    def __call__(self, event: object) -> None:
        kind = None
        for attr in ("label", "status_key", "type", "kind", "event"):
            kind = getattr(event, attr, None) or (event.get(attr) if isinstance(event, dict) else None)
            if kind:
                break
        kind = str(getattr(kind, "value", kind) or type(event).__name__)
        tool = getattr(event, "tool_name", None) or (event.get("tool_name") or event.get("tool") if isinstance(event, dict) else None)
        line = f"{kind} {tool}" if tool else kind
        repeat = bool(self.events) and self.events[-1] == line
        self.events.append(line)
        if not self.quiet and not repeat:
            print(f"  [{self.label} +{time.monotonic() - self.t0:5.1f}s] {line}", file=sys.stderr, flush=True)


@contextlib.contextmanager
def model_backend(backend: str, models: list[str], ledger: str | None, home: str | None, upstream: dict | None = None):
    """config: the user's own OpenMinion setup. portal / loopback: a local gateway (gateway.py) in front of Cortensor Portal or
    of the scripted offline model, with an OpenMinion home written by `openminion setup --provider cortensor-portal`."""
    if backend == "config":
        yield None
        return
    from .gateway import Gateway, write_home
    if backend == "loopback":
        os.environ.setdefault("REPRO_SCRIBE_SEARCH_FIXTURE", str(Path(__file__).with_name("fixtures") / "search.json"))
        os.environ.setdefault("CORTENSOR_API_KEY", "loopback")   # OpenMinion wants a key; the scripted model ignores it
    elif backend == "openai":
        upstream = upstream or {}
        if not upstream.get("url") or not os.environ.get(upstream.get("key_env") or ""):
            raise SystemExit("--backend openai needs --upstream-url and an API key in the env var named by --upstream-key-env")
        os.environ.setdefault("CORTENSOR_API_KEY", "via-gateway")  # the preset wants a key; the gateway sends the real one
    elif not os.environ.get("CORTENSOR_API_KEY"):
        raise SystemExit("--backend portal needs CORTENSOR_API_KEY (a free Portal key: portal.cortensor.network)")
    kw = {}
    if backend == "openai":
        kw = dict(api_key_env=upstream["key_env"], min_interval_s=float(upstream.get("min_interval") or 0), attempts=6,
                  timeout_s=float(upstream.get("timeout") or 150), pin_models=bool(upstream.get("pin")))
    with Gateway(upstream=upstream["url"] if backend == "openai" else backend, models=models, ledger=ledger, **kw) as gw:
        h = Path(home or f".repro-scribe/home-{backend}").resolve()
        write_home(h, gw.base_url, models)
        old = os.environ.get("OPENMINION_HOME")
        os.environ["OPENMINION_HOME"] = str(h)
        try:
            yield gw
        finally:
            if old is None:
                os.environ.pop("OPENMINION_HOME", None)
            else:
                os.environ["OPENMINION_HOME"] = old


def _failed(a, code: int, verdicts: list, skipped: list, failures: list, retries: list) -> int:
    """No report: still keep what the run established (duplicate verdicts, tool calls) next to where the report would be."""
    out = Path(a.out or "reports/failed.md")
    trace = {"exit": code, "backend": a.backend, "command": a.command, "consensus": {str(k): v for k, v in consensus(verdicts).items()},
             "hunter_verdicts": [{str(k): v for k, v in v_.items()} for v_ in verdicts], "model_skipped": skipped,
             "step_failures": failures, "writer_retries": retries, "calls": CALLS}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.with_suffix(".FAILED.trace.json").write_text(json.dumps(trace, indent=1, default=str), encoding="utf-8")
    return code


def decisive_line(raw: str) -> str:
    """The output line a maintainer would search for: the last error-looking line, else the tail."""
    return next((l for l in reversed(raw.splitlines()) if re.search(r"error|exception|failed|fail:|not found|invalid", l, re.I)),
                raw[-300:])


def run_hunters(investigator, a, decisive: str, hunt_models: list, failures: list[str], run_tag: str) -> list[dict[int, str]]:
    """Independent duplicate hunters, one per model: subagents of the investigator with read-only search tools only.
    A hunter whose provider fails is retried in a fresh session (up to 3 tries); one that never answers votes for nothing,
    so consensus stays safe. Every failed try is logged in `failures`."""
    from openminion import ProviderError, TurnTimeoutError, subagent
    verdicts = []
    for i, hm in enumerate(hunt_models):
        text, mark = "", len(CALLS)
        for hunt_try in (1, 2, 3):
            mark = len(CALLS)
            hunter = subagent(investigator, name=f"dup_hunter_{i + 1}", instructions=HUNTER, model=hm,
                              tools=[find_existing_issues, find_related_prs, record_verdict], timeout_seconds=int(a.timeout))
            try:
                vr = hunter.run(f"Failure to look up: {decisive.strip()[:300]} -- Command: {a.command} -- Reporter's note: {a.note or '(none)'}",
                                session_id=f"{a.session}-hunter-{i + 1}-{run_tag}-{hunt_try}", timeout_seconds=a.timeout)
                text = vr.text
                break
            except (ProviderError, TurnTimeoutError) as exc:
                failures.append(f"dup_hunter_{i + 1} try {hunt_try}/3: {type(exc).__name__}: {str(exc)[:160]}")
                text = ""
        verdicts.append(hunter_numbers(text, CALLS[mark:]))
    return verdicts


def hunt_only(a, models: list[str], use_models: bool, ledger: str | None, upstream: dict) -> int:
    """--hunt-only EVIDENCE.json: run only the duplicate hunters on a recorded `reproduce` result (the dedup benchmark).
    Same hunters, prompts, tools and consensus as a full run; no investigator turn, writer or publisher."""
    from openminion import Agent
    ev = json.load(open(a.hunt_only, encoding="utf-8"))
    last = ev["result"]
    raw = ((last.get("stderr_tail") or "") + "\n" + (last.get("stdout_tail") or "")).strip()[-2500:]
    decisive, failures, t0 = decisive_line(raw), [], time.monotonic()
    run_tag = time.strftime("%Y%m%dT%H%M%S", time.gmtime())
    with model_backend(a.backend, models, ledger, a.home, upstream) as gw:
        with Agent(agent_id=a.agent, instructions=INSTRUCTIONS, tools=[capture_environment, reproduce],
                   model=models[0] if use_models else None, session_id=f"{a.session}-hunt-{run_tag}", name="investigator") as inv:
            hunt_models = (models * 3)[:a.consensus] if use_models else [None] * a.consensus
            verdicts = run_hunters(inv, a, decisive, hunt_models, failures, run_tag)
        served = gw.summary() if gw is not None else {}
    out = {"decisive": decisive, "hunter_models": hunt_models, "hunters": [{str(k): v for k, v in h.items()} for h in verdicts],
           "consensus": {str(k): v for k, v in consensus(verdicts).items()}, "step_failures": failures,
           "searches": [c["args"].get("query") for c in CALLS if c["tool"] in ("find_existing_issues", "find_related_prs")],
           "excluded": os.environ.get("REPRO_SCRIBE_SNAPSHOT_EXCLUDE", ""), "seconds": round(time.monotonic() - t0, 1),
           "requests": served.get("requests"), "rerouted": served.get("rerouted")}
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    Path(a.out).write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("hunters", "consensus", "seconds")}))
    return 0


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["probe"]:
        from .probe import main as probe_main
        return probe_main(argv[1:])
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--command", required=True, help="the failing command (openminion ... or python ...)")
    ap.add_argument("--note", default="", help="one sentence: what you expected instead")
    ap.add_argument("--out", default=None, help="Markdown file to write (default reports/<slug>.md)")
    ap.add_argument("--agent", default=None, help="OpenMinion agent/profile id (default: the configured default)")
    ap.add_argument("--session", default="repro-scribe", help="session id (reports in one session share context)")
    ap.add_argument("--approve", choices=("ask", "yes", "no"), default="ask", help="saving the draft needs a human yes (ask), or yes/no for CI")
    ap.add_argument("--memory", default=str(memory.DEFAULT), help="MemoryBundle of earlier drafts (cross-run dedup)")
    ap.add_argument("--again", action="store_true", help="run even if this command was drafted before")
    ap.add_argument("--backend", choices=("config", "portal", "openai", "loopback"), default="config",
                    help="config = your OpenMinion setup; portal = Cortensor Portal through the routing gateway; openai = any "
                         "OpenAI-compatible endpoint through the gateway (--upstream-url); loopback = offline")
    ap.add_argument("--upstream-url", default=None, help="--backend openai: base URL, e.g. https://generativelanguage.googleapis.com/v1beta/openai")
    ap.add_argument("--upstream-key-env", default="OPENAI_API_KEY", help="--backend openai: env var holding the API key")
    ap.add_argument("--min-interval", type=float, default=0.0, help="gateway pacing: seconds between upstream requests (free tiers)")
    ap.add_argument("--pin-models", action="store_true", help="gateway never reroutes to the other model (keeps 2-model consensus "
                    "independent; a rate-limited model is retried after its Retry-After instead)")
    ap.add_argument("--upstream-timeout", type=float, default=150.0, help="gateway: seconds per upstream attempt before it retries/reroutes")
    ap.add_argument("--models", default="oss-20b,gemma4", help="Portal aliases the gateway may route between (first = default)")
    ap.add_argument("--consensus", type=int, choices=(1, 2, 3), default=1, help="independent duplicate hunters, one per model")
    ap.add_argument("--ledger", default=None, help="JSONL of every model request (gateway backends; default runs/<time>.ledger.jsonl)")
    ap.add_argument("--home", default=None, help="OpenMinion home for the gateway backends (default .repro-scribe/home-<backend>)")
    ap.add_argument("--issues-snapshot", default=None,
                    help="search a frozen issue snapshot instead of the live GitHub API ('bundled' = the 18 Dec 2026 OpenMinion snapshot)")
    ap.add_argument("--timeout", type=float, default=420, help="seconds per agent turn")
    ap.add_argument("--quiet", action="store_true", help="no streamed progress lines")
    ap.add_argument("--hunt-only", metavar="EVIDENCE_JSON", help="run only the duplicate hunters on a recorded reproduce result "
                    "(bench/dedup); writes their verdicts to --out")
    a = ap.parse_args(argv)
    CALLS.clear(); PENDING.clear()
    if a.issues_snapshot:
        os.environ["REPRO_SCRIBE_ISSUE_SNAPSHOT"] = (str(SNAPSHOT) if a.issues_snapshot == "bundled" else a.issues_snapshot)
    t0 = time.monotonic()
    mem_path = Path(a.memory)
    bundle = memory.load(mem_path)
    earlier = memory.find(bundle, command=a.command)
    if earlier and not a.again:
        print(f"already drafted: {earlier['path']} ({earlier['drafted_at']}, '{earlier['title']}'). No model call made; --again to redo.")
        return 5
    models = [m.strip() for m in a.models.split(",") if m.strip()]
    use_models = a.backend != "config"
    ledger = a.ledger or (f"runs/{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{a.backend}.ledger.jsonl" if use_models else None)
    from openminion import Agent, AgentOutputValidationError, Handoff, ProviderError, TurnTimeoutError, subagent
    # One line: the runtime checks that task_update.user_quote is a verbatim substring of the input, so keep the input simple to quote.
    prompt = f"Failing command: {a.command} -- Reporter's note: {a.note or '(none)'}"
    model = models[0] if use_models else None
    progress = Progress("investigator", a.quiet)
    run_tag = time.strftime("%Y%m%dT%H%M%S", time.gmtime())   # hunters get a fresh session each run: independent judgement
    verdicts: list[dict[int, str]] = []
    needs_info, handed, sig, same, raw, writer_retries = "", [], None, None, "", []
    model_skipped: list[str] = []
    failures: list[str] = []
    upstream = {"url": a.upstream_url, "key_env": a.upstream_key_env, "min_interval": a.min_interval, "timeout": a.upstream_timeout,
                "pin": a.pin_models}
    if a.hunt_only:
        return hunt_only(a, models, use_models, ledger, upstream)
    with model_backend(a.backend, models, ledger, a.home, upstream) as gw:
        try:
            peer = Agent(agent_id=a.agent, instructions=NEEDS_INFO, model=model, name="needs_info", session_id=a.session + "-needs-info")
            peer_replies: list[str] = []
            peer_run = peer.run
            peer.run = lambda m, **kw: (lambda r: (peer_replies.append(r.text), r)[1])(peer_run(m, **kw))
            with Agent(agent_id=a.agent, instructions=INSTRUCTIONS, tools=[capture_environment, reproduce], forced_tools=["reproduce"],
                       handoffs=[Handoff(target=peer, name="transfer_to_needs_info",
                                         description="Use ONLY if reproduce exited 0: ask the reporter for what is missing.")],
                       model=model, session_id=a.session, name="investigator") as investigator:
                # 1) investigator, streamed: every runtime event is printed as it happens.
                # The Handoff counts as a local write of unknown reversibility (finding F8), so OpenMinion asks before it runs:
                # this callback allows exactly the needs-info delegation and denies anything else.
                try:
                    notes = investigator.run_stream(prompt, on_delta=progress, timeout_seconds=a.timeout,
                                                    approval_callback=gate_handoff())
                except (ProviderError, TurnTimeoutError) as exc:   # the evidence below does not depend on the model
                    failures.append(f"investigator: {type(exc).__name__}: {str(exc)[:160]}")
                    notes = _Notes("(the investigator turn failed; the tool results below were collected without it)")
                # Do not trust the model to have called the evidence tools: whatever it skipped, plain Python runs now, and the
                # trace says so. The report can then only cite real output, never a guess.
                if not any(c["tool"] == "capture_environment" for c in CALLS):
                    model_skipped.append("capture_environment")
                    CALLS.append({"tool": "capture_environment", "args": {}, "result": environment(), "by": "repro-scribe"})
                if not any(c["tool"] == "reproduce" for c in CALLS):
                    model_skipped.append("reproduce")
                    CALLS.append({"tool": "reproduce", "args": {"command": a.command}, "result": run_command(a.command), "by": "repro-scribe"})
                runs = [c for c in CALLS if c["tool"] == "reproduce"]
                last = runs[-1]["result"] if runs else {}
                raw = ((last.get("stderr_tail") or "") + "\n" + (last.get("stdout_tail") or "")).strip()[-2500:]
                sig = memory.signature(raw)
                same = memory.find(bundle, sig=sig) if sig else None
                decisive = decisive_line(raw)
                # 2) duplicate hunters: subagents of the investigator with only read-only search tools and no parent transcript.
                hunt_models = (models * 3)[:a.consensus] if use_models else [None] * a.consensus
                verdicts = run_hunters(investigator, a, decisive, hunt_models, failures, run_tag)
                verdict = consensus(verdicts)
                handed = [c for c in CALLS if c["tool"] == "approval" and c["args"]["tool"] == "transfer_to_needs_info" and c["result"]["approved"]]
                if last.get("exit_code") == 0:
                    if not peer_replies:   # the model did not hand over: the command passed, so the reporter gets questions anyway
                        model_skipped.append("transfer_to_needs_info")
                        try:
                            peer.run(f"The command exited 0 on a clean install: {a.command} -- Reporter's note: {a.note or '(none)'} -- "
                                     f"Output: {raw[-600:]}", timeout_seconds=a.timeout)
                        except (ProviderError, TurnTimeoutError) as exc:
                            failures.append(f"needs_info: {type(exc).__name__}: {str(exc)[:160]}")
                    needs_info = speech(peer_replies[-1] if peer_replies else notes.text)
            def _brief(c: dict) -> dict:   # search results: number, title, url only (the writer cites, it does not re-rank)
                r = c["result"]
                if c["tool"] in ("find_existing_issues", "find_related_prs") and isinstance(r, dict):
                    r = {"items": [{k: i.get(k) for k in ("number", "title", "url", "state")} for i in r.get("items", [])[:8]]}
                return {"tool": c["tool"], "args": c["args"], "result": r}
            evidence = json.dumps([_brief(c) for c in CALLS], default=str)
            schema = json.dumps(BugReport.model_json_schema(), separators=(",", ":"))
            env = next((c["result"] for c in reversed(CALLS) if c["tool"] == "capture_environment"), {})
            env_line = ", ".join([f"{k} {v}" for k, v in (env.get("packages") or {}).items()] +
                                 ([f"Python {env['python']}"] if env.get("python") else []) + ([str(env["platform"])] if env.get("platform") else []))
            confirmed = ", ".join(f"#{n} {k}" for n, k in sorted(verdict.items())) or "none"
            # 3) writer: tool-less, output_type=BugReport (OpenMinion validates it; the schema goes in the message: finding F4).
            # One retry, in a fresh session, when the runtime answers with its canned "could not safely update the task
            # conditions" text instead of the model's reply (upstream #870/#895 family); it is logged in the trace.
            for attempt in (1, 2, 3):
                with Agent(agent_id=a.agent, instructions=WRITER, output_type=BugReport, model=model,
                           session_id=f"{a.session}-writer-{run_tag}-{attempt}", name="writer") as writer:
                    try:
                        head = (f"Schema: {schema} -- Command: {a.command} -- Reporter's note: {a.note or '(none)'} -- "
                                f"Investigator notes: {notes.text[:1500]} -- Duplicates confirmed by the hunter: {confirmed} -- "
                                f"Environment line: {env_line} -- Tool results: ")
                        # OpenMinion 0.1.27 refuses a new task request over 12,000 characters (finding F15): stay under it.
                        result = writer.run(head + evidence[:max(2000, WRITER_BUDGET - len(head))], timeout_seconds=a.timeout)
                        break
                    except AgentOutputValidationError as exc:
                        if attempt == 3 or CANNED not in (exc.raw_text or ""):
                            raise
                        writer_retries.append(speech(exc.raw_text)[:200])
                    except ProviderError as exc:
                        if attempt == 3:
                            raise
                        writer_retries.append(f"ProviderError: {str(exc)[:160]}")
        except AgentOutputValidationError as exc:
            print(f"model output did not match the BugReport schema:\n{exc.raw_text[:2000]}", file=sys.stderr)
            return _failed(a, 2, verdicts, model_skipped, failures, writer_retries)
        except ProviderError as exc:
            print(f"model provider error: {exc}", file=sys.stderr)
            return _failed(a, 1, verdicts, model_skipped, failures, writer_retries)
        except TurnTimeoutError as exc:
            print(f"model turn timed out ({exc}); try again or pick a faster model", file=sys.stderr)
            return _failed(a, 4, verdicts, model_skipped, failures, writer_retries)
        report: BugReport = result.output
        problems = check(report) + disagreements(report, verdict)
        slug = re.sub(r"[^a-z0-9]+", "-", report.title.lower()).strip("-")[:60] or "report"
        out = Path(a.out or f"reports/{slug}.md")
        if problems:
            out = out.with_suffix(".REJECTED.md")
            print("report NOT accepted, it claims more than the tools showed:\n- " + "\n- ".join(problems), file=sys.stderr)
        md = to_markdown(report, raw)
        if same:
            md += f"\n> Same failure signature as an earlier draft: {same['path']} ({same['title']}).\n"
        if needs_info:
            md += f"\n### Questions for the reporter (did not reproduce)\n\n{needs_info}\n"
        trace = {"seconds": round(time.monotonic() - t0, 1), "backend": a.backend,
                 "tool_calls": [{"tool": c["tool"], "args": c["args"]} for c in CALLS], "checks": problems or ["ok"],
                 "hunter_verdicts": [{str(k): v for k, v in v_.items()} for v_ in verdicts],
                 "consensus": {str(k): v for k, v in verdict.items()}, "handoff_used": bool(handed), "signature": sig,
                 "stream_events": len(progress.events), "writer_retries": writer_retries, "model_skipped": model_skipped,
                 "step_failures": failures, "session_id": result.session_id, "report": report.model_dump()}
        if gw is not None:
            trace["ledger"] = ledger
        PENDING.update(path=str(out), title=report.title, markdown=md + "\n<!-- repro-scribe trace: " + json.dumps(trace) + " -->\n",
                       trace=json.dumps({**trace, "calls": CALLS}, indent=1, default=str))
        print(md)
        # 4) publisher: its only tool writes to disk, so OpenMinion's action policy asks the human first.
        try:
            with Agent(agent_id=a.agent, instructions=PUBLISHER, tools=[save_draft], model=model, session_id=a.session + "-publisher",
                       name="publisher") as publisher:
                publisher.run(f"Save the draft '{report.title}'.", approval_callback=ask_human(a.approve), timeout_seconds=a.timeout)
        except (ProviderError, TurnTimeoutError) as exc:
            print(f"publisher step failed ({exc}); draft not saved", file=sys.stderr)
        if gw is not None:
            s = gw.summary()
            print(f"model requests: {s['requests']} ({s['model_seconds']} s), retried {s['retried']}, rerouted {s['rerouted']}, "
                  f"failed {s['failed']}; ledger {ledger}", file=sys.stderr)
    saved = any(c["tool"] == "save_draft" and c["result"].get("saved") for c in CALLS)
    approved = [c["result"]["approved"] for c in CALLS if c["tool"] == "approval" and c["args"]["tool"] == "save_draft"]
    print(f"human approval for save_draft: {'asked, ' + ('yes' if any(approved) else 'no') if approved else 'not asked'}", file=sys.stderr)
    if saved and not problems:
        memory.remember(bundle, command=a.command, sig=sig, title=report.title, path=str(out),
                        duplicates=sorted(verdict), path_out=mem_path)
    state = "saved" if saved else ("declined by the human" if approved and not any(approved) else "not saved")
    print(f"{'REJECTED' if problems else 'ok'} ({state}): {out}  ({round(time.monotonic() - t0, 1)} s, {len(CALLS)} tool calls)")
    if not saved:
        return 6
    return 3 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
