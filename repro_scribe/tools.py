"""Tools for Repro Scribe. Every tool is deterministic Python; the model only decides what to call and writes the report."""
from __future__ import annotations

import json
import math
import os
import platform
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from importlib import metadata

from openminion import tool

# Commands the agent may run to reproduce a bug: only these programs, never a shell, always in a fresh temp dir.
ALLOWED_PROGRAMS = {"openminion", "python", "python3"}
MAX_OUTPUT = 4000
REPO = os.environ.get("REPRO_SCRIBE_REPO", "openminion/openminion")
# Every tool call is logged here, so the CLI can check the model's report against what the tools really returned.
CALLS: list[dict] = []


def _tail(text: str, limit: int = MAX_OUTPUT) -> str:
    text = text or ""
    return text if len(text) <= limit else "...[cut " + str(len(text) - limit) + " chars]...\n" + text[-limit:]


def _http_json(url: str, timeout: float = 20.0):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": "repro-scribe/0.1"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def resolve_program(name: str) -> str:
    """python -> this interpreter; openminion -> the one on PATH, else the one installed next to this interpreter (a venv that
    was not activated has its scripts off PATH, and the repro would fail with 'not found' instead of reproducing)."""
    if name in {"python", "python3"}:
        return sys.executable
    found = shutil.which(name)
    if found:
        return found
    sibling = os.path.join(os.path.dirname(sys.executable), name)
    return sibling if os.path.exists(sibling) else name


def _reap(work: str) -> list[int]:
    """Stop processes the repro left running in its throwaway directory (e.g. a daemon a CLI command started in the background).
    Only processes whose command line names this temp dir are touched. Linux /proc only; elsewhere a no-op."""
    killed = []
    if not os.path.isdir("/proc"):
        return killed
    for pid in os.listdir("/proc"):
        if not pid.isdigit() or int(pid) == os.getpid():
            continue
        try:
            with open(f"/proc/{pid}/cmdline", "rb") as fh:
                cmd = fh.read().replace(b"\0", b" ").decode("utf-8", "replace")
        except OSError:
            continue
        if work in cmd:
            try:
                os.kill(int(pid), signal.SIGTERM)
                killed.append(int(pid))
            except OSError:
                pass
    return killed


def run_command(command: str, timeout_s: int = 60) -> dict:
    """Plain function behind the tool, so tests can call it."""
    argv = shlex.split(command)
    if not argv or os.path.basename(argv[0]) not in ALLOWED_PROGRAMS:
        return {"refused": True, "reason": f"only {sorted(ALLOWED_PROGRAMS)} may run", "command": command}
    argv[0] = resolve_program(os.path.basename(argv[0]))
    left: list[int] = []
    with tempfile.TemporaryDirectory(prefix="repro-") as work:
        started = time.monotonic()
        try:
            env = {**os.environ, "NO_COLOR": "1"}
            # A clean install by default: the command sees an empty OpenMinion home (no config, no state), like a new user.
            if not os.environ.get("REPRO_SCRIBE_KEEP_HOME"):
                env["OPENMINION_HOME"] = os.path.join(work, "home")
            # Output goes to files, not pipes: a background process the command starts (a daemon) may keep a pipe open and
            # would block us until the timeout. Files let us return when the command itself exits.
            with open(os.path.join(work, ".out"), "w+b") as fo, open(os.path.join(work, ".err"), "w+b") as fe:
                proc = subprocess.run(argv, cwd=work, stdout=fo, stderr=fe, stdin=subprocess.DEVNULL, timeout=timeout_s, env=env)
                fo.seek(0); fe.seek(0)
                code, out, err = proc.returncode, fo.read().decode("utf-8", "replace"), fe.read().decode("utf-8", "replace")
        except subprocess.TimeoutExpired:
            out = open(os.path.join(work, ".out"), "rb").read().decode("utf-8", "replace")
            err = open(os.path.join(work, ".err"), "rb").read().decode("utf-8", "replace")
            code, err = None, err + f"\n[timed out after {timeout_s}s]"
        except FileNotFoundError as exc:
            code, out, err = None, "", str(exc)
        left = _reap(work)
    r = {"command": command, "exit_code": code, "seconds": round(time.monotonic() - started, 2),
         "stdout_tail": _tail(out if isinstance(out, str) else out.decode("utf-8", "replace")),
         "stderr_tail": _tail(err if isinstance(err, str) else err.decode("utf-8", "replace"))}
    if left:  # evidence, not noise: the command exited but something it started was still running
        r["left_running_after_exit"] = len(left)
    return r


def environment() -> dict:
    def ver(pkg: str) -> str:
        try:
            return metadata.version(pkg)
        except metadata.PackageNotFoundError:
            return "not installed"
    return {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine(),
            "packages": {p: ver(p) for p in ("openminion", "pydantic", "httpx")}}


_STOP = set("a an the and or of to in on for with is are be by it its at as from not no this that when after before into than "
             "does do did can cannot only even every all any same one two".split())
_SNAPSHOT: dict = {}


def _words(text: str) -> list[str]:
    return [w[:6] for w in re.findall(r"[a-z0-9]+", (text or "").lower().replace("_", " ")) if w not in _STOP and len(w) > 1]


