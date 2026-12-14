---
name: llm-router
description: Shotgun iterative batch extraction/generation across heterogeneous LLM endpoints (OpenRouter, NVIDIA NIM, Claude/Codex subscriptions, and local Ollama) using rl_v2's RouterPool with few-shot examples, semaphore concurrency, and automatic cooldown failover. Use when catching up on a large backlog of offline LLM tasks (e.g., methods extraction, labeling, summarization) before handing steady-state incremental work back to local inference.
---

# LLM Router for Iterative Batch Catch-Up (`RouterPool`)

Reference implementation: `C:\Users\user\Documents\dev\rl_v2\rlv2\utils\llm_harness.py` (`call_harness`, `RouterPool`).

## 1. When to Use

- **Catch-up backlogs** (hundreds/thousands of documents) where local GPU inference is busy or too slow, and steady-state incremental arrivals will return to local inference afterward.
- **Cheap/fast heterogeneous routing:** fan out across cheap API models (OpenRouter, NVIDIA NIM) and subscription CLIs (`claude`, `codex`) with automatic failover and per-endpoint cooldowns.

## 2. Core Pattern (`RouterPool`)

1. **Endpoint list (`[(harness, model), ...]`):**
   - Mix cheap APIs (`("openrouter", "google/gemini-2.5-flash-lite")`, `("openrouter", "qwen/qwen3-30b-a3b")`, `("nvidia", "<active-nim-model>")`) and optional CLI subscriptions (`("claude", "claude-haiku-4-5")`).
   - Load keys cleanly from `.env`, `os.environ`, or Windows Registry (`_get_env_key`).
2. **Round-robin + Semaphore + Cooldowns:**
   - `RouterPool(endpoints, max_inflight=N)` bounds total concurrent requests.
   - On `429` / rate-limit: 60s cooldown on that endpoint; on quota/limit: 1800s cooldown; on transient error: 30s cooldown, failing over immediately to the next healthy endpoint.
3. **Few-shot grounding for heterogeneous models:**
   - Include `system_prompt` + **1–2 paired few-shot examples** (input excerpt → expected output format) from existing verified local outputs so non-finetuned API models match the local fine-tuned/prompted format.
4. **Atomic checkpointing + Bounded ETA gate:**
   - Write each output to `<target>.tmp` and atomically rename (`replace()`) so interrupted runs resume cleanly by skipping existing outputs.
   - Always run `--limit 3` (or `5`) first to verify HTTP status, output format, and observed `items/s` ETA before launching the full backlog.
