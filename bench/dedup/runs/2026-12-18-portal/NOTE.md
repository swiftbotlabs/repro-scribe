# Portal dedup run, 18 Dec 2026: what Portal answered

Same hunters, same evidence and snapshot as the scored run, on Cortensor Portal (`--backend portal --models gemma4,oss-20b`,
exact command in `CMD.txt`), for 3 cases: doctor-json, verify-unit, instructions-cut.

- 2026-12-18T12:36:36Z to 2026-12-18T14:04:00Z: 18 model requests through the gateway, 51 Portal attempts (retries and reroutes included).
- **2 of 51 attempts answered.** Requests that ended with an answer: 2 of 18.
- `doctor-json` pos finished after 32 min with no verdict recorded by either hunter (8 model requests, 2 answered;
  one hunter turn timed out at Portal and was retried in a fresh session). `doctor-json` holdout was still running after 60 min and the runner stopped it (it now records
  a timeout and moves on). verify-unit and instructions-cut were not reached.

| Portal answer | Attempts |
|---|---|
| no answer: TimeoutError | 24 |
| 502: Model tool arguments do not match the advertised schema. | 10 |
| 502: Model returned a function that was not advertised in this request. | 8 |
| 503: Router capacity is temporarily full. Please retry shortly. | 5 |
| 200: answered | 2 |
| 502: Model response did not contain the required tool call. | 2 |

The 502s are finding F10 (Portal rejects a model reply whose tool call does not match the request) and F11 (no required tool
call). Every attempt's `x-request-id` is in `ledger.jsonl` (`attempts[].request_id`), with no prompts, replies or keys.

Request ids of the F10 502s:

- `gw-9cb193a7-f2a5-46d6-900f-1539bdcaa61c` gemma4: Model tool arguments do not match the advertised schema.
- `gw-432cffa8-0280-47a5-8f03-8f08f54cae4e` oss-20b: Model returned a function that was not advertised in this request.
- `gw-4e6b0b0b-cb15-4c33-a855-9b7bcb1bb988` gemma4: Model returned a function that was not advertised in this request.
- `gw-6ee83de0-1b90-4066-be8b-8fefc361aa47` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-2638b07f-a116-4280-b7ff-ca20fdf1b1bc` gemma4: Model tool arguments do not match the advertised schema.
- `gw-d1fc3681-3b88-4b08-8ab4-bf1a94c177f2` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-adaaf30e-1672-4147-afb0-f2453b87f235` gemma4: Model response did not contain the required tool call.
- `gw-ded27803-be63-4589-be9c-ecb05da9c3f7` gemma4: Model returned a function that was not advertised in this request.
- `gw-40654620-87dc-4b77-aa52-ba2a5c58b267` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-b3d4cb08-52de-4343-b516-b2137995b41e` gemma4: Model returned a function that was not advertised in this request.
- `gw-379957af-7008-4a76-9eef-fc1ca1b5261d` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-dace6ff3-3a39-484f-baaa-f47a3c1debfb` gemma4: Model returned a function that was not advertised in this request.
- `gw-ecb0de68-dd6e-4960-9f8b-97117240cc08` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-c706d657-0507-45a1-b285-46cce6fb9f7c` gemma4: Model tool arguments do not match the advertised schema.
- `gw-072599f2-0781-4975-8bc4-009a9a15ba4b` oss-20b: Model response did not contain the required tool call.
- `gw-15018718-f82b-4ae1-8ad6-099ac992aab1` gemma4: Model returned a function that was not advertised in this request.
- `gw-802ca771-61ab-4df7-915d-4113b35aa107` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-21bab267-c012-4c02-845d-49ae446ed30e` gemma4: Model returned a function that was not advertised in this request.
- `gw-b87841f3-15a5-4344-9089-a6ae579cdd12` oss-20b: Model tool arguments do not match the advertised schema.
- `gw-4427e95e-8352-4a28-b4d3-61a05b6b0e20` oss-20b: Model returned a function that was not advertised in this request.
