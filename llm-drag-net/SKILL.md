---
name: llm-drag-net
description: Pre-emptive multi-rollout generation pattern that batch-queues a triple drag-net (balanced, creative, conservative sampler presets) sharing a common prompt prefix so downstream gate failures swap to an already-generated fallback instead of re-running sequential generation loops.
---

# LLM Drag-Net

Anticipate gate failures by batch-queuing three diverse rollouts up front under a shared prompt prefix—like speech and debate, preparing counter-responses up to 2 volleys ahead—then delivering them in priority order: **Balanced -> Creative -> Conservative**.

## Why it works

- **Prefix reuse (KV cache hot):** All three rollouts share the exact system prompt and context prefix, so only the sampler parameters vary.
- **MMR-style latent coverage:** Varying decoding dispersion across balanced, creative, and conservative regimes covers distinct regions of the output distribution with overlap—catching details or causal phrasings one mode misses.
- **Zero-wait gate fallback:** When a downstream verifier (causal review, continuity judge, schema/NLI validator) rejects the primary rollout, swap immediately to the next pre-generated rollout on hand instead of launching a new generation loop.
- **DSPy pairing:** DSPy only needs to optimize a single signature/prompt to clear the gate on average; the triple drag-net absorbs tail-case variance at inference time.

## Delivery Order & Sampler Presets

Align with `llm-sampler-settings` (`C:\Users\user\.skills\llm-sampler-settings\SKILL.md`):

| Order | Preset | Temperature | Top-p | Top-k | Min-p | Freq penalty | Pres penalty | Role |
|---:|---|---:|---:|---:|---:|---:|---:|---|
| 1 | Balanced | 0.7 | 0.9 | 50 | 0 | 0.2 | 0.1 | Primary candidate |
| 2 | Creative | 1.1 | 1.0 | disabled | 0.05 | 0.2 | 0.2 | High-entropy fallback when primary misses/loops |
| 3 | Conservative | 0.2 | 0.9 | 20 | 0 | 0 | 0 | Low-variance deterministic fallback |

## Protocol

1. **Batch-queue up front:** Issue the 3 rollout requests (Balanced, Creative, Conservative) with the same prefix and distinct seeds/presets before running expensive downstream judges.
2. **Gate in order:** Evaluate Rollout 1 (Balanced) first. If it passes all gates, return it and discard or log the spares.
3. **Swap on failure:** If Rollout 1 fails a gate, evaluate Rollout 2 (Creative), then Rollout 3 (Conservative) without re-prompting.
4. **Escalate only on triple miss:** Only trigger targeted revision or prompt expansion (e.g., feeding judge findings into `retry_note`) if all 3 pre-generated rollouts fail the gate.
5. **Runtime honesty:** Check which sampler parameters the target runtime supports (e.g., Ollama `options` supports `temperature`, `top_p`, `top_k`, `min_p`, `repeat_penalty`) and log the exact applied parameters per rollout.
