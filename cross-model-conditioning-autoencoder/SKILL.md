---
name: cross-model-conditioning-autoencoder
description: >
  Distill a heavy frozen diffusion text encoder (e.g., 15 GB gemma4-12b-with-proj
  for LTX-2.5) into a lighter frozen GGUF student (e.g., Qwen3.5-4B-Q6_K) via a
  < 50 MB Cross-Model Bottleneck Autoencoder / Perceiver Cross-Attention
  Resampler trained purely offline on cached teacher-student conditioning
  tensors. Use when swapping a large ComfyUI text encoder for a fast lighter
  LLM, building self-supervised prompt-corpus caching pipelines, or gating a
  conditioning bridge with Tier-1 latent parity and Tier-2 downstream video
  unit tests (including null-text negative controls).
status: active
last_validated: 2026-12-25
validation_method: live container probe + smoke run
---

# Cross-Model Conditioning Autoencoder (Perceiver Bridge)

## Core Thesis

Replace a multi-gigabyte frozen diffusion text encoder (`15 GB`
`gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors`) with a lighter
frozen GGUF student (`~3 GB` `Qwen3.5-4B-Q6_K.gguf`) without fine-tuning either
backbone or the diffusion DiT.

This is a **cross-model bottleneck bridge** (not a same-space autoencoder):

```
text prompt
  └─ frozen Qwen3.5-4B GGUF ──► X [B, L_q, D_q]
                                    │
                                    ▼
                        learned queries Q [K, d_model]
                        cross-attention × n_layers
                                    │
                                    ▼
                        low-rank bottleneck Z [B, K, d_bottleneck]   (< 50 MB)
                                    │
                        ┌───────────┴───────────┐
                        ▼                       ▼
             video_head → Ŷ_vid         audio_head → Ŷ_aud
                [B, K, 4096]               [B, K, 2048]
                        └───────────┬───────────┘
                                    ▼
              Ŷ_ltx [B, K, 6144]  (matches LTXAVTEModel dual_linear contract)
```

Why cross-attention resampling is mandatory:
1. **Tokenizer mismatch (`L_qwen ≠ L_gemma`):** token-for-token MLP alignment breaks.
2. **Multi-layer aggregation mismatch:** LTX-2.5's `gemma4-12b-with-proj`
   aggregates intermediate Gemma layers into dual linear projections
   (`text_embedding_projection.video_aggregate_embed` `[4096, 188160]` and
   `audio_aggregate_embed` `[2048, 188160]`), emitting `[B, L, 6144]` with
   `extra={"unprocessed_ltxav_embeds": True}`.
3. **Bottleneck regularization (`d_bottleneck`):** compresses noisy cross-space
   features into a compact conditioning manifold so a `< 50 MB` adapter generalizes
   instead of memorizing prompt tokens.

### Loss (Split Across Video & Audio Slices)

Compute loss separately on `vid = [..., :4096]` and `aud = [..., 4096:]` so the
larger video slice cannot drown out audio conditioning:

```python
loss = (
    mse_seq(y_hat_vid, y_vid)
    + mse_seq(y_hat_aud, y_aud)
    + 0.5 * (1.0 - cos_pool(y_hat_vid, y_vid))
    + 0.5 * (1.0 - cos_pool(y_hat_aud, y_aud))
    + 0.25 * ((norm_ratio(y_hat_vid, y_vid) - 1.0) ** 2
              + (norm_ratio(y_hat_aud, y_aud) - 1.0) ** 2)
)
```

Norm-ratio regularization is load-bearing: diffusion cross-attention destabilizes
when `‖Ŷ‖ / ‖Y‖` drifts even if cosine similarity appears high.

---

## Self-Supervised Dataset & Two-Pass Offline Caching

No paired videos and no manual labels are required — only a diverse **text prompt
corpus** (`5k–20k` prompts for production; `64` prompts for smoke verification):

- Stratify across: `camera` motion, `blocking` (multi-character positions),
  `lighting`/atmosphere, visual `styles`, `audio_sfx` cues, `short` & `long`
  prose lengths, and target domain prompts (e.g., Dragonlance, MoM fantasy).
- Hold out **10%** (stratified) for Tier-1 latent eval; include an empty
  `null_control` prompt.
