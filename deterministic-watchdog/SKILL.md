---
name: deterministic-watchdog
description: >
  Replace repeated primary-agent keepalive/heartbeat LLM timers with a
  0-token deterministic background watchdog that prods the target and verifies
  the expected state change took effect on every check, escalating to the
  primary agent immediately if the state change is missing (before full failure).
metadata:
  status: active
  last_validated: 2026-12-14
  validation_method: session
---

# Deterministic Watchdog

## Context

Polling a 4–6 hour training or Colab A100 run every ~15 minutes with `schedule` timers burns ~20 premium LLM turns doing routine health checks. Waiting for a crash or multi-check stall is also too late. Instead, run a deterministic background watchdog via `run_command` (0 LLM tokens per healthy check) that **prods** the target on each interval, **verifies the expected state change took effect** (`mtime`/byte size/step advanced since the previous prod), and **escalates immediately on the first missed state change** (or on completion) via `<SYSTEM_MESSAGE>`.

## Steps

1. **Choose the cheapest sufficient monitor.**
   - Use a deterministic Python script for liveness (`pgrep`, log `mtime` advancing, error markers, GPU util/VRAM) — **0 LLM tokens** on healthy checks.
   - Reserve a weaker LLM (`codex exec -m gpt-6-luna` or local `ollama`) strictly for summarizing ambiguous failures if raw log tails are insufficient. Never put an LLM call inside the healthy heartbeat loop.

2. **Verify the prod state change took effect on every check (`stall_limit=1`).**
   - **Never wait multiple checks to escalate.** By the time a run fails twice, the VM or session may already be gone.
   - **Require forward state delta:** On every prod, verify both that the kernel/service echoed a live response **and** that the observable state advanced (`log_mtime > last_mtime` or `log_size > last_size`, plus `proc_alive`).
   - **Auto-recover transient transport faults once:** On Colab proxy rotation (`401`/`404`), run `archive/tools/colab_adopt.py` and retry once; on probe timeout, retry once.
   - **Escalate immediately (`exit 1`)** if:
     - The expected state change did not take effect on this prod (`mtime` and `size` unchanged).
     - Target process is missing without a completion marker.
     - Fatal markers appear in the log tail (`Traceback (most recent call last):`, `CUDA out of memory`, `OutOfMemoryError`).
     - Probe fails after retry/re-adopt.
   - **Complete cleanly (`exit 0`)** only when the process has exited and a clean completion marker is present.

3. **Use safe subprocess mechanics (Windows / `colab-cli`).**
   - Write the remote probe to a temporary file and invoke `colab exec -s <session> --timeout 30 -f <probe_file>` with `stdin=subprocess.DEVNULL` and `subprocess.run(..., timeout=60)` catching `subprocess.TimeoutExpired`. Do **not** pipe probe code via `stdin` on Windows (can hang silently).
   - Always launch the watchdog with `python -u` and append one-line heartbeats to a local status file (e.g., `.tmp/colab_watchdog_status.log`) so progress is inspectable without waking the agent.

4. **Verify before trusting (no false sense of confidence).**
   - **Healthy probe test:** Run `--once` synchronously and confirm it reports live step, `mtime` age, and GPU stats.
   - **Failure-injection wakeup test:** Run `--once --simulate-failure proc_dead` in the background (`WaitMsBeforeAsync: 500`, `NotificationTimeoutSeconds: 90`) and **end the turn**. Confirm the primary agent is automatically woken by `<SYSTEM_MESSAGE>` with `Command exited with code 1` and the `BONAFIDE FAILURE` tail.

5. **Hand off and go idle.**
   - Cancel any active `schedule` keepalive timers (`manage_task` `kill`) so they do not wake the agent.
   - Launch the continuous watchdog (`python -u <watchdog.py> --session <id> --interval 870`) with `WaitMsBeforeAsync: 500` and **omit `NotificationTimeoutSeconds`** so no intermediate wakeups fire until exit.
   - End the turn; the agent consumes 0 tokens until completion or bonafide failure.

## Example (Colab A100 Watchdog)

```powershell
# 1. Verify live healthy check
python -u .tmp/colab_watchdog.py --once --session 328c71

# 2. Verify failure wakeup (run in background and end turn)
python -u .tmp/colab_watchdog.py --once --session 328c71 --simulate-failure proc_dead

# 3. Run continuous watchdog (background, no NotificationTimeoutSeconds)
python -u .tmp/colab_watchdog.py --session 328c71 --interval 870
```

## Dead Ends — Do Not Use

- **Do not** poll in a loop using `schedule` LLM timers for multi-hour runs.
- **Do not** pipe Python snippets into `colab exec` via `stdin` inside a Windows watchdog; use `-f <tempfile>` + `stdin=subprocess.DEVNULL` + `TimeoutExpired` handling.
- **Do not** deploy a background watchdog without running the `--simulate-failure` wakeup test first.
