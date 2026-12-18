"""Offline tests for v0.3 additions: venv-safe program lookup, cleanup of processes a repro leaves behind, the frozen issue
snapshot search, and the ground-truth file the benchmark scores against. No model, no network."""
import json
import os
import subprocess
import sys
from pathlib import Path

from repro_scribe import tools

ROOT = Path(__file__).resolve().parents[1]
SNAPSHOT = ROOT / "repro_scribe" / "fixtures" / "openminion-issues-2026-12-18.json"


def test_openminion_resolves_without_an_activated_venv(monkeypatch):
    # Calling .venv/bin/pytest directly leaves the venv's bin off PATH; reproduce must still find this venv's openminion.
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    exe = tools.resolve_program("openminion")
    assert os.path.dirname(exe) == os.path.dirname(sys.executable) and os.path.exists(exe)
    r = tools.run_command("openminion version --json", timeout_s=60)
    assert r["exit_code"] == 0 and '"version"' in r["stdout_tail"]


def test_processes_left_in_the_repro_dir_are_stopped_and_reported():
    # A command that starts a background process naming its temp dir, then exits: the result says so and the process is gone.
    code = ("import subprocess,sys,os; subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)',os.getcwd()],"
            "start_new_session=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); print('started')")
    r = tools.run_command(f'python -c "{code}"', timeout_s=30)
    assert r["exit_code"] == 0 and r.get("left_running_after_exit") == 1


def test_snapshot_search_ranks_the_matching_issue_first():
    r = tools.search_snapshot(str(SNAPSHOT), "verify unit tests directory not found")
    assert r["items"][0]["number"] == 1023 and r["snapshot"] == "2026-12-18"
    assert tools.search_snapshot(str(SNAPSHOT), "output_type schema model")["items"][0]["number"] == 853
    assert tools.search_snapshot(str(SNAPSHOT), "zzzz qqqq")["items"] == []


def test_snapshot_has_every_issue_once_and_truth_points_into_it():
    data = json.load(open(SNAPSHOT))
    numbers = [i["number"] for i in data["issue"]]
    assert len(numbers) == 464 == len(set(numbers))
    truth = json.load(open(ROOT / "bench" / "truth.json"))["cases"]
    assert 5 <= len(truth) <= 12
    for case in truth:
        assert set(case["dup"]) | set(case["related"]) <= set(numbers), case["id"]
        if case["command"].startswith("python bench/"):
            assert (ROOT / case["command"].split(" ", 1)[1]).exists()


def test_search_tool_uses_the_snapshot_when_set(monkeypatch):
    monkeypatch.setenv("REPRO_SCRIBE_ISSUE_SNAPSHOT", str(SNAPSHOT))
    monkeypatch.delenv("REPRO_SCRIBE_SEARCH_FIXTURE", raising=False)
    assert tools.search_issues("result.text prefixed openminion")["items"][0]["number"] == 1022
    assert tools.search_issues("anything", kind="pr")["items"] == []


def test_needs_info_handoff_is_approved_only_when_the_command_did_not_fail():
    from repro_scribe.cli import gate_handoff
    tools.CALLS[:] = [{"tool": "reproduce", "args": {}, "result": {"exit_code": 2}}]
    assert gate_handoff()("transfer_to_needs_info", {}, "a1") is False
    tools.CALLS[:] = [{"tool": "reproduce", "args": {}, "result": {"exit_code": 0}}]
    assert gate_handoff()("transfer_to_needs_info", {}, "a2") is True
    assert gate_handoff()("save_draft", {}, "a3") is False
    tools.CALLS[:] = []
    assert gate_handoff()("transfer_to_needs_info", {}, "a4") is False   # no evidence yet: no handoff