def search_snapshot(path: str, query: str, limit: int = 5, kind: str = "issue") -> dict:
    """Ranked keyword search over a frozen issue snapshot (repro_scribe/fixtures/openminion-issues-*.json): every query word
    that appears in a title counts, rare words count more (idf). Same result shape as the live API."""
    if path not in _SNAPSHOT:
        _SNAPSHOT[path] = json.load(open(path, encoding="utf-8"))
    data = _SNAPSHOT[path]
    items = data.get(kind, [])
    if not items:
        return {"query": query, "total": 0, "items": [], "snapshot": data.get("taken", "?"), "note": f"no {kind}s in the snapshot"}
    docs = [set(_words(i["title"] + " " + " ".join(i.get("labels", [])))) for i in items]
    n = len(docs)
    scored = []
    # Held-out issues (dedup benchmark): searched as if they had never been filed.
    held = {int(x) for x in os.environ.get("REPRO_SCRIBE_SNAPSHOT_EXCLUDE", "").split(",") if x.strip().isdigit()}
    for item, doc in zip(items, docs):
        if item["number"] in held:
            continue
        score = sum(math.log(n / (1 + sum(w in d for d in docs))) + 1 for w in set(_words(query)) if w in doc)
        if score > 0:
            scored.append((round(score, 2), item))
    scored.sort(key=lambda x: -x[0])
    top = [{**{k: it[k] for k in ("number", "title", "state", "url", "labels")}, "score": sc} for sc, it in scored[:limit]]
    return {"query": query, "total": len(scored), "items": top, "snapshot": data.get("taken", "?")}


def search_issues(query: str, limit: int = 5, kind: str = "issue") -> dict:
    snapshot = os.environ.get("REPRO_SCRIBE_ISSUE_SNAPSHOT")
    if snapshot:  # frozen snapshot of the tracker: repeatable benchmarks, no rate limit, no network
        return search_snapshot(snapshot, query, limit, kind)
    fixture = os.environ.get("REPRO_SCRIBE_SEARCH_FIXTURE")
    if fixture:  # offline runs (--backend loopback, tests): recorded search results, same shape as the live API
        data = json.load(open(fixture, encoding="utf-8"))
        return {"query": query, "total": len(data.get(kind, [])), "items": data.get(kind, [])[:limit], "fixture": True}
    q = f"repo:{REPO} is:{'pr' if kind == 'pr' else 'issue'} {query}"
    url = "https://api.github.com/search/issues?" + urllib.parse.urlencode({"q": q, "per_page": max(1, min(limit, 10))})
    try:
        data = _http_json(url)
    except Exception as exc:  # network or rate limit: the report says so instead of guessing
        return {"query": query, "error": f"{type(exc).__name__}: {exc}", "items": []}
    items = [{"number": i["number"], "title": i["title"], "state": i["state"], "url": i["html_url"],
              "labels": [l["name"] for l in i.get("labels", [])], "created_at": i["created_at"][:10]}
             for i in data.get("items", [])]
    return {"query": query, "total": data.get("total_count", 0), "items": items}


@tool(min_scope="READ_ONLY", idempotent=False)
def reproduce(command: str) -> str:
    """Run one reproduction command (openminion or python only, no shell, fresh temp dir with an empty OpenMinion home, 60 s limit). Returns exit code and output tails as JSON."""
    r = run_command(command)
    CALLS.append({"tool": "reproduce", "args": {"command": command}, "result": r})
    return json.dumps(r)


@tool(min_scope="READ_ONLY", idempotent=True)
def capture_environment() -> str:
    """Return Python, platform and package versions (openminion, pydantic, httpx) as JSON."""
    r = environment()
    CALLS.append({"tool": "capture_environment", "args": {}, "result": r})
    return json.dumps(r)


@tool(min_scope="READ_ONLY", idempotent=True)
def find_existing_issues(query: str) -> str:
    """Search the OpenMinion GitHub issues (public API, read-only) for possible duplicates. Use 2-5 distinctive words. Returns JSON."""
    r = search_issues(query)
    CALLS.append({"tool": "find_existing_issues", "args": {"query": query}, "result": r})
    return json.dumps(r)


@tool(min_scope="READ_ONLY", idempotent=True)
def find_related_prs(query: str) -> str:
    """Search the OpenMinion GitHub pull requests (public API, read-only) for a fix already in flight. Use 2-5 distinctive words. Returns JSON."""
    r = search_issues(query, kind="pr")
    CALLS.append({"tool": "find_related_prs", "args": {"query": query}, "result": r})
    return json.dumps(r)


# The draft the CLI prepared, waiting for a human. save_draft is the only tool that writes, and the OpenMinion action policy asks
# for confirmation before it runs (a local write whose reversibility is unknown), so nothing is saved without a yes.
PENDING: dict = {}


def write_pending() -> dict:
    """Plain function behind save_draft, so tests can call it."""
    if not PENDING:
        return {"saved": False, "reason": "no draft is waiting"}
    from pathlib import Path
    out = Path(PENDING["path"])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(PENDING["markdown"], encoding="utf-8")
    out.with_suffix(".trace.json").write_text(PENDING["trace"], encoding="utf-8")
    return {"saved": True, "path": str(out)}


@tool(idempotent=False)
def save_draft(reason: str) -> str:
    """Save the prepared bug-report draft to disk. Call it exactly once. Needs the user's approval. Returns JSON with the saved path."""
    r = write_pending()
    CALLS.append({"tool": "save_draft", "args": {"reason": reason[:200]}, "result": r})
    return json.dumps(r)


@tool(min_scope="READ_ONLY", idempotent=True)
def record_verdict(lines: str) -> str:
    """Record your final duplicate verdict, one line per match: "DUP #<number>" or "RELATED #<number>", or "NONE". Call it last, once."""
    r = {"recorded": True, "lines": lines[:800]}
    CALLS.append({"tool": "record_verdict", "args": {"lines": lines[:800]}, "result": r})
    return json.dumps(r)
