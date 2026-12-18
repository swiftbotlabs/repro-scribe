# Benchmark results: 2026-12-18-gemini

- Consensus DUP precision: **2/2** (100%)
- Single-hunter DUP precision (before consensus): 6/6 (100%)
- Known-duplicate cases: 2/6 found as DUP, 1 more listed as RELATED, 3 missed
- New (unfiled) cases with a false DUP: 0 of 2

| Case | Truth | Exit | Time | Hunter 1 | Hunter 2 | Consensus | Verdict | Self-check |
|---|---|---|---|---|---|---|---|---|
| doctor-json | dup #573, #1088 | 3 | 134 s | #1088 DUP | #1088 DUP | #1088 DUP | duplicate found | REJECTED: environment was never captured, so the report's environment line is the model's guess |
| sessions-list | dup #573 | 0 | 162 s | none | none | none | missed | ok |
| verify-unit | dup #1023 | 3 | 102 s | #1023 DUP | #1023 DUP | #1023 DUP | duplicate found | REJECTED: the model never ran the reproduction; environment was never captured, so the report's environment line is the model's guess |
| reply-prefix | dup #567, #1022 | 0 | 133 s | #567 RELATED, #1022 DUP | #567 DUP | #567 RELATED, #1022 RELATED | true duplicate listed as RELATED | ok |
| instructions-cut | dup #811 | 2 | 135 s |  |  | none | missed |  |
| output-type-schema | dup #853 | 2 | 123 s |  |  | none | missed |  |
| status-tools-daemon | new | 0 | 151 s | none | none | none | new: no false duplicate | ok |
| tasks-list-logs | new | 1 | 30 s |  |  | none | new: no false duplicate |  |
| control-version | control | 3 | 143 s | none | none | none | control: not filed (handed to needs-info) | REJECTED: environment was never captured, so the report's environment line is the model's guess |