def test_gateway_runs_standalone_and_logs_each_request(tmp_path):
    """`repro-scribe-gateway` is usable on its own: start it, send one OpenAI-style request, stop it, read the ledger."""
    import json
    import signal
    import subprocess
    import sys
    import urllib.request
    ledger = tmp_path / "gw.ledger.jsonl"
    p = subprocess.Popen([sys.executable, "-m", "repro_scribe.gateway", "--upstream", "loopback", "--port", "0",
                          "--models", "gemma4,oss-20b", "--ledger", str(ledger)], stdout=subprocess.PIPE, text=True)
    try:
        line = p.stdout.readline()
        base = line.split()[2]
        assert base.startswith("http://127.0.0.1:") and base.endswith("/v1")
        body = {"model": "gemma4", "messages": [{"role": "user", "content": "hello"}]}
        req = urllib.request.Request(base + "/chat/completions", data=json.dumps(body).encode(),
                                     headers={"content-type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            assert r.status == 200
            assert json.loads(r.read())["choices"][0]["message"]
    finally:
        p.send_signal(signal.SIGINT)
        out, _ = p.communicate(timeout=30)
    assert json.loads(out)["requests"] == 1
    entry = json.loads(ledger.read_text().splitlines()[0])
    assert entry["status"] == 200 and entry["served"] == "gemma4"
    assert "hello" not in ledger.read_text()          # the ledger never stores message text


def test_held_out_issues_are_never_returned(monkeypatch):
    """Dedup benchmark hold-out: an excluded issue must vanish from every search, so 'no duplicate' is the right answer."""
    from repro_scribe.cli import SNAPSHOT
    from repro_scribe.tools import search_snapshot
    q = "openminion verify unit fails pip tests directory"
    assert search_snapshot(str(SNAPSHOT), q, 5, "issue")["items"][0]["number"] == 1023
    monkeypatch.setenv("REPRO_SCRIBE_SNAPSHOT_EXCLUDE", "1023")
    assert 1023 not in [i["number"] for i in search_snapshot(str(SNAPSHOT), q, 50, "issue")["items"]]


def test_hunt_only_runs_the_hunters_on_recorded_evidence(tmp_path, monkeypatch):
    """--hunt-only: the same hunter subagents on a recorded reproduce result, verdicts written as JSON (offline model)."""
    import json
    from pathlib import Path
    from repro_scribe import cli
    ev = Path(__file__).resolve().parents[1] / "bench" / "dedup" / "evidence" / "mcp-import-missing.json"
    out = tmp_path / "hunt.json"
    monkeypatch.setenv("REPRO_SCRIBE_SNAPSHOT_EXCLUDE", "754")
    monkeypatch.setenv("REPRO_SCRIBE_ISSUE_SNAPSHOT", str(cli.SNAPSHOT))   # --issues-snapshot sets it; undone after the test
    code = cli.main(["--backend", "loopback", "--consensus", "2", "--issues-snapshot", "bundled", "--again", "--quiet",
                     "--hunt-only", str(ev), "--command", "openminion mcp import --from missing.json", "--note", "n",
                     "--out", str(out), "--memory", str(tmp_path / "m.json"), "--home", str(tmp_path / "home")])
    assert code == 0
    data = json.loads(out.read_text())
    assert len(data["hunters"]) == 2 and data["excluded"] == "754"
    assert data["searches"] and "FileNotFoundError" in data["decisive"]
    assert "754" not in json.dumps(data["consensus"])


def test_writer_request_stays_under_the_sdk_limit():
    """OpenMinion 0.1.27 refuses a new task request over 12,000 characters (F15): the writer budget must stay below it."""
    from repro_scribe import cli
    assert cli.WRITER_BUDGET <= 11500


def test_pinned_router_never_reroutes():
    """--pin-models: a request stays on its own model even when that model is failing, so consensus hunters stay independent."""
    from repro_scribe.gateway import Router
    r = Router(["a", "b"], pin=True)
    for _ in range(5):
        r.record("a", False, 1.0, "429")
    assert r.plan("a", 4) == ["a", "a", "a", "a"]
    assert Router(["a", "b"]).plan("a", 2) == ["a", "b"]
