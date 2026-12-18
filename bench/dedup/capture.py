"""Capture the real output of every dedup case with the same `run_command` the investigator's `reproduce` tool uses
(fresh temp dir, empty OpenMinion home, no shell). Writes bench/dedup/evidence/<id>.json. Run once; the benchmark reads them."""
import json
import sys
from pathlib import Path

from repro_scribe.tools import environment, run_command

HERE = Path(__file__).resolve().parent
cases = json.load(open(HERE / "cases.json"))["cases"]
out = HERE / "evidence"
out.mkdir(exist_ok=True)
env = environment()
for c in cases:
    if c.get("evidence_from"):          # the 8 original failures: reuse run 1's reproduce result, as recorded
        run1 = HERE.parent / "runs" / "2026-12-18-gemini"
        tr = next(p for p in (run1 / f"{c['evidence_from']}.trace.json", run1 / f"{c['evidence_from']}.REJECTED.trace.json") if p.exists())
        r = [x["result"] for x in json.load(open(tr))["calls"] if x["tool"] == "reproduce"][-1]
        (out / f"{c['id']}.json").write_text(json.dumps({"id": c["id"], "run": r.get("command"), "result": r,
                                                         "from": str(tr.relative_to(HERE.parent))}, indent=1))
        print(c["id"], r.get("exit_code"), "(from run 1)")
        continue
    r = run_command(c["run"].replace("bench/cases/", str(HERE.parent / "cases") + "/"))
    rec = {"id": c["id"], "run": c["run"], "result": r, "environment": env}
    (out / f"{c['id']}.json").write_text(json.dumps(rec, indent=1))
    print(c["id"], r.get("exit_code"), (r.get("stderr_tail") or r.get("stdout_tail") or "").strip().splitlines()[-1:])
