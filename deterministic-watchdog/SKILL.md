---
name: deterministic-watchdog
description: >
  Replace repeated primary-agent keepalive/heartbeat LLM timers with a
  0-token deterministic background watchdog that prods the target and verifies
  the expected state change took effect on every check, escalating to the
  primary agent immediately if the state change is missing (before full failure).
metadata:
  status: active
  last_validated: 2026-12-18
  validation_method: session evidence and syntax review
---

# Deterministic Watchdog

## Phi Check-In & Alert-First Cadence

- **0-token background watchdog (`watchdog_*.py` / `colab_16m_supervisor.py`) owns liveness:** Every check verifies that the expected state change (log/artifact mtime advance or remote heartbeat/step advance) actually occurred.
- **Emit/escalate immediately ONLY on anomaly or terminal receipt:** If a receipt is missing/failed, a probe fails, a stall ceiling trips, or a terminal completion artifact lands, exit/alert immediately so the primary agent wakes up right away.
- **Quiet Phi Check-In Schedule (no token burn on healthy runs):** When healthy, do **not** poll on tight fixed intervals; start routine LLM check-ins at **`34m`** and back off along **`34m -> 55m -> 89m -> 144m`** (using `13m`/`21m` only immediately after an anomaly or brand-new stage launch).

## Handoff and notification requirements

Before handoff persist in the incumbent ledger the host, workload identity, process IDs and start times, command and working directory, receipts and alert, checkpoint and push status, owner and independent fallback channel, ETA, cadence, next check and authorized actions. Report separate verdicts for workload progress, monitor liveness and reachable notification.

Validate across an actual client exit with an isolated scratch workload and monitor. Confirm a new receipt after exit and attach from a fresh session. Inject failure only into the scratch workload and verify an independent notification while agent quota is unavailable. Mark untested links OPEN. Never inject into a live workload.

An OS-owned independent guardian that survives monitor exit or stall is a proposed improvement. It should immediately persist an alert, retry failed transport once after 60 seconds, use bounded safe probes while waiting, and reach a quota-independent fallback. It is not installed or verified. Implement only with necessary authority and validate using the scratch test.

On 2026-12-18 Claude accepted the instruction to background session 05a66bd4. Its background shell later exited with code -1 and Claude reached its usage limit. Evidence does not establish that either caused the monitoring gap. Receipt 27 at 18:53:38 PST showed step 18750. Receipt 28 at 19:08:18 recorded a failed sessions call with PermissionError and the supervisor exited. The L4 remained listed. One manual exec failed, then a bounded probe showed step 21200 and a fresh heartbeat. The private HF log showed step 21100. The alert was archived and the default supervisor restarted. Receipt 29 at 19:45:31 showed ok=true. The gap between successful receipts was 3113 seconds, including 2233 seconds between the failure and recovery. No quota-independent notification was verified.


## Resume a detached monitor in another session

A detached supervisor, the client-side wait, and the agent session are separate processes. Ending or exhausting the agent session does not prove the supervisor is alive. A detached process does not guarantee a later agent wake-up. Reattach a single client-side waiter only when the current harness supports and has verified exit notifications. Otherwise report that automatic notification is unverified, retain the durable alert and receipts, and carry out any user-requested status reports while the session remains active.

Read the incumbent handoff, process ledger, supervisor implementation, and latest receipts before acting. Batch the read-only checks below into one approved command when feasible. Native sandbox approvals remain applicable. Request a narrowly scoped reusable approval for the actual check or helper where supported, and never assume permissions transfer to another session. Do not request a blanket shell or arbitrary Python approval. Launch or restart only the existing authorized supervisor in its default mode. Do not enable automatic recovery, allocate or stop a VM, change the recipe, or remove an alert as part of a status check.

The following commands apply to the RL_V2 handoff. Run from its project root. The first group reads local state, compares the last receipt times, and displays resource use. The HF listing helper hung during this handoff and is excluded from routine status.

```powershell
$env:REQUESTS_CA_BUNDLE = Join-Path $env:USERPROFILE '.config\colab-cli\ca-bundle.pem'
$env:SSL_CERT_FILE = $env:REQUESTS_CA_BUNDLE
$env:PYTHONIOENCODING = 'utf-8'
Get-Date -Format 'yyyy-MM-dd HH:mm:ss zzz'
Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match 'colab_16m_supervisor\.py' } |
    Select-Object ProcessId, ParentProcessId, CommandLine
$receipts = @(Get-Content .tmp/receipts/colab_keepalive.jsonl -Tail 2 | ConvertFrom-Json)
$receipts
if ($receipts.Count -eq 2) {
    'gap_s={0}' -f ([datetime]$receipts[1].ts_local - [datetime]$receipts[0].ts_local).TotalSeconds
}
Get-Content .tmp/receipts/colab_keepalive_ALERT.json -ErrorAction SilentlyContinue
Get-Content .tmp/processes.md -Tail 35
nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv
Get-CimInstance Win32_PerfFormattedData_PerfDisk_PhysicalDisk |
    Select-Object Name, PercentDiskTime
```

