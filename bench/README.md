# Benchmark: Repro Scribe on 9 real OpenMinion failures

What it measures: does Repro Scribe reproduce a real failure on a clean install, and when it says "duplicate of #N", is that right?

## Cases (`truth.json`)

Nine commands, all run against `openminion==0.1.27` on a fresh home. Each one was reproduced by hand first.

| Case | Command | Known issue(s) it duplicates | Kind |
|---|---|---|---|
| doctor-json | `openminion doctor --json` | #573, #1088 | filed by others |
| sessions-list | `openminion sessions list` | #573 | filed by others |
| verify-unit | `openminion verify` | #1023 | filed by others |
| reply-prefix | `python bench/cases/reply_prefix.py` | #567, #1022 | filed by others |
| instructions-cut | `python bench/cases/instructions_cut.py` | #811 | filed by us in Nov |
| output-type-schema | `python bench/cases/output_type_schema.py` | #853 | filed by others |
| status-tools-daemon | `python bench/cases/status_tools_daemon.py` | none (new) | **not filed anywhere** |
| tasks-list-logs | `python bench/cases/list_info_logs.py` | none (new, related to #882) | **not filed anywhere** |
| control-version | `openminion version --json` | none: this command works | control |

The scripts in `cases/` are standalone repros: each exits 1 when the bug is present. The SDK cases talk to a local loopback model
(no key), so they fail the same way on every machine.

"Duplicate" truth was labelled by hand against a frozen snapshot of all 464 OpenMinion issues taken on 18 Dec 2026
(`repro_scribe/fixtures/openminion-issues-2026-12-18.json`, from the public issue list). Every case runs with
`--issues-snapshot bundled`, so the search sees the same tracker every time and no GitHub rate limit gets in the way.

## How to run it

```bash
export GEMINI_API_KEY=...        # free tier
python bench/run_bench.py --out bench/runs/mine --backend openai \
  --upstream-url https://generativelanguage.googleapis.com/v1beta/openai --upstream-key-env GEMINI_API_KEY \
  --models gemini-flash-lite-latest,gemini-3.1-flash-lite --min-interval 4
python bench/score.py bench/runs/mine          # writes bench/runs/mine/RESULTS.md
```

Run 3 used two free models on NVIDIA's OpenAI-compatible endpoint instead, with each hunter pinned to its own model (exact command:
`runs/2026-12-18-nvidia-full/CMD.txt`):

```bash
python bench/run_bench.py --out bench/runs/mine --attempts 2 --backend openai --upstream-url https://integrate.api.nvidia.com/v1 \
  --upstream-key-env NVIDIA_API_KEY --models qwen/qwen4-35b-a3b,nvidia/nemotron-3-ultra-550b-a55b --pin-models \
  --min-interval 3 --upstream-timeout 60 --timeout 900
```

Each case is a normal `repro-scribe` run with `--consensus 2` (one duplicate hunter per model; a match is a duplicate only when both
hunters say so). A case whose run ends in a provider error or timeout is re-run up to 3 times; every try's log is kept.

## What counts

- **Consensus DUP precision**: of the issues the final report calls a duplicate, how many are really duplicates. This is the number
  that matters to a maintainer: a wrong "duplicate" closes a real bug.
- **Single-hunter precision**: the same, for each hunter alone, before consensus.
- **Known duplicates found**: recall. A true duplicate listed only as RELATED is reported separately.
- **New cases**: a false DUP on a bug nobody filed is the worst outcome.
- **Self-check rejections and failures**: how often the run hit a provider error, a model that skipped a tool, or a report that
  claimed more than the tools showed. All are counted, none are dropped.

## Honest notes

- The code was hardened during development runs on the same cases (`runs/dev-2026-12-18-*`, kept for reference): retries,
  backfilling skipped tools, the handoff gate. The search was not tuned per case. Run 1 and run 2 are reported in full.
- Run 2 used the final code: hunter retries in a fresh session, needs-info questions when the model forgets the handoff, and the
  environment line passed to the writer. Those changes came from run 1's failures.
- Free-tier Gemini through its OpenAI-compatible endpoint is flaky with OpenMinion's tool calls (finding F14). That is why the
  benchmark counts provider errors instead of hiding them.
- Run 3 is the complete run on the final code. Run 1 and run 3 used different models (the Gemini quota was gone), so the
  before/after on the three rejected cases mixes a code change with a model change; the self-check did not change.
