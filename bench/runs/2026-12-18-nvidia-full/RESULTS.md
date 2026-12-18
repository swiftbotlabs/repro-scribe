# Benchmark results: 2026-12-18-nvidia-full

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