If the supervisor exited or an alert exists, inspect the alert and last two receipts. For a bounded sessions and probe check, use the existing supervisor run_cli helper with hard local timeouts of 90 and 120 seconds. It terminates the CLI process tree on timeout. Its exec arguments are session minimind3-16m-big, file .tmp/colab_sup_probe_payload.py, and remote timeout 90. The payload touches a server-side file under the keep-alive authorization. For HF triage, read HF_WRITE from .env without printing it and query the private run repository resolve/main/logs/run.log and resolve/main/cpt_roll_hf/roll_meta.json with requests.get timeout=15, within a subprocess.run timeout=45. Treat timeouts and non-200 responses as incomplete evidence.

The following bounded Python triage uses the actual private repository and the existing process-tree timeout helper. It reads HF_WRITE without printing it. Run it through the project's authorized Python environment from the project root.

```python
import subprocess
import sys

sys.path.insert(0, ".tmp")
from colab_16m_supervisor import run_cli

for args, timeout in [
    (["sessions"], 90),
    (["exec", "-s", "minimind3-16m-big", "-f", ".tmp/colab_sup_probe_payload.py", "--timeout", "90"], 120),
]:
    rc, output = run_cli(args, timeout)
    print("CLI rc", rc, output, flush=True)

hf_code = """
from pathlib import Path
import requests
token = next(x.split("=", 1)[1].strip().strip(chr(34)).strip(chr(39))
             for x in Path(".env").read_text().splitlines() if x.startswith("HF_WRITE="))
headers = {"Authorization": "Bearer " + token}
base = "https://huggingface.co/LaferriereJC/minimind3-16m-v11-moe-l4-run-20261218/resolve/main/"
for name in ("logs/run.log", "cpt_roll_hf/roll_meta.json"):
    response = requests.get(base + name, headers=headers, timeout=15)
    print(name, response.status_code)
    print(*response.text.splitlines()[-6:], sep=chr(10))
"""
try:
    result = subprocess.run([sys.executable, "-c", hf_code], timeout=45, capture_output=True, text=True)
    print("HF rc", result.returncode, result.stdout, result.stderr)
except subprocess.TimeoutExpired:
    print("HF check exceeded 45 seconds")
```

A current session listing, successful probe with fresh heartbeat and log, and fresh HF log or checkpoint together support classifying the alert as a transport failure. If any evidence is missing, retain the alert and investigate according to the active runbook. A listing alone does not prove training progress. Check the latest pushed checkpoint independently and disclose recovery limits. For status, report step, training and validation losses if observed, local timestamp, receipt gap, and an ETA computed from advancing steps. Stage completion and end-to-end completion are distinct.

After the evidence supports a transport failure, archive the alert and restart exactly one default supervisor. The example below refuses to proceed if a supervisor or completion marker already exists. It gives logs unique timestamps. Inspect the current alert and confirm the sequence number shown before running it. The supervisor removes the live alert at startup, so archive it first.

```powershell
$ErrorActionPreference = 'Stop'
$active = @(Get-CimInstance Win32_Process -Filter "Name='python.exe'" |
    Where-Object { $_.CommandLine -match 'colab_16m_supervisor\.py' })
if ($active.Count -gt 0) { throw 'A supervisor already exists' }
if (Test-Path .tmp/receipts/colab_supervisor_DONE.json) { throw 'Completion marker exists' }
$alertPath = '.tmp/receipts/colab_keepalive_ALERT.json'
if (-not (Test-Path $alertPath)) { throw 'No alert to archive' }
$alert = Get-Content $alertPath -Raw | ConvertFrom-Json
if (-not $alert.last_receipt.seq) { throw 'Alert has no receipt sequence' }
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss_fffffff'
$archive = "colab_keepalive_ALERT_$($alert.last_receipt.seq)_${stamp}_handled.json"
Rename-Item -LiteralPath $alertPath -NewName $archive
$env:REQUESTS_CA_BUNDLE = Join-Path $env:USERPROFILE '.config\colab-cli\ca-bundle.pem'
$env:SSL_CERT_FILE = $env:REQUESTS_CA_BUNDLE
$env:PYTHONIOENCODING = 'utf-8'
$process = Start-Process -FilePath (Join-Path $env:USERPROFILE 'py310\Scripts\python.exe') `
    -ArgumentList '-u', '.tmp\colab_16m_supervisor.py' `
    -WorkingDirectory (Get-Location).Path -WindowStyle Hidden -PassThru `
    -RedirectStandardOutput ".tmp/colab_supervisor_${stamp}.log" `
    -RedirectStandardError ".tmp/colab_supervisor_${stamp}.err"
$process.Id
```