- **Two-pass checkpointed caching** (neither LLM stays resident during training):
  1. **Teacher pass:** load frozen `gemma4-12b-with-proj` once, encode all
     uncached prompts → save `teacher.pt` (`FP16`, `y`, `y_pool`, `y_resamp`),
     unload & `torch.cuda.empty_cache()`.
  2. **Student pass:** load frozen `Qwen3.5-4B-Q6_K.gguf` once, encode all
     uncached prompts → save `student.pt` (`FP16`, `x`), unload & clear cache.
  3. **Bridge training:** train purely on cached `(student.pt, teacher.pt)` in
     minutes on a 16 GB GPU (e.g., Quadro P5200 `sm_61`).

Always checkpoint each pass to disk so interruptions resume without re-encoding.

---

## Two-Tier Evaluation Gate (Mandatory Before Promotion)

| Gate | Metrics (Held-Out Set) | Pass Discipline |
|---|---|---|
| **Tier 1 — Latent Parity** | `cos_pool` (vid & aud), `rel_l2` / `mse` (vid & aud), `norm_ratio = ‖Ŷ‖ / ‖Y‖` (vid & aud), parameter count & file size (`< 50 MB`) | Compare directly against a **zero-input / null-text baseline** on the exact same held-out split; finite values, zero NaNs. |
| **Tier 2 — Downstream Video Unit Tests** | Fixed-seed renders (`≥ 5` prompts): `VideoPhiGate` parity, frame SSIM/LPIPS vs `gemma4-12b` teacher, **text-only T2V + audio-cue adherence**, **null-text negative control**, cold/warm latency & VRAM delta | **Trap:** multi-guide I2V (where keyframes carry ~85% of pixels) can mask a broken text encoder. Always verify T2V text-only prompts and confirm the null-text control degrades clearly. |

Never promote a bridge checkpoint into production workflows on Tier-1 cosine
alone.

---

## Container Execution Protocol (`192.168.3.17`)

Run inside the active `comfyui` container so PyTorch (`2.6.0+cu126`), CUDA,
`comfy`, `safetensors`, and `/default-comfyui-bundle/ComfyUI/models` match
production identically. Store all scripts, caches, checkpoints, and reports in
the bind-mounted shared directory:

- **Host:** `/home/user/ComfyUI/output/cond_bridge/`
- **Container:** `/default-comfyui-bundle/ComfyUI/output/cond_bridge/`
- **Windows SMB (read-only):** `Y:\comfyui\output\cond_bridge\`

### Fail-Closed GPU Contention Guard (Required)

Before any CUDA work inside `docker exec comfyui`, verify ComfyUI's queue is
empty (`queue_running == []` and `queue_pending == []`) and POST `/free` to
unload resident models. Abort immediately if busy — never collide on P5200 VRAM.

### Standard Pipeline Commands

```bash
# Stage 0: Verify exact shapes, dtypes, norms, load times, and VRAM
docker exec comfyui /venv/bin/python3 \
  /default-comfyui-bundle/ComfyUI/output/cond_bridge/probe_encoders.py

# Stage 1: Checkpointed two-pass teacher/student cache (resumable)
docker exec comfyui /venv/bin/python3 \
  /default-comfyui-bundle/ComfyUI/output/cond_bridge/cache_teacher_student.py \
  --prompts /default-comfyui-bundle/ComfyUI/output/cond_bridge/prompts_seed.jsonl \
  --out-dir /default-comfyui-bundle/ComfyUI/output/cond_bridge/cache_smoke

# Stage 2: Train < 50 MB bridge on cached tensors + emit eval_tier1.json
docker exec comfyui /venv/bin/python3 \
  /default-comfyui-bundle/ComfyUI/output/cond_bridge/train_bridge.py \
  --cache-dir /default-comfyui-bundle/ComfyUI/output/cond_bridge/cache_smoke \
  --prompts /default-comfyui-bundle/ComfyUI/output/cond_bridge/prompts_seed.jsonl \
  --out-dir /default-comfyui-bundle/ComfyUI/output/cond_bridge
```

---

## Pitfalls & Notes
- Check `custom_nodes/gguf` compatibility for `qwen35` GGUFs; if a GGUF lacks
  an embedded tokenizer or mismatches `qwen35_4b`, verify `tokenizer_json` or
  switch to a compatible Qwen3.5/Qwen3-VL student checkpoint before scaling up.
- On Pascal `sm_61` (P5200), keep `FP16`/`FP32` math in the bridge trainer (avoid
  `bf16`-only kernels or `fp8_scaled`).
- Remember `comfy/text_encoders/lt.py`'s `LTXAVTEModel` outputs
  `unprocessed_ltxav_embeds: True` — match that exact pre-connector contract OR
  explicitly hook the post-connector register space if you want zero connector
  compute at inference time.
