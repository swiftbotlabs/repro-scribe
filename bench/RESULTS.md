# Benchmark results

Method, cases and how to rerun: [README.md](README.md). Raw traces, logs and model ledgers for every run: [runs/](runs/).

## Run 3: 18 Dec 2026, final code, all 9 cases (qwen/qwen4-35b-a3b + nvidia/nemotron-3-ultra-550b-a55b, pinned), --consensus 2

Free models on NVIDIA's OpenAI-compatible endpoint (the Gemini free quota was spent by then). `--pin-models` keeps each hunter on
its own model, so the two votes stay independent. Code: sha256 of every source file in
[runs/2026-12-18-nvidia-full/started](runs/2026-12-18-nvidia-full/started); command line in
[CMD.txt](runs/2026-12-18-nvidia-full/CMD.txt). 216 min, 309 model requests (161 attempts answered 429 and 85 timed out, retried on the same
model; 11 requests still failed after every attempt and were caught by the step retries counted below).

- Consensus DUP precision: **4/4** (100%)
- Single-hunter DUP precision (before consensus): 10/10 (100%)
- Known-duplicate cases: 4/6 found as DUP, 1 more listed as RELATED, 1 missed
- New (unfiled) cases with a false DUP: 0 of 2
- Hunter turns that ended in a provider error after every try: 0 of 18 (a verdict recorded before the error still counts; otherwise that hunter votes for nothing) (5 failed tries were retried in a fresh session)
- Investigator turns that ended in a provider error (evidence then captured by plain Python): 1; cases where the model skipped a required tool (backfilled): 5
- Writer retries in a fresh session: 2; whole cases re-run: 0; reports rejected by the self-check: 0

| Case | Truth | Exit | Time | Hunter 1 | Hunter 2 | Consensus | Verdict | Hunter errors | Self-check |
|---|---|---|---|---|---|---|---|---|---|
| doctor-json | dup #573, #1088 | 0 | 781 s | #882 RELATED, #1088 DUP | #882 RELATED, #1088 DUP | #882 RELATED, #1088 DUP | duplicate found |  | ok |
| sessions-list | dup #573 | 0 | 796 s | #1103 RELATED | none | #1103 RELATED | missed |  | ok |
| verify-unit | dup #1023 | 0 | 1231 s | #1023 DUP | #1023 DUP | #1023 DUP | duplicate found |  | ok |
| reply-prefix | dup #567, #1022 | 0 | 1066 s | #567 DUP, #1022 DUP | #567 RELATED, #1022 DUP | #567 RELATED, #1022 DUP | duplicate found |  | ok |
| instructions-cut | dup #811 | 0 | 691 s | #811 DUP, #1184 RELATED | #811 DUP, #1184 RELATED | #811 DUP, #1184 RELATED | duplicate found |  | ok |
| output-type-schema | dup #853 | 0 | 1095 s | #853 DUP | none | #853 RELATED | true duplicate listed as RELATED |  | ok |
| status-tools-daemon | new | 0 | 1597 s | none | #591 RELATED, #603 RELATED, #1255 RELATED | #591 RELATED, #603 RELATED, #1255 RELATED | new: no false duplicate | 2 | ok |
| tasks-list-logs | new | 0 | 3891 s | #882 RELATED, #1088 RELATED | #882 RELATED | #882 RELATED, #1088 RELATED | new: no false duplicate | 2 | ok |
| control-version | control | 0 | 1828 s | #1088 RELATED | none | #1088 RELATED | control: correctly says not reproduced (model handed to needs-info; no peer reply came back, so plain Python ran the peer) | 1 | ok |

The three reports run 1 rejected (status-tools-daemon, tasks-list-logs, control-version) all pass the unchanged self-check now,
with no duplicate claimed. The 18-case dedup benchmark with hold-outs and baselines: [dedup/README.md](dedup/README.md).

## Run 1: 18 Dec 2026, Gemini free tier (gemini-flash-lite-latest + gemini-3.1-flash-lite), --consensus 2, all 9 cases

Code: the sha256 of every source file is in [runs/2026-12-18-gemini/started](runs/2026-12-18-gemini/started) (before the hunter retry, needs-info fallback and environment-line changes).

- Consensus DUP precision: **3/3** (100%)
- Single-hunter DUP precision (before consensus): 8/9 (89%)
- Known-duplicate cases: 3/6 found as DUP, 1 more listed as RELATED, 2 missed
- New (unfiled) cases with a false DUP: 0 of 2
- Hunter turns that ended in a provider error after every try: 6 of 18 (a verdict recorded before the error still counts; otherwise that hunter votes for nothing)
- Investigator turns that ended in a provider error (evidence then captured by plain Python): 4; cases where the model skipped a required tool (backfilled): 3
- Writer retries in a fresh session: 2; whole cases re-run: 0; reports rejected by the self-check: 3

| Case | Truth | Exit | Time | Hunter 1 | Hunter 2 | Consensus | Verdict | Hunter errors | Self-check |
|---|---|---|---|---|---|---|---|---|---|
| doctor-json | dup #573, #1088 | 0 | 136 s | #1088 DUP | #1088 DUP | #1088 DUP | duplicate found |  | ok |
| sessions-list | dup #573 | 0 | 242 s | none | none | none | missed |  | ok |
| verify-unit | dup #1023 | 0 | 128 s | #1023 DUP | #1023 DUP | #1023 DUP | duplicate found |  | ok |
| reply-prefix | dup #567, #1022 | 0 | 337 s | #567 DUP | #567 RELATED, #1022 DUP | #567 RELATED, #1022 RELATED | true duplicate listed as RELATED |  | ok |
| instructions-cut | dup #811 | 0 | 336 s | #811 DUP | #811 DUP | #811 DUP | duplicate found |  | ok |
| output-type-schema | dup #853 | 0 | 270 s | #803 RELATED, #1170 RELATED, #1171 RELATED | #1171 DUP | #803 RELATED, #1170 RELATED, #1171 RELATED | missed | 1 | ok |
| status-tools-daemon | new | 3 | 299 s | none | none | none | new: no false duplicate | 2 | REJECTED: environment says something other than openminion 0.1.27 (from capture_environment); duplicate #1255 was not confirmed by the duplicate hunter |
| tasks-list-logs | new | 3 | 312 s | none | none | none | new: no false duplicate | 1 | REJECTED: duplicate #882 was not confirmed by the duplicate hunter |
| control-version | control | 3 | 548 s | none | none | none | control: correctly says not reproduced (no questions) | 2 | REJECTED: environment says something other than openminion 0.1.27 (from capture_environment); duplicate #1088 was not confirmed by the duplicate hunter |

## Run 2: stopped by the free-tier daily quota

Final code, same models. After 1 case (doctor-json: #1088 DUP by both hunters, report saved) every request answered 429 from 10:18 UTC. Kept as is: [runs/2026-12-18-gemini-run2-stopped/](runs/2026-12-18-gemini-run2-stopped/).

## Rerun of the 3 rejected cases: stopped by the free-tier quota

Final code, gemini-3.5-flash + gemini-flash-latest. The first case ended in HTTP 429 on both tries (45 requests, 11 answered); no
dedup result can be read from it. Details: [runs/2026-12-18-rerun-rejected/NOTE.md](runs/2026-12-18-rerun-rejected/NOTE.md).
