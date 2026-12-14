---
name: llm-sampler-settings
description: Choose and compare decoding settings for language model generations using conservative, balanced, and creative presets; use for human-visible sampling comparisons, not for training or reward-judge calibration.
---

# LLM sampler settings

Use these presets as starting points for side-by-side human review, not as universal optima. Keep the model, prompt, token limit, and seed fixed while comparing presets. Save the full settings and generated text with each result.

## Presets

| Preset | Temperature | Top-p | Top-k | Min-p | Frequency penalty | Presence penalty |
|---|---:|---:|---:|---:|---:|---:|
| Conservative | 0.2 | 0.9 | 20 | 0 | 0 | 0 |
| Balanced | 0.7 | 0.9 | 50 | 0 | 0.2 | 0.1 |
| Creative | 1.1 | 1.0 | disabled | 0.05 | 0.2 | 0.2 |

These are representative values selected from the user's supplied ranges. Conventional labels describe intended tradeoffs; they do not guarantee factuality, quality, or creativity. Temperature rescales logits; top-k and top-p truncate candidate tokens; Min-p retains tokens relative to the most likely token. Avoid stacking restrictive filters: the creative preset uses Min-p with top-p=1 and top-k disabled.

## Runtime adaptation

Before sampling, check which controls the runtime actually supports. Do not silently claim a preset was applied when a setting was ignored. If implementing a missing control, apply presence/frequency penalties to logits before temperature scaling, then apply the selected token filters in a documented order. Min-p uses a probability threshold relative to the highest-probability token after temperature scaling. Validate custom sampler math on small known logits, including ties, zero penalties, and a forced single candidate.

If the model is a base or continued-pretraining checkpoint, say so beside the samples: it may complete text rather than follow chat instructions. Use the model's own tokenizer and stop-token conventions. For a matched comparison, reuse the exact prompt and random seed for every preset; generate multiple seeds only when sampling variability itself is under review.

## Review record

Record model/checkpoint identity, prompt, tokenizer, seed, max new tokens, all active filters and penalties, stop rule, runtime, and raw output. Separate human observations from measured metrics. Do not treat one prompt or a visual preference as an evaluation benchmark.

## Sources

- Hugging Face Transformers generation controls: https://huggingface.co/docs/transformers/main_classes/text_generation
- Min-p sampling paper: https://arxiv.org/abs/2407.01082
- Frequency and presence penalty names and semantics are runtime-specific; verify the chosen runtime's primary documentation before applying them.
