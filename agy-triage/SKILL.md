---
name: agy-triage
description: Triage a Google Antigravity CLI conversation from its on-disk SQLite protobuf store. Use when diagnosing a dead, stuck, or failed Antigravity CLI session or inspecting conversation steps.
---

# agy-triage

Triage a Google Antigravity CLI conversation from its on-disk store. Trigger on: "triage that agy conversation", "antigravity conversation", "agy --conversation=<id>", "what happened in that antigravity session", or any request to diagnose a dead/stuck Antigravity CLI session.

## What the store actually is

NOT JSON. The conversation store is SQLite with protobuf payloads:

```
C:\Users\user\.gemini\antigravity-cli\conversations\<conversation-id>.db
```

Tables:

| Table | Rows (typical) | Contents |
|---|---|---|
| trajectory_meta | 1 | session id, title, timestamps |
| steps | hundreds | idx, step_type, status, has_subtrajectory, metadata, error_details, permissions, task_details, render_info, step_payload, step_format |
| gen_metadata | many | model/generation info |
| executor_metadata | few | executor runs |
| trajectory_metadata_blob | 1 | opaque blob |

Supporting paths alongside `conversations/`:

- `brain\<session-id>\.system_generated\steps\N\output.txt` — full tool outputs per step.
- `brain\<session-id>\scratch\` — agent scratch files.
- `annotations\<session-id>.pbtxt` — human-readable annotations.
- `cache\conversation_metadata.json` — readable metadata cache.
- `conversation_summaries.db` — summaries across sessions.
- `history.jsonl` — session history.
- `log\cli-*.log` — CLI logs.

## Procedure

1. **Confirm the store exists.** `Test-Path "C:\Users\user\.gemini\antigravity-cli\conversations\<id>.db"`. If missing, check `history.jsonl` and `cache\conversation_metadata.json` for the real id.
2. **Read metadata first (cheap).** Query `trajectory_meta` and `cache\conversation_metadata.json` for timestamps, title, model. Do not dump everything yet.
3. **Extract payloads with a protobuf wire-walker, not a schema.** The payloads are arbitrary protobuf. Use the generic walker: read varint key, dispatch field types 0 (varint), 1 (64-bit), 2 (length-delimited → recurse), 5 (32-bit); keep printable UTF-8 strings above ~60 chars. Reference implementation (kept in this workspace): `F:\Documents\dev\RL_V2\.tmp\agy_walk.py`. Adapt the db path and output paths per session.
4. **Produce two artifacts** in `.tmp\` of the current workspace:
   - `<id>_dump.txt` — full extracted text (can be MBs; grep it, do not read whole).
   - `<id>_index.txt` — per-step index: idx, step_type, one-line summary.
5. **Decode step types.** Legend (observed; other values rare, e.g. 23):
   - `14` = user turn
   - `15` = agent thought
   - `132` = tool call
   - `101` = subagent / background task message
   - `17` = final error / summary
6. **Walk the index, then targeted-dump.** Find: session start/end times, model used, final steps (death cause), last user question, last successful action. Use `17` (final error) and the tail of the index first; then grep the dump for the specific strings (error codes, model names, file paths).
7. **Reconstruct the timeline** in phases (pickup → main work → death), citing step indices. Cross-check tool outputs in `brain\...\.system_generated\steps\N\output.txt` when the payload text is truncated.
8. **Report format:** verdict first (what killed the session / what state it left), then timeline with step refs, then open items (unfinished work, dead background tasks, unanswered questions). Tag every claim [observed] (from dump/db/brain files) vs [inferred].

## Common failure signatures

- `RESOURCE_EXHAUSTED` / code 429 quota error in a step-17 or step_payload near the end → session died on quota; note the reset time quoted in the message.
- Background tasks (tool calls spawning detached workers, e.g. generation jobs with watchdogs) do NOT die with the session — check their own logs/checkpoints for survival before declaring them dead.
- Model identity: check `gen_metadata` for the actual model per tier; an observed model name in a screenshot may be the result of an intentional rebound, not a mistake. Verify against the trajectory before claiming drift.

## Guarantees

- Never modify the store; read-only triage.
- Every claim in the report names its step index or file path.
- Extraction is lossless for long strings (the walker keeps >60-char UTF-8); truncation happens only at report time.
