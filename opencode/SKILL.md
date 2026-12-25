---
name: opencode
description: Launch and run OpenCode backed by rl_harness_proxy using either NVIDIA NIM qwen/qwen4-35b-a3b (--profile upstream, 0 GB VRAM) or local Qwen4 OpenCode LoRA (--profile local, ~9.7 GB VRAM), invoke headless/scripted runs, and consolidate captured trajectories into RL training.
---

# OpenCode via `rl_harness_proxy`

Run interactive or headless OpenCode sessions routed through `rl_harness_proxy` (`:4010`) so every completion and verified test outcome is logged to SQLite (`harness_router.db`) for downstream RL consolidation.

## Preconditions

1. **`NVIDIA_APIKEY` in `.env`** (required for `--profile upstream`): `launch_opencode_rl.py` loads `NVIDIA_APIKEY` (or `NVIDIA_API_KEY`) from the current environment or the first matching `.env` in:
   - `<workdir>\.env` (default `C:\Users\user\Documents\dev\rl_v2\.env`)
   - `C:\Users\user\Documents\dev\rl_harness_proxy\.env`
   - `C:\Users\user\Documents\dev\rl_v2\.env`
2. **Provider config in `C:\Users\user\.config\opencode\opencode.json`**: confirm the `rl-proxy` provider points at the OpenCode harness path on port `4010`:
   - `npm`: `"@ai-sdk/openai-compatible"`
   - `options.baseURL`: `"http://127.0.0.1:4010/h/opencode/v1"`
   - `options.apiKey`: `"rl-proxy-local"`
   - Configured model aliases (all `reasoning: true`, `limit.output: 4096`):
     - `rl-proxy/qwen4-9b` (`context: 131072`, `output: 4096`) — primary Qwen4 research alias (`opencode:qwen4_research`)
     - `rl-proxy/qwopus35-4b-v3-mtp` (`context: 32768`, `output: 4096`)
     - `rl-proxy/kestrel-4b-coder` (`context: 32768`, `output: 4096`)
3. **OpenCode v2.6.4 tool allowlist note (`rl_harness_proxy/store.py`)**: `DEFAULT_OPENCODE_TOOLS` (lines 115–119) currently lists `bash`, `shell`, `execute`, `read`, `write`, `edit`, `glob`, `grep`, `list`, `webfetch`, `websearch`, `todowrite`, `todoread`, `task`, `subagent`, `skill`, `question`, `apply_patch`, `batch`, `lsp`. It does **not** yet include `cancel` or `compress`; add `'cancel'` and `'compress'` to `DEFAULT_OPENCODE_TOOLS` in `C:\Users\user\Documents\dev\rl_harness_proxy\rl_harness_proxy\store.py` (and refresh `harness_configs.declared_tools_json` for existing DBs) when running OpenCode v2.6.4 so those calls pass `tool_valid` checks.
4. **Local LoRA launcher (only for `--profile local`)**: verify `C:\Users\user\models\run-qwen4-35b-a3b-opencode.bat` exists and serves alias `particle-qwen4-opencode:64k` on `http://127.0.0.1:8080/v1/models`.

## Launch Profiles

Use `C:\Users\user\models\launch-opencode-rl.bat`, which delegates to:
`C:\Users\user\py310\Scripts\python.exe C:\Users\user\Documents\dev\rl_harness_proxy\scripts\launch_opencode_rl.py %*`

Supported flags: `--profile {upstream,local}`, `--open`, `--workdir PATH` (default `C:\Users\user\Documents\dev\rl_v2`), `--db PATH` (default `C:\Users\user\Documents\dev\rl_harness_proxy\harness_router.db`), `--proxy-port` (default `4010`), `--local-port` (default `8080`).

### Profile 1: `upstream` (0 GB VRAM, off-policy rollouts)

Routes requests through `rl_harness_proxy` (`:4010`) to NVIDIA NIM `qwen/qwen4-35b-a3b` (`opencode:qwen4_research` bucket; `allows_output_training = 1`).

1. Run:
   ```bat
   C:\Users\user\models\launch-opencode-rl.bat --profile upstream --open --workdir C:\Users\user\Documents\dev\rl_v2
   ```
2. The launcher spawns `rl_harness_proxy.cli --db <db> serve --port 4010` in a new console if `http://127.0.0.1:4010/health` is not already returning `200`, polling up to `30s` (`60 x 0.5s`).
3. With `--open`, it opens a console running:
   ```bat
   cd /d "C:\Users\user\Documents\dev\rl_v2" && set RL_PROXY_URL=http://127.0.0.1:4010 && opencode -m rl-proxy/qwen4-9b
   ```

### Profile 2: `local` (~9.7 GB VRAM, local Qwen4 OpenCode LoRA)

Routes all requests (`--force-local`) to the local OpenCode LoRA server on `:8080` exposing `particle-qwen4-opencode:64k`.

1. Run:
   ```bat
   C:\Users\user\models\launch-opencode-rl.bat --profile local --open --workdir C:\Users\user\Documents\dev\rl_v2
   ```
