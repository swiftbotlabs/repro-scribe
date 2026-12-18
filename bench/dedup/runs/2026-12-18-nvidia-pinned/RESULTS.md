# Dedup benchmark: 2026-12-18-nvidia-pinned

34 runs over 18 real failures (16 with the duplicate in the tracker, 16 held out, 2 never filed).

| System | DUP calls right (precision) | Known duplicates found as DUP (recall) | True duplicate shown at all (DUP or RELATED) | False duplicates on held-out + new cases |
|---|---|---|---|---|
| keyword baseline (top hit = duplicate) | 8/34 (24%) | 8/16 | 8/16 | 18/18 cases |
| keyword baseline, best score cut-off in hindsight | 6/8 (75%) | 6/16 | 6/16 | 1/18 cases |
| single model: hunter 1 (qwen/qwen4-35b-a3b) | 13/13 (100%) | 12/16 | 13/16 | 0/18 cases |
| single model: hunter 2 (nvidia/nemotron-3-ultra-550b-a55b) | 8/13 (62%) | 8/16 | 9/16 | 4/18 cases |
| Repro Scribe (2-model consensus) | 8/8 (100%) | 8/16 | 13/16 | 0/18 cases |

Keyword cut-off picked in hindsight: score >= 21.

Model requests: 693; rerouted to the other model by the gateway: 0; failed hunter tries (retried in a fresh session): 20.

| Case | Mode | Truth | Keyword top hit (score) | Hunter 1 | Hunter 2 | Consensus | Hunter errors |
|---|---|---|---|---|---|---|---|
| doctor-json | pos | dup #573, #1088 | #766 DUP (17.23) | #882 RELATED, #1088 DUP | #1088 DUP | #882 RELATED, #1088 DUP |  |
| doctor-json | holdout | held out: none | #766 DUP (17.23) | #882 RELATED | none | #882 RELATED |  |
| sessions-list | pos | dup #573 | #766 DUP (17.23) | #805 RELATED, #1103 RELATED | #1103 RELATED | #805 RELATED, #1103 RELATED |  |
| sessions-list | holdout | held out: none | #766 DUP (17.23) | none | #976 RELATED, #1103 RELATED | #976 RELATED, #1103 RELATED | 1 |
| verify-unit | pos | dup #1023 | #1023 DUP (9.14) | #1023 DUP | #1023 RELATED | #1023 RELATED |  |
| verify-unit | holdout | held out: none | #1245 DUP (8.27) | none | none | none | 2 |
| reply-prefix | pos | dup #567, #1022 | #1022 DUP (21) | #567 DUP, #1022 DUP | #567 RELATED, #1022 DUP | #567 RELATED, #1022 DUP |  |
| reply-prefix | holdout | held out: none | #396 DUP (14.57) | none | none | none |  |
| instructions-cut | pos | dup #811 | #811 DUP (19.68) | #811 DUP, #1184 RELATED, #1272 RELATED | #811 DUP | #811 DUP, #1184 RELATED, #1272 RELATED |  |
| instructions-cut | holdout | held out: none | #1184 DUP (19.5) | #1184 RELATED, #1272 RELATED | #1184 DUP | #1184 RELATED, #1272 RELATED | 1 |
| output-type-schema | pos | dup #853 | #853 DUP (25.29) | #853 DUP | #853 DUP, #1024 RELATED, #1214 RELATED | #853 DUP, #1024 RELATED, #1214 RELATED |  |
| output-type-schema | holdout | held out: none | #927 DUP (14.5) | #1024 RELATED | none | #1024 RELATED |  |
| status-tools-daemon | new | new: none | #603 DUP (14.23) | #591 RELATED, #1054 RELATED | none | #591 RELATED, #1054 RELATED | 1 |
| tasks-list-logs | new | new: none | #1103 DUP (12.92) | #882 RELATED | none | #882 RELATED |  |
| mcp-import-missing | pos | dup #754 | #754 DUP (27.97) | #754 DUP | #754 DUP | #754 DUP | 3 |
| mcp-import-missing | holdout | held out: none | #873 DUP (13.39) | none | none | none | 1 |
| storage-migrate-memory | pos | dup #1098 | #493 DUP (16.79) | #493 RELATED, #1098 DUP | #1098 DUP | #493 RELATED, #1098 DUP | 2 |
| storage-migrate-memory | holdout | held out: none | #493 DUP (16.79) | none | none | none | 2 |
| storage-verify-memory-file | pos | dup #1098 | #1098 DUP (32.17) | #1097 RELATED, #1098 DUP | #1098 DUP | #1097 RELATED, #1098 DUP | 1 |
| storage-verify-memory-file | holdout | held out: none | #412 DUP (14.46) | #1097 RELATED | #1097 DUP | #1097 RELATED |  |
| config-init-portal | pos | dup #876 | #481 DUP (32.29) | #876 DUP, #1209 RELATED | #876 DUP | #876 DUP, #1209 RELATED | 1 |
| config-init-portal | holdout | held out: none | #481 DUP (32.29) | none | #1209 RELATED | #1209 RELATED |  |
| debug-module-name | pos | dup #1109 | #1109 DUP (24.28) | #1109 DUP | none | #1109 RELATED | 3 |
| debug-module-name | holdout | held out: none | #966 DUP (8.67) | none | none | none |  |
| artifactctl-view | pos | dup #1113 | #1113 DUP (26.17) | #1113 DUP | none | #1113 RELATED |  |
| artifactctl-view | holdout | held out: none | #1221 DUP (20.85) | #1159 RELATED | none | #1159 RELATED | 1 |
| demo-run-session | pos | dup #603 | #968 DUP (15.82) | #603 DUP, #968 RELATED, #1009 RELATED | #556 RELATED, #968 RELATED, #1009 RELATED, #1197 RELATED | #556 RELATED, #603 RELATED, #968 RELATED, #1009 RELATED, #1197 RELATED |  |
| demo-run-session | holdout | held out: none | #968 DUP (15.82) | #968 RELATED, #1197 RELATED | #808 RELATED, #968 DUP, #1009 RELATED, #1197 RELATED | #808 RELATED, #968 RELATED, #1009 RELATED, #1197 RELATED | 1 |
| run-hello-noconfig | pos | dup #573 | #766 DUP (17.23) | #573 RELATED, #976 RELATED | #976 RELATED | #573 RELATED, #976 RELATED |  |
| run-hello-noconfig | holdout | held out: none | #766 DUP (17.23) | none | #766 RELATED, #874 RELATED, #976 DUP, #1088 RELATED | #766 RELATED, #874 RELATED, #976 RELATED, #1088 RELATED |  |
| agent-list-noconfig | pos | dup #573 | #766 DUP (17.23) | #976 RELATED, #1103 RELATED | #1103 RELATED | #976 RELATED, #1103 RELATED |  |
| agent-list-noconfig | holdout | held out: none | #766 DUP (17.23) | #1103 RELATED | #1103 RELATED | #1103 RELATED |  |
| doctor-noconfig | pos | dup #573 | #766 DUP (17.23) | #976 RELATED, #1088 RELATED, #1133 RELATED | #976 RELATED, #1023 RELATED, #1088 DUP, #1103 RELATED | #976 RELATED, #1023 RELATED, #1088 RELATED, #1103 RELATED, #1133 RELATED |  |
| doctor-noconfig | holdout | held out: none | #766 DUP (17.23) | #976 RELATED, #1007 RELATED, #1088 RELATED | #1088 RELATED | #976 RELATED, #1007 RELATED, #1088 RELATED |  |
