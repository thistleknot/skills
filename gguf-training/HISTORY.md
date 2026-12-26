# HISTORY — gguf-training

## 2026-12-26 — AHA-20261224-011 consolidated (stage 1)
- Added Guardrails bullet: conv_state trap in step decoding with `use_cache=True` — a missing `conv_state` buffer zero-pads conv taps every token and diverges from training; verify decode-vs-train parity.
- Source: `span_sha1:d9a87d2274` (opencode:agy:22d81e3c-f119-4691-b576-1a70ee424caa#traj=1491), via C:\Users\user\.harness\aha_prompts.md sleep-recollection.
