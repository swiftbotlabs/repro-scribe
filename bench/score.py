"""Score a benchmark run against bench/truth.json and write RESULTS.md next to results.jsonl.

  python bench/score.py bench/runs/<name>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main() -> int:
    run = Path(sys.argv[1]).resolve()
    truth = {c["id"]: c for c in json.load(open(HERE / "truth.json"))["cases"]}
    rows = {}
    for line in open(run / "results.jsonl", encoding="utf-8"):
        r = json.loads(line)
        rows[r["id"]] = r   # last attempt line per case wins
    cons_claims = cons_ok = hunt_claims = hunt_ok = 0
    found = related_only = missed = 0
    lines = ["| Case | Truth | Exit | Time | Hunter 1 | Hunter 2 | Consensus | Verdict | Hunter errors | Self-check |", "|---|---|---|---|---|---|---|---|---|---|"]
    for cid, case in truth.items():
        r = rows.get(cid)
        if not r:
            lines.append(f"| {cid} | | not run | | | | | | | |")
            continue
        dup, rel = set(case["dup"]), set(case["related"])
        cons = {int(k): v for k, v in (r.get("consensus") or {}).items()}
        hunters = [{int(k): v for k, v in h.items()} for h in (r.get("hunters") or [])]
        for n, v in cons.items():
            if v == "DUP":
                cons_claims += 1
                cons_ok += n in dup
        for h in hunters:
            for n, v in h.items():
                if v == "DUP":
                    hunt_claims += 1
                    hunt_ok += n in dup
        if case.get("control"):
            skipped = "transfer_to_needs_info" in (r.get("model_skipped") or [])
            how = ("model handed to needs-info; no peer reply came back, so plain Python ran the peer" if skipped and r.get("handoff") else
                   "needs-info questions written; the model skipped the handoff, so plain Python ran the peer" if skipped else
                   "model handed to needs-info" if r.get("handoff") else "no questions")
            verdict = (f"control: correctly says not reproduced ({how})" if r.get("reproduced") is False
                       else f"control: WRONG, says reproduced={r.get('reproduced')}")
        elif dup:
            if any(v == "DUP" and n in dup for n, v in cons.items()):
                verdict, found = "duplicate found", found + 1
            elif any(n in dup for n in cons):
                verdict, related_only = "true duplicate listed as RELATED", related_only + 1
            else:
                verdict, missed = "missed", missed + 1
        else:
            verdict = "new: no false duplicate" if not any(v == "DUP" for v in cons.values()) else "new: FALSE duplicate"
        wrong = [n for n, v in cons.items() if v == "DUP" and n not in dup]
        if wrong:
            verdict += f" (wrong DUP {wrong})"
        fmt = lambda d: ", ".join(f"#{n} {v}" for n, v in sorted(d.items())) or "none"
        truth_s = ("dup " + ", ".join(f"#{n}" for n in sorted(dup))) if dup else ("control" if case.get("control") else "new")
        herr = sum(1 for f in (r.get("step_failures") or []) if f.startswith("dup_hunter")) or ""
        check = "REJECTED: " + "; ".join(r.get("checks") or []) if r.get("rejected") else ("ok" if r.get("checks") else "")
        lines.append(f"| {cid} | {truth_s} | {r['exit']} | {r['seconds']:.0f} s | {fmt(hunters[0]) if hunters else ''} | "
                     f"{fmt(hunters[1]) if len(hunters) > 1 else ''} | {fmt(cons)} | {verdict} | {herr} | {check} |")
    with_dup = sum(1 for c in truth.values() if c["dup"])
    summary = [
        f"- Consensus DUP precision: **{cons_ok}/{cons_claims}**" + (f" ({100 * cons_ok / cons_claims:.0f}%)" if cons_claims else ""),
        f"- Single-hunter DUP precision (before consensus): {hunt_ok}/{hunt_claims}" + (f" ({100 * hunt_ok / hunt_claims:.0f}%)" if hunt_claims else ""),
        f"- Known-duplicate cases: {found}/{with_dup} found as DUP, {related_only} more listed as RELATED, {missed} missed",
        f"- New (unfiled) cases with a false DUP: {sum(1 for c in truth.values() if not c['dup'] and not c.get('control') and any(v == 'DUP' for v in (rows.get(c['id'], {}).get('consensus') or {}).values()))}"
        f" of {sum(1 for c in truth.values() if not c['dup'] and not c.get('control'))}",
    ]
    done = [rows[c] for c in truth if c in rows]
    # run-1 code logged "dup_hunter_N: ..." (one try, gave up); later code logs "dup_hunter_N try k/3: ..."
    hfails = [f for r in done for f in (r.get("step_failures") or []) if f.startswith("dup_hunter")]
    hf = sum(1 for f in hfails if " try " not in f.split(":")[0] or "try 3/3" in f)
    htries = sum(1 for f in hfails if " try " in f.split(":")[0])
    inv = sum(1 for r in done for f in (r.get("step_failures") or []) if f.startswith("investigator"))
    wr = sum(len(r.get("writer_retries") or []) for r in done)
    skipped = sum(1 for r in done if r.get("model_skipped"))
    retried = sum(1 for r in done if len(r.get("attempts") or []) > 1)
    summary += [
        f"- Hunter turns that ended in a provider error after every try: {hf} of {2 * len(done)} (a verdict recorded before the error "
        f"still counts; otherwise that hunter votes for nothing)"
        + (f" ({htries} failed tries were retried in a fresh session)" if htries else ""),
        f"- Investigator turns that ended in a provider error (evidence then captured by plain Python): {inv}; "
        f"cases where the model skipped a required tool (backfilled): {skipped}",
        f"- Writer retries in a fresh session: {wr}; whole cases re-run: {retried}; reports rejected by the self-check: "
        f"{sum(1 for r in done if r.get('rejected'))}",
    ]
    out = run / "RESULTS.md"
    out.write_text("# Benchmark results: " + run.name + "\n\n" + "\n".join(summary) + "\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    print(out.read_text())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
