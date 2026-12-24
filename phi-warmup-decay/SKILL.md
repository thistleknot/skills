---
name: phi-warmup-decay
description: "Sharply controlled Fibonacci/phi quantile ladders for stacked-sampler warmup-and-decay pipelines (latent upscale between samplers, step decay, gain/volume staging) and context-primed VLM visual tagging. Use when tuning multi-stage ComfyUI video/image samplers (LTX-2.5, Wan2.2, MiniMax H3), setting denoise/sigma/blend/gain transitions, or prompting cheap VLMs on tiny/low-res sprites."
---

# Phi Warmup-Decay & Stacked-Sampler Staging

Control multi-stage transitions (samplers, latent upscales, audio/volume gain chains, denoise/blend weights) along a **Fibonacci/phi quantile ladder** so each phase has a distinct role without muddying boundaries.

## 1. The Fibonacci / Phi Quantile Ladder

Use discrete phi-spaced anchor points instead of arbitrary linear steps:

- **Full ladder (`%`):** `1, 2, 3, 5, 8, 11, 13, 21, 34, 45, 55, 66, 79, 87, 89, 92, 95, 97, 98, 99`
- **Medium ladder (`%`):** `3, 5, 8, 11, 13, 21, 34, 45, 50, 55, 66, 79, 87, 89, 92, 95, 97`
- **Coarse phase splits (`%`):** `8, 21, 50, 79, 92` (tail anchor `8`, head anchor `92`)
- **Mid-cluster (`%`):** `13, 34, 45, 55, 66, 87`
- **Fine tail / quantile axis:** `.50, .55, .66, .79, .87, .92, .95, .97`
  - **Tail projection (`> .97`):** Project values outside `.97` into `(0.97, 1.0]` using the empirical stats / CDF of the stratified quantile strata below `.97`.
- **Above-1.0 scale-up ladder:** `1.0, 1.03, 1.05, 1.08, 1.13, 1.21, 1.34, 1.45, 1.5` (for resolution/latent scale factors, multipliers, or overshoot).

### Bounded Range -> Box-Cox / PDF Warp -> Phi Quantile Index
For parameters with skewed or non-linear operating density (e.g. `CFG`, `shift`, `LR`, `denoise`):
1. Pre-plan `[min, max]` and **warp the space via Box-Cox (or empirical PDF/CDF)** so density is normalized before placing points, rather than mapping linearly.
2. Sample the **symmetric `1 - x` Fibonacci ladder** (`0, 0.01, 0.03, 0.05, 0.08, 0.13, 0.21, 0.34, 0.45, 0.55, 0.66, 0.79, 0.87, 0.92, 0.95, 0.97, 0.99, 1`) in that warped `[0, 1]` quantile space, then invert back to raw parameter values.
3. Subsample to keep multi-knob grids tiny, then zoom only into the winning bracket `[a, b]`:
   - **6-pt default:** `[0.03, 0.13, 0.34, 0.66, 0.87, 0.97]` (`27×` smaller 3-knob grid vs 18 pts)
   - **5-pt ultra-cheap:** `[0.08, 0.21, 0.50, 0.79, 0.92]` (`46.7×` smaller; skips edges)
   - **4-pt fast multi-knob:** `[0.08, 0.34, 0.66, 0.92]` (`91.1×` smaller)

### Stacked Gain / Volume Example
Chain stages with stepped phi-ladder attenuation so each stage stays in its clean headroom band (total gain = product):
- Stage 1 (OS / source): `0.87`
- Stage 2 (App / mixer): `0.79`
- Stage 3 (Output / speakers): `0.66`

## 2. Warmup -> Light Latent Upscale -> Step-Decay (Stacked Samplers)

Order models from **strongest motion/expression/audio warmup** -> **light spatial upscale** -> **low-sigma detail decay**, scaling **steps down** as resolution goes up.

### Hard Latent Compatibility Rule
Latent upscalers only connect samplers sharing the **same** VAE latent space:

| Family | Latent Channels | Spatial / Temporal Stride | Valid Direct Latent Handoff |
|---|---:|---|---|
| **LTX-2.5** | `128` | `32×` / `8×` (`8k+1`) | `LTXVLatentUpsampler` (`ltx-2.5-latent-spatial-upscaler-x2-bf16-1.0.safetensors`) |
| **MiniMax H3** | `24` (vid) | `16×` / `4×` (`4k+1`) | H3-specific latent upscaler only |
| **Wan2.2-TI2V-5B** | `48` | `16×` / `4×` (`4k+1`) | Wan2.2-5B only (`wan2.2_vae.safetensors`) |
| **Wan2.2-14B / Wan2.1** | `16` | `8×` / `4×` (`4k+1`) | Wan2.1 / 14B only (`wan_2.1_vae.safetensors`) |

- **Cross-family chains** (e.g. `MiniMax H3 -> LTX-2.5` or `LTX-2.5 -> Wan2.2`) MUST roundtrip through pixel space (`VAE decode -> light resize (~1.5x) -> target VAE encode`).

### Reference LTX-2.5 Two-Stage Pattern (`ComfyUI` / `16 GB` P5200)
1. **Warmup (low-res, stride-aligned `32×`, more steps):**
   - `416x256` (`73` or `81` frames, satisfies both `8k+1` and `4k+1`), `8` distilled steps (`1.0, 0.99375, 0.9875, 0.98125, 0.975, 0.909375, 0.725, 0.421875, 0.0`), `euler`, `cfg=1.0`, joint video+audio latent.
2. **Latent Spatial Upscale (`2×` -> `832x512`):**
   - `LTXVSeparateAVLatent` -> `LTXVLatentUpsampler` -> `LTXVImgToVideoInplace` (align warmup/decay strength, e.g. `0.85/0.85` or `1.0/1.0`).
   - **Freeze / preserve Stage-1 audio:** Decode `sep_s1[1]` directly (or zero-mask `audio_latent` before Stage 2) so Stage 2 does not re-noise finished audio.
3. **Decay (full-res, fewer steps):**
   - `3` distilled decay steps (`0.909375, 0.725, 0.421875, 0.0`), deterministic `euler`, `VAEDecodeTiled` -> optional `RealESRGAN_x2` post-decode.
- **Anti-pattern:** Never run low-denoise post-diffusion (`denoise=0.25–0.35`) to fix broken eyes/anatomy — fix anatomy in Warmup, and use Decay only for sharpness/texture.

## 3. Cheap VLM Context-Priming (SAM-Like Tiny-Pixel Tagging)

When using a cheap VLM (e.g. Qwen on OpenRouter) to transcribe or classify tiny/low-res sprites or cropped units:
- Wrap supporting context explicitly as `Context:\n\n{supporting context}`.
- Include:
  1. Target **filename** and **sibling filenames** from the same setting/pack so the VLM infers the domain ontology (e.g. fantasy units, medieval market props).
  2. **Few-shot before/after image pairs** of other units so the VLM focuses on SAM-like conceptual parts inferred from tiny pixels rather than generic captions.