2. If `http://127.0.0.1:8080/v1/models` does not expose `particle-qwen4-opencode:64k`, the launcher spawns `C:\Users\user\models\run-qwen4-35b-a3b-opencode.bat` in a new console and polls up to `120s` (`120 x 1.0s`).
3. If `:4010/health` is not up, it spawns:
   ```bat
   python -m rl_harness_proxy.cli --db <db> serve --port 4010 --local-url http://127.0.0.1:8080/v1/chat/completions --local-model particle-qwen4-opencode:64k --force-local
   ```
4. With `--open`, it launches `opencode -m rl-proxy/qwen4-9b` with `RL_PROXY_URL=http://127.0.0.1:4010` in `--workdir`.

Omitting `--profile` triggers an interactive `[1] upstream / [2] local` prompt (default `1`). Omit `--open` to print the exact `next_cmd` without opening a new shell.

## Headless / Scripted Invocation

Pipe empty stdin so `opencode run` never blocks waiting for interactive input, and keep prompts bounded so responses stay within the configured `limit.output: 4096` tokens (`opencode.json`):

```bat
echo.| opencode run --standalone --auto -m rl-proxy/qwen4-9b "Read rlv2/common/checkpoint.py and summarize how atomic checkpointing works."
```

In PowerShell:

```powershell
"" | opencode run --standalone --auto -m rl-proxy/qwen4-9b "Read rlv2/common/checkpoint.py and summarize how atomic checkpointing works."
```

- Always bound prompts to concise, single-task scopes (`<= 4096` output tokens matches `rl-proxy` model limits in `opencode.json`).
- For automated capture with JSON events and test-outcome recording, use `C:\Users\user\Documents\dev\rl_harness_proxy\scripts\run_qwen4_opencode_rl.py`, which runs `opencode run --standalone --format json -m rl-proxy/qwen4-9b <prompt>` with `stdin=subprocess.DEVNULL` and installs `integrations/opencode/rl-proxy-outcomes.js` in a temp `XDG_CONFIG_HOME`.

## Trajectory Capture -> RL Consolidation Flow

1. **Capture**: Every request sent to `http://127.0.0.1:4010/h/opencode/v1` writes a row to `trajectories` in `harness_router.db` (`bucket_id = opencode:qwen4_research` for `qwen4-9b`), recording `messages_json`, `response_json`, `reasoning_chars`, `has_valid_reasoning`, `tool_valid`, `terms_eligible`, `is_held_out`, and `trained_on`.
2. **Outcome labelling**: `integrations/opencode/rl-proxy-outcomes.js` (or `run_qwen4_opencode_rl.py` parsing `tool_use` test commands) calls `store.record_outcome(verified_win=0|1, session_id=..., harness_id="opencode")` when tests pass or fail.
3. **Inspect store & GPU headroom**:
   ```bat
   C:\Users\user\py310\Scripts\python.exe -m rl_harness_proxy.cli --db C:\Users\user\Documents\dev\rl_harness_proxy\harness_router.db status
   ```
4. **Dry-run consolidation check** (verifies new positives, replay positives, negatives, organic DPO pairs, and VRAM without training):
   ```bat
   C:\Users\user\py310\Scripts\python.exe -m rl_harness_proxy.cli --db C:\Users\user\Documents\dev\rl_harness_proxy\harness_router.db agy-sweep --bucket opencode:qwen4_research --min-new-rows 1 --dry-run
   ```
5. **Run consolidation** (default `--min-new-rows 32`, `--vram-target-gb 6.0`, `--vram-ceiling-gb 14.0`, `--backend hf` runs KTO contrastive training into `agy_kto_latest`; `--backend unsloth_gguf` trains positives into `agy_unsloth_latest` and marks `trained_on = 1`):
   ```bat
   C:\Users\user\py310\Scripts\python.exe -m rl_harness_proxy.cli --db C:\Users\user\Documents\dev\rl_harness_proxy\harness_router.db agy-sweep --bucket opencode:qwen4_research --min-new-rows 1
   ```
   Or end-to-end via the helper script (pass `--train` to invoke live `agy-sweep --min-new-rows 1` instead of printing readiness counts):
   ```bat
   C:\Users\user\py310\Scripts\python.exe C:\Users\user\Documents\dev\rl_harness_proxy\scripts\run_qwen4_opencode_rl.py --train
   ```

## RSI Execution Hygiene (Headless AlphaEvolve / Autoresearch Runs)

- **First-lines config & ETA guard:** On the first 1–2 progress lines of any training or eval command, verify exact step count, effective batch (`grad_accum`), active regularization logs (non-zero when enabled), and observed ETA; kill and fix misconfigurations immediately instead of burning GPU time.
- **Parity & infra-fault separation (`harness_router.db` hygiene):** Verify train-vs-eval backend parity (`>= 4` inputs, zero silently ignored fields) before recording a candidate regression. Never record HTTP `503` capacity errors, OOMs, or broken-instrument runs as `verified_win=0` negative trajectories — tag them `NOT TESTED` and apply Fibonacci backoff so downstream RL consolidation is not poisoned by infra noise.
- **Stage-split fallback:** When cloud GPU allocation returns `503`, pivot headless OpenCode RSI to local isolated checks (`64K` screens, cached-base SFT isolation, or lightweight local post-training on cached `midtrain_hf` checkpoints) instead of stalling idle.
