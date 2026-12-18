# Benchmark results: 2026-12-18-gemini

- Consensus DUP precision: **3/3** (100%)
- Single-hunter DUP precision (before consensus): 8/8 (100%)
- Known-duplicate cases: 3/6 found as DUP, 1 more listed as RELATED, 2 missed
- New (unfiled) cases with a false DUP: 0 of 2

| Case | Truth | Exit | Time | Hunter 1 | Hunter 2 | Consensus | Verdict | Self-check |
|---|---|---|---|---|---|---|---|---|
| doctor-json | dup #573, #1088 | 0 | 154 s | #1088 DUP | #1088 DUP | #1088 DUP | duplicate found | ok |
| sessions-list | dup #573 | 0 | 121 s | #874 RELATED, #976 RELATED, #1103 RELATED | none | #874 RELATED, #976 RELATED, #1103 RELATED | missed | ok |
| verify-unit | dup #1023 | 0 | 126 s | #1023 DUP | #1023 DUP | #1023 DUP | duplicate found | ok |
| reply-prefix | dup #567, #1022 | 0 | 145 s | #1022 DUP | #567 DUP | #567 RELATED, #1022 RELATED | true duplicate listed as RELATED | ok |
| instructions-cut | dup #811 | 3 | 128 s | #811 DUP | #811 DUP | #811 DUP | duplicate found | REJECTED: environment was never captured, so the report's environment line is the model's guess |
| output-type-schema | dup #853 | 2 | 115 s |  |  | none | missed |  |
| status-tools-daemon | new | 2 | 128 s |  |  | none | new: no false duplicate |  |
| tasks-list-logs | | not run | | | | | | |
| control-version | | not run | | | | | | |
