"""Run Repro Scribe on every case in bench/truth.json with a real model and score the duplicate verdicts.

  python bench/run_bench.py --out bench/runs/<name> [--only id,id] [--consensus 2] [extra repro-scribe args...]

Each case runs in its own process (fresh tool log), with the frozen issue snapshot, so a rerun searches the same tracker.
Scores: a DUP claim is correct if the number is in the case's `dup` list; RELATED claims are not scored as DUP.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    ap.add_argument("--consensus", default="2")
    ap.add_argument("--timeout", default="420")
    ap.add_argument("--attempts", type=int, default=3, help="re-run a case after a provider error/timeout (exit 1/4); every attempt is logged")
    a, extra = ap.parse_known_args()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    truth = json.load(open(HERE / "truth.json"))["cases"]
    only = set(filter(None, a.only.split(",")))
    for case in truth:
        if only and case["id"] not in only:
            continue
        cmd = case["command"]
        if cmd.startswith("python bench/"):
            cmd = "python " + str(ROOT / cmd.split(" ", 1)[1])
        argv = [sys.executable, "-m", "repro_scribe.cli", "--command", cmd, "--note", case["note"], "--approve", "yes", "--again",
                "--issues-snapshot", "bundled", "--consensus", a.consensus, "--timeout", a.timeout, "--quiet",
                "--memory", str(out / "memory.bundle.json"), "--out", str(out / f"{case['id']}.md"), *extra]
        tries = []
        for attempt in range(1, a.attempts + 1):
            t0 = time.monotonic()
            p = subprocess.run(argv, capture_output=True, text=True, cwd=ROOT)
            secs = round(time.monotonic() - t0, 1)
            (out / f"{case['id']}.try{attempt}.log").write_text(p.stdout[-20000:] + "\n--- stderr ---\n" + p.stderr[-20000:], encoding="utf-8")
            err = next((l for l in p.stderr.splitlines() if "provider error" in l or "timed out" in l), "")
            tries.append({"exit": p.returncode, "seconds": secs, "error": err[:200]})
            if p.returncode not in (1, 4):
                break
        row = {"id": case["id"], "exit": p.returncode, "seconds": secs, "attempts": tries}
        trace = next((t for t in (out / f"{case['id']}.trace.json", out / f"{case['id']}.REJECTED.trace.json",
                                  out / f"{case['id']}.FAILED.trace.json") if t.exists()), None)
        if trace:
            tr = json.load(open(trace))
            row.update(consensus=tr.get("consensus", {}), hunters=tr.get("hunter_verdicts", []), checks=tr.get("checks"),
                       handoff=tr.get("handoff_used"), rejected="REJECTED" in trace.name, failed="FAILED" in trace.name,
                       model_skipped=tr.get("model_skipped"), step_failures=tr.get("step_failures"), writer_retries=tr.get("writer_retries"),
                       reproduced=tr.get("report", {}).get("reproduced"), searches=[c["args"].get("query") for c in tr.get("calls", [])
                                                                                    if c["tool"] in ("find_existing_issues", "find_related_prs")])
        with open(out / "results.jsonl", "a", encoding="utf-8") as fh:
            fh.write(json.dumps(row) + "\n")
        print(json.dumps(row), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