Confirm the process remains alive and a new receipt reports `ok=true` and expected progress before calling supervision restored. Record the actual process IDs, command, start time, log paths, stop command, and previous process disposition in the existing ledger. A fresh receipt proves the probe ran, while an increase relative to an earlier valid receipt proves progress. Keep exactly one active waiter per supervisor and replace it after a restart. Preserve user-requested periodic updates rather than cancelling them. Check completion artifacts before stopping anything.

## Context

Polling a 4–6 hour training or Colab A100 run every ~15 minutes with `schedule` timers burns ~20 premium LLM turns doing routine health checks. Waiting for a crash or multi-check stall is also too late. Instead, run a deterministic background watchdog via `run_command` (0 LLM tokens per healthy check) that **prods** the target on each interval, **verifies the expected state change took effect** (`mtime`/byte size/step advanced since the previous prod), and **escalates immediately on the first missed state change** (or on completion) via an exit notification when the current harness supports and verifies one.

## Steps

1. **Choose the cheapest sufficient monitor.**
   - Use a deterministic Python script for liveness (`pgrep`, log `mtime` advancing, error markers, GPU util/VRAM) — **0 LLM tokens** on healthy checks.
   - Reserve a weaker LLM (`codex exec -m gpt-6-luna` or local `ollama`) strictly for summarizing ambiguous failures if raw log tails are insufficient. Never put an LLM call inside the healthy heartbeat loop.

2. **Verify the prod state change took effect on every check (`stall_limit=1`).**
   - **Never wait multiple checks to escalate.** By the time a run fails twice, the VM or session may already be gone.
   - **Require forward state delta:** On every prod, verify both that the kernel/service echoed a live response **and** that the observable state advanced (`log_mtime > last_mtime` or `log_size > last_size`, plus `proc_alive`).
   - **Treat transport failures as alerts.** Use only retries authorized by the active runbook. The current RL_V2 supervisor exits after its first failed check.
   - **Escalate immediately (`exit 1`)** if:
     - The expected state change did not take effect on this prod (`mtime` and `size` unchanged).
     - Target process is missing without a completion marker.
     - Fatal markers appear in the log tail (`Traceback (most recent call last):`, `CUDA out of memory`, `OutOfMemoryError`).
     - Probe fails after retry/re-adopt.
   - **Complete cleanly (`exit 0`)** only when the process has exited and a clean completion marker is present.

3. **Use safe subprocess mechanics (Windows / `colab-cli`).**
   - Write the remote probe to a temporary file and invoke `colab exec -s <session> --timeout 30 -f <probe_file>` with `stdin=subprocess.DEVNULL` and `subprocess.run(..., timeout=60)` catching `subprocess.TimeoutExpired`. Do **not** pipe probe code via `stdin` on Windows (can hang silently).
   - Always launch the watchdog with `python -u` and append one-line heartbeats to a local status file (e.g., `.tmp/colab_watchdog_status.log`) so progress is inspectable without waking the agent.

4. **Verify before trusting.** Use the isolated scratch test above. Do not assume that an existing supervisor supports generic test flags.

5. **Hand off with verified notification.**
   - Follow the cross-session procedure above and retain any user-requested reporting cadence.
   - Use the current harness's supported background and wait mechanism. Verify exit notification before relying on it, and document any limitation.
   - Keep one waiter per supervisor. A detached process alone does not guarantee a notification.

## Dead Ends — Do Not Use

- Prefer a deterministic monitor for routine checks while honoring any user-requested reporting cadence.
- **Do not** pipe Python snippets into `colab exec` via `stdin` inside a Windows watchdog; use `-f <tempfile>` + `stdin=subprocess.DEVNULL` + `TimeoutExpired` handling.
- Do not claim independent notification is verified until scratch failure reaches the fallback while the agent is unavailable.
