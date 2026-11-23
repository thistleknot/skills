---
name: codex-driving
description: Drive OpenAI Codex CLI (codex exec) from Claude Code to run a brief in a repo. Use when delegating a task to Codex, choosing a sandbox mode, or when codex exec fails with helper_unknown_error or a classifier denial. Records which modes were measured to work on this Windows machine.
---

# Codex driving (measured on Windows, Codex CLI 0.167.0)

## Windows desktop runner: sandbox setup failure episode

Observed in a Windows Codex desktop session: command startup repeatedly failed before PowerShell with `helper_sandbox_lock_failed` / `SetNamedSecurityInfoW` access denied on `%USERPROFILE%\.codex\.sandbox-bin`. The user-provided ACL already showed SYSTEM `Modify + WDAC`. After the user changed the session permission mode to full access, workspace PowerShell commands and reads succeeded.

Operational guidance from this episode:
- Treat the failure as runner sandbox setup, not a PowerShell file-read UAC requirement.
- If SYSTEM already has `WDAC`, do not recommend repeating that ACL grant as a proven fix.
- Avoid repeated setup retries that trigger repeated UAC prompts; switch to an allowed full-access session only when the user has enabled it, then verify one simple command.
- Classify “restricted permission mode caused the setup failure” as inferred from the before/after, not established as the internal root cause. The exact failing security operation remains unknown unless fresh setup diagnostics isolate it.
- Keep this desktop observation separate from the CLI mode measurements below; they are different launch paths.

## Invocation
Pipe the brief on stdin. Do not pass it as an argument.
```
codex exec -C "H:/<repo>" -s <mode> - < brief.md > log.txt 2>&1
```
- Run long briefs with `run_in_background: true`, then wait for the completion notice. Do not poll.
- Git Bash rewrites `/c` switches; use `MSYS_NO_PATHCONV=1` for any `cmd.exe /c` call.
- PowerShell fails on paths containing `(x86)` in this session. Use the Bash tool.

## Sandbox modes, as measured
| Mode | Result on this machine |
|---|---|
| `-s read-only` | Works. Read files and run read-only shell commands. Used for diagnosis. |
| `-s workspace-write` | Fails: `helper_unknown_error: setup refresh had errors`. No command runs, no changes. |
| `--approve-for-me` (alone) | Same helper failure. It cannot be combined with `-s` (exit 2). |
| `-s danger-full-access` | Trivial run worked (exit 0). A later run was denied by the Claude Code auto-mode classifier. |
| `--dangerously-bypass-approvals-and-sandbox` | Ran once; exit code and log were unavailable (log empty), and Codex left a `ctp2.exe` running. Verify every claim it makes. |

`codex doctor` reports: `sandbox ✗ elevated Windows sandbox provisioning recorded a structured failure`. This is the likely root of the workspace-write failure. It has not been fixed.

## Permissions
`/permissions` is interactive; `codex exec` cannot run it. Set Codex's mode in an interactive `codex` session, or use the flags above.

## Verify what Codex reports
- Codex's summary may not match the log. Read the raw log lines yourself before accepting a result.
- Check the target's real state after each run (process list, output files, exit code file).
- Stop any process Codex started by PID only, after listing it. Never stop by name.

## Failure handling
- `helper_unknown_error`: the command runner did not start. Nothing ran. Report it; do not retry the same mode.
- Classifier denial: stop that route. Do not retry it another way.
- Empty log after a run: treat the result as NOT TESTED.
