"""Score a dedup run against bench/dedup/cases.json, next to two baselines, and write RESULTS.md into the run dir.

  python bench/dedup/score_dedup.py bench/dedup/runs/<name>

Systems compared on the same cases and the same frozen snapshot:
- keyword baseline: no model. Search the snapshot with the failure's decisive output line + the command; call the top hit a duplicate.
- keyword baseline with a score cut-off: the same, but the top hit counts as a duplicate only when its search score clears a
  threshold. The threshold is picked in hindsight on these very runs (most right DUP calls minus wrong ones), so it is the best
  this baseline could ever do here, an upper bound rather than a fair test.
- single model: each hunter alone (its own DUP calls, before consensus).
- Repro Scribe: 2-model consensus (DUP only when both hunters say DUP).
A DUP call is right when the number is one of the case's true duplicates. In a held-out run the true duplicates are not in the
snapshot, so every DUP call there is wrong (a "false duplicate": the error that closes a real bug)."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from repro_scribe.cli import SNAPSHOT, decisive_line  # noqa: E402
from repro_scribe.tools import search_snapshot  # noqa: E402


def keyword_top1(case: dict, held: list[int]) -> tuple[dict[int, str], float]:
    ev = json.load(open(HERE / "evidence" / f"{case['id']}.json"))["result"]
    raw = ((ev.get("stderr_tail") or "") + "\n" + (ev.get("stdout_tail") or "")).strip()[-2500:]
    os.environ["REPRO_SCRIBE_SNAPSHOT_EXCLUDE"] = ",".join(map(str, held))
    hits = search_snapshot(str(SNAPSHOT), decisive_line(raw)[:300] + " " + case["shown"], 1, "issue")["items"]
    os.environ.pop("REPRO_SCRIBE_SNAPSHOT_EXCLUDE")
    return ({hits[0]["number"]: "DUP"}, hits[0]["score"]) if hits else ({}, 0.0)


def best_cutoff(kws: list[tuple[str, set, int | None, float]]) -> float:
    """Threshold on the keyword top-hit score with the most right DUP calls minus wrong ones (ties: the higher threshold)."""
    best = (float("-inf"), float("inf"))
    for t in sorted({sc for *_, sc in kws} | {float("inf")}):
        net = sum((1 if (m == "pos" and n in d) else -1) for m, d, n, sc in kws if n is not None and sc >= t)
        if (net, t) > best:
            best = (net, t)
    return best[1]


def main() -> int:
    run = Path(sys.argv[1]).resolve()
    cases = {c["id"]: c for c in json.load(open(HERE / "cases.json"))["cases"]}
    rows = [json.loads(l) for l in open(run / "results.jsonl")]
    hm = next((r["hunter_models"] for r in rows if r.get("hunter_models")), ["?", "?"])
    systems = {"keyword baseline (top hit = duplicate)": [], "keyword baseline, best score cut-off in hindsight": [],
               f"single model: hunter 1 ({hm[0]})": [], f"single model: hunter 2 ({hm[1]})": [],
               "Repro Scribe (2-model consensus)": []}
    table = ["| Case | Mode | Truth | Keyword top hit (score) | Hunter 1 | Hunter 2 | Consensus | Hunter errors |", "|---|---|---|---|---|---|---|---|"]
    kwres = {}
    for r in rows:
        c = cases[r["id"]]
        kwres[(r["id"], r["mode"])] = keyword_top1(c, r.get("held_out") or [])
    cut = best_cutoff([(r["mode"], set(cases[r["id"]]["dup"]), next(iter(kwres[(r["id"], r["mode"])][0]), None),
                        kwres[(r["id"], r["mode"])][1]) for r in rows])
    for r in rows:
        c = cases[r["id"]]
        dup = set(c["dup"])
        kw, kwscore = kwres[(r["id"], r["mode"])]
        kwcut = kw if kwscore >= cut else {}
        h = [{int(k): v for k, v in x.items()} for x in (r.get("hunters") or [{}, {}])] + [{}, {}]
        cons = {int(k): v for k, v in (r.get("consensus") or {}).items()}
        for name, calls in zip(systems, (kw, kwcut, h[0], h[1], cons)):
            systems[name].append((r["mode"], dup, {n for n, v in calls.items() if v == "DUP"}, set(calls)))
        fmt = lambda d: ", ".join(f"#{n} {v}" for n, v in sorted(d.items())) or "none"
        truth = ("dup " + ", ".join(f"#{n}" for n in sorted(dup)) if r["mode"] == "pos" else
                 "held out: none" if r["mode"] == "holdout" else "new: none")
        kwnote = f" ({kwscore:g})" if kw else ""
        herr = sum(1 for f in (r.get("step_failures") or []) if f.startswith("dup_hunter"))
        table.append(f"| {r['id']} | {r['mode']} | {truth} | {fmt(kw)}{kwnote} | {fmt(h[0])} | {fmt(h[1])} | {fmt(cons)} | {herr or ''} |")
    summ = ["| System | DUP calls right (precision) | Known duplicates found as DUP (recall) | True duplicate shown at all (DUP or RELATED) | False duplicates on held-out + new cases |",
            "|---|---|---|---|---|"]
    for name, res in systems.items():
        claims = sum(len(c) for _, _, c, _ in res)
        right = sum(len(c & d) for m, d, c, _ in res if m == "pos")
        pos = [x for x in res if x[0] == "pos"]
        found = sum(1 for _, d, c, _ in pos if c & d)
        shown = sum(1 for _, d, _, a in pos if a & d)
        neg = [x for x in res if x[0] != "pos"]
        false_neg = sum(1 for _, _, c, _ in neg if c)
        pct = f" ({100 * right / claims:.0f}%)" if claims else ""
        summ.append(f"| {name} | {right}/{claims}{pct} | {found}/{len(pos)} | {shown}/{len(pos)} | {false_neg}/{len(neg)} cases |")
    fails = sum(1 for r in rows for f in (r.get("step_failures") or []) if f.startswith("dup_hunter"))
    reqs = sum(r.get("requests") or 0 for r in rows)
    rer = sum(r.get("rerouted") or 0 for r in rows)
    text = (f"# Dedup benchmark: {run.name}\n\n{len(rows)} runs over {len(cases)} real failures "
            f"({sum(1 for r in rows if r['mode'] == 'pos')} with the duplicate in the tracker, "
            f"{sum(1 for r in rows if r['mode'] == 'holdout')} held out, {sum(1 for r in rows if r['mode'] == 'new')} never filed).\n\n"
            + "\n".join(summ) + f"\n\nKeyword cut-off picked in hindsight: score >= {cut:g}.\n\nModel requests: {reqs}; rerouted to the other model by the gateway: {rer}; "
            f"failed hunter tries (retried in a fresh session): {fails}.\n\n" + "\n".join(table) + "\n")
    (run / "RESULTS.md").write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
