---
name: gguf-training
description: Train LoRA, QLoRA, or translation adapters on top of frozen GGUF models (Unsloth direct GGUF training with gguf_packed/offload_layers) and merge/quantize adapter stacks to GGUF without QDoRA drift (rl_v2 serve_merge). Use when fine-tuning directly on a GGUF checkpoint on low-VRAM GPUs, mapping a lighter frozen GGUF into another model's conditioning space, or merging/quantizing LoRA stacks to GGUF.
---

# GGUF Training & Adapter-on-Frozen-GGUF Protocol

Two complementary patterns depending on whether you are **training directly on a frozen GGUF** (low VRAM, no 16-bit base download) or **merging a multi-stage adapter stack into a served GGUF**:

---

## Pattern A — Train an Adapter Directly on a Frozen GGUF (Unsloth)

Use when VRAM is tight (8–16 GB, e.g., P5200) or you want to map a lighter frozen GGUF through an adapter (LoRA / projection MLP / cross-attention resampler) without downloading full `bf16` weights.

1. **Load frozen GGUF with packed weights:**
   - Enable `gguf_packed = True` so weights stay quantized in GPU memory and dequantize on the fly via Triton kernels (minimal throughput hit, ~5–10% when offloading).
   - For models larger than VRAM, set `offload_layers = "auto"` (SSD/RAM offloading).
   - Use `UD-Q4_K_XL` / `Q5_K_M` / `Q6_K` / `Q8_0` GGUFs (prefer `Q5_0`/`Q5_K_M`/`Q6_K` over `fp8_scaled` on Pascal `sm_61` without FP8 tensor cores).
2. **Train only the adapter on top:**
   - **LoRA / QLoRA:** Attach LoRA to target linear projections while keeping the GGUF base frozen.
   - **Cross-model translation adapter:** Cache target conditioning tensors `Y` from the heavy teacher (e.g. `gemma4-12b-with-proj`), freeze the lighter GGUF backbone, and train a small MLP + cross-attention resampler (`< 50 MB`) with `MSE + cosine` loss to map lighter hidden states `X → Y`.
3. **Export / Serve:**
   - Export the LoRA adapter directly for `llama.cpp --lora` (keeps the base GGUF untouched and reusable), or merge against a `bf16` base if one is available.

Reference: `https://unsloth.ai/docs/get-started/fine-tuning-llms-guide/gguf-training`

---

## Pattern B — Multi-Stage LoRA Stack → `bf16` Merge → GGUF (`rl_v2` `serve_merge`)

Use when training multiple sequential/additive LoRAs (e.g., CPT → SFT → RL) and quantizing once at the end for serving (`llama-server` / Ollama).

1. **Never merge onto a quantized base** (avoids QDoRA / compounding quantization error).
2. **Sum / merge additive LoRAs onto the `bf16` base** end-to-end (`C:\Users\user\Documents\dev\rl_v2\archive\adapter_injection\serving\serve_merge.py`).
3. **Convert & quantize once via `llama.cpp`:**
   - `convert_hf_to_gguf.py` → `.f16.gguf`
   - `llama-quantize` → target quant (`Q4_K_M` or `Q8_0`).
4. **Post-quantization parity gate (required):**
   - Verify GGUF vs full-precision `bf16` reference on a fixed probe set (`cos >= 0.9995`, zero decision/sign flips).

---

## Guardrails
- Keep `numpy==1.26.4` pinned in ComfyUI/P5200 sidecar environments when mixing GGUF/video tooling.
- For ComfyUI diffusion nodes that patch `comfy.ops` directly (e.g., `SnapRef-Moss`), **do not** feed `LoaderGGUF` (`GGMLTensor`) if the node expects standard `UNETLoader` tensors — verify with a 1-frame `KeyframeGate` before sweeping.
- **conv_state trap in step decoding (AHA-20261224-011):** When decoding a conv-augmented model (e.g., `hf_v2_export.py`, Mamba/short-conv) with `use_cache=True`, carry the full cache state — including the `conv_state` buffer — across decode steps. Without it, the left conv taps are zero-padded on every generated token, silently diverging from training. Verify decode-vs-train parity on a fixed probe set.
