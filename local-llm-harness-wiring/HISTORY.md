# HISTORY — local-llm-harness-wiring

## 2026-12-25 — Reasoning-token budget trap added to Part 3 item 6
**Changed:** Part 3 item 6 gained a mechanism sub-bullet: reasoning models spend `max_tokens` inside the `reasoning` field leaving `message.content` null; fix is provider-specific (`chat_template_kwargs: {"enable_thinking": false}` on NVIDIA NIM/vLLM/SGLang since NIM returns HTTP 422 on `reasoning: {"effort": "none"}`; `reasoning: {"effort": "none"}` on OpenRouter; or `max_tokens >= 512` for tool-call/`OK` smoke probes).
**Reason:** Nightly AHA consolidation of AHA-20261224-002 (agent-captured failure in `rl_harness_proxy` / `dspy.ReAct`).
**Evidence:** `~/.harness/aha_prompts.md` AHA-20261224-002, `span_sha1:seed0002` (session crystallization, Tier 4).
**Supersedes:** nothing; extends the existing budget-limited-subagents clause (section-level update per skill-wiki protocol).
