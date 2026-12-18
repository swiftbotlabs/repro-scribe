"""Dedup benchmark: run only the duplicate hunters (the same SDK subagents, prompt, tools and 2-model consensus as a full run)
on each case's recorded failure output, twice: as is ("pos": the duplicate is in the tracker) and held out ("holdout": the true
duplicates are removed from the snapshot, so the right answer is "no duplicate"). Cases with no duplicate run once ("new").

  python bench/dedup/run_dedup.py --out bench/dedup/runs/<name> [repro-scribe model args...]
Resumable: finished (case, mode) pairs in results.jsonl are skipped."""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def _text(b) -> str:
    return b.decode("utf-8", "replace") if isinstance(b, bytes) else (b or "")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--only", default="")
    a, extra = ap.parse_known_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    done = set()
    if (out / "results.jsonl").exists():
        done = {(r["id"], r["mode"]) for r in map(json.loads, open(out / "results.jsonl"))}
    only = set(filter(None, a.only.split(",")))
    for c in json.load(open(HERE / "cases.json"))["cases"]:
        if only and c["id"] not in only:
            continue
        modes = [("pos", []), ("holdout", c["dup"])] if c["dup"] else [("new", [])]
        for mode, held in modes:
            if (c["id"], mode) in done:
                continue
            trace = out / f"{c['id']}.{mode}.json"
            env = {**os.environ, "REPRO_SCRIBE_SNAPSHOT_EXCLUDE": ",".join(map(str, held))}
            cmd = [sys.executable, "-m", "repro_scribe.cli", "--hunt-only", str(HERE / "evidence" / f"{c['id']}.json"),
                   "--command", c["shown"], "--note", c["note"], "--issues-snapshot", "bundled", "--consensus", "2", "--again",
                   "--quiet", "--memory", str(out / "memory.json"), "--out", str(trace), "--ledger", str(out / "ledger.jsonl"), *extra]
            try:
                p = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=3600)
                so, se, code = p.stdout, p.stderr, p.returncode
            except subprocess.TimeoutExpired as exc:  # a stuck provider: record it and go on to the next case
                so, se, code = _text(exc.stdout), _text(exc.stderr), "timeout-3600s"
            (out / f"{c['id']}.{mode}.log").write_text(so[-4000:] + "\n--- stderr ---\n" + se[-4000:])
            rec = {"id": c["id"], "mode": mode, "held_out": held, "exit": code}
            if trace.exists():
                rec.update(json.load(open(trace)))
            with open(out / "results.jsonl", "a") as f:
                f.write(json.dumps(rec) + "\n")
            print(json.dumps({k: rec.get(k) for k in ("id", "mode", "exit", "hunters", "consensus", "seconds")}), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
