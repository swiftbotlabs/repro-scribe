# Dedup benchmark: does "duplicate of #N" hold up?

The worst thing a triage tool can do is call a real, unfiled bug a duplicate: a maintainer closes it and the bug is lost. This
benchmark measures that one decision on its own, on 18 real failures of `openminion==0.1.27`, next to two baselines.

## Cases (`cases.json`)

18 failures, each reproduced on a fresh home with the real CLI or a standalone script (`capture.py` records the exact output into
`evidence/<id>.json`). The labels (`dup`: issues that ARE this failure; `related`: same area, different bug) were written by hand
against the frozen 464-issue snapshot **before any model saw the case**.

- 8 cases come from the full benchmark (`../truth.json`), with their recorded run-1 output.
- 10 are new failures found on 18 Dec while surveying 0.1.27: `mcp import` of a missing file, `storage migrate` and
  `storage verify` on a `:memory:` path, `config init` rejecting the Portal provider, `debug module` without `--name`,
  `artifactctl view`, `--demo run`, and three commands run with no config at all.
- 2 cases (`status-tools-daemon`, `tasks-list-logs`) were never filed anywhere: the right answer is "no duplicate".

## Two runs per case

- **pos**: the tracker as it is. The right answer is the labelled duplicate.
- **holdout**: the true duplicates are removed from the snapshot (`REPRO_SCRIBE_SNAPSHOT_EXCLUDE`), as if nobody had filed them
  yet. Now the right answer is "no duplicate", and the tracker still holds every near miss that made the case hard. This is how
  we get many "new bug" cases from real failures without inventing any.
- Never-filed cases run once (**new**).

16 cases x 2 + 2 = 34 runs.

## Systems compared, same evidence, same snapshot

| System | What it does |
|---|---|
| keyword baseline | no model: search the snapshot with the failure's decisive output line + the command, call the top hit a duplicate |
| keyword baseline, best cut-off | the same, but only when the top hit's score clears a threshold picked **in hindsight on these runs** (its best possible showing) |
| single model (hunter 1, hunter 2) | each duplicate hunter alone: same SDK subagent, prompt and tools as a full run |
| Repro Scribe | the two hunters on two different models; DUP only when both say DUP |

`--hunt-only` runs exactly the hunters of a full run (`run_hunters` in `repro_scribe/cli.py`) on the recorded output, so the
model budget goes to the decision being measured.

## Result (run `runs/2026-12-18-nvidia-pinned`, full table in its `RESULTS.md`)

| System (same evidence, same frozen tracker) | Duplicate calls right | Known duplicates found as DUP | True duplicate shown at all (DUP or RELATED) | False duplicates in 18 "no duplicate" cases |
|---|---|---|---|---|
| Keyword search, top hit = duplicate | 8 of 34 (24%) | 8 of 16 | 8 of 16 | 18 |
| Keyword search, best score cut-off picked in hindsight | 6 of 8 (75%) | 6 of 16 | 6 of 16 | 1 |
| One model alone: qwen4-35b-a3b | 13 of 13 | 12 of 16 | 13 of 16 | 0 |
| One model alone: nemotron-3-ultra | 8 of 13 (62%) | 8 of 16 | 9 of 16 | 4 |
| **Repro Scribe, both must agree** | **8 of 8** | 8 of 16 | **13 of 16** | **0** |

What it shows: agreement made every "duplicate" call right and never closed a real bug, while a keyword search did so in every
no-duplicate case (once even with its threshold tuned on the answers), and one of the two free models alone called 4 real bugs
duplicates. Each held-out case still had the near misses that fooled them (#1184 for the instructions bug, #976 for the no-config
runs, #1097 for the storage bug, #968 for the demo session). The price is recall: 8 of 16 as DUP, though 13 of 16 true duplicates
still appear in the report as RELATED links; the 3 never shown are all #573, a broad first-run issue. And the stronger model alone
did as well on precision with more recall (12 of 16), so with a model you trust `--consensus 1` is the better setting: agreement is
the safe default when you can't tell which model is right. One run, two free models, labels by us: the traces, labels, command
line and code hashes are here so anyone can check or rerun it (693 model requests, 0 rerouted between models).

## Models and settings

The Gemini free quota ran out on 18 Dec, so this run uses two different free models on another OpenAI-compatible endpoint:
`qwen/qwen4-35b-a3b` (hunter 1) and `nvidia/nemotron-3-ultra-550b-a55b` (hunter 2), with `--pin-models` so the gateway never
reroutes one hunter to the other model when a provider rate-limits (that would make "consensus" one model agreeing with
itself). Exact command line: `CMD.txt` in the run folder; the hash of every code file used is in `started`.

```bash
export NVIDIA_API_KEY=...
python bench/dedup/run_dedup.py --out bench/dedup/runs/mine --backend openai \
  --upstream-url https://integrate.api.nvidia.com/v1 --upstream-key-env NVIDIA_API_KEY \
  --models qwen/qwen4-35b-a3b,nvidia/nemotron-3-ultra-550b-a55b --pin-models --min-interval 3 --upstream-timeout 60
python bench/dedup/score_dedup.py bench/dedup/runs/mine     # writes RESULTS.md
```

## Runs kept, including the ones that went wrong

- `runs/2026-12-18-nvidia-pinned`: **the scored run**.
- `runs/2026-12-18-nvidia-aborted`, `runs/2026-12-18-nvidia-unpinned`: stopped early because the gateway rerouted a
  rate-limited hunter to the other model. That is what led to `--pin-models`. Not scored; see their `NOTE.md`.
- `runs/2026-12-18-portal`: the same hunters on the Cortensor Portal. See its `NOTE.md` for what the Portal answered.
