---
name: comfyui
description: Drive the local/LAN ComfyUI server on 192.168.3.17:8188 (sd-worker:moss-kitchen37, ComfyUI v0.41.0, Quadro P5200 16GB Pascal) for Klein-9B multi-image blending, Z-Image-Turbo pixel-art polishing, MOSS-Image, Krea-2 + IdeoKrea, MiniMax H3 video+audio, and GNM/GMR v4 assets. Use whenever generating, upscaling, refining, or converting art/video assets via 192.168.3.17 or Y:\ComfyUI\comfyui-dockerfiles.
---

# ComfyUI Asset & Video Pipeline (`192.168.3.17:8188`)

## Server & Storage Map

- **API Endpoint:** `http://192.168.3.17:8188` (`sd-worker:moss-kitchen37`, `ComfyUI v0.41.0`, PyTorch `2.6.0+cu126`, GPU: Quadro P5200 `sm_61` 16 GB VRAM — **no hardware `mxfp8` / `fp8` Tensor Cores**).
- **Host / Docker repo (read-only over SMB `Y:\`, writable via `ssh root@192.168.3.17`):**
  - `Y:\ComfyUI\comfyui-dockerfiles\AGENTS.md` (`/home/user/ComfyUI/comfyui-dockerfiles/AGENTS.md`)
  - `Y:\ComfyUI\comfyui-dockerfiles\MODEL_CAPABILITY.md` (P5200 `sm_61` 16 GB VRAM compatibility & timings)
  - `Y:\ComfyUI\comfyui-dockerfiles\guides\INDEX.md` (`ltx-2.5`, `wan-2.3`, `z-image`, `klein-9b`, `ideokrea`, `moss`, `sdxl-turbo`, plus `..\minimax-h3-guide.md`)
  - `Y:\ComfyUI\comfyui-dockerfiles\workflows\golden\INDEX.md` (`8` golden workflows)
  - `Y:\ComfyUI\comfyui-dockerfiles\start.sh` (must launch with `IMAGE=sd-worker:moss-kitchen37 ./start.sh`)
- **Models mount (`Z:\models\` → `/mnt/external/models/` → `/default-comfyui-bundle/ComfyUI/models/`):**
  - `Z:\models\gnm\` (`gnm-v4`, `gmr-v4`, `glr-v4`, `gnm-expression-mapper-v4`)
  - `Z:\models\unet\krea2_turbo-Q5_K_M.gguf`, `Z:\models\loras\IdeoKrea-test.safetensors`, `Z:\models\loras\krea2_turbo_lora_rank_64_bf16.safetensors`
- **Local launchers, workflows, and outputs (`C:\Users\user\Documents\wiki\comfyui\`):**
  - `refine_mom_image.bat` + `run_mom_refine.py` + `mom_image_refine.api.json`
  - `run_minimax_h3.bat` + `minimax h3\run_minimax_h3.py` + `minimax h3\minimax_h3_improved.api.json`
  - `klein_flux3_mom_blend.api.json`
  - `comfyui prompts.md`, `comfyui resources.md`, `output\`
- **Server-side workflows (`Y:\ComfyUI\comfyui-dockerfiles\workflows\`):**
  - `reference\klein_flux3_mom_blend.api.json`
  - `reference\KREA2_ULTRA_WORKFLOW-V2.json`
  - `zimage\mom_image_refine.api.json`
  - `minimax\minimax_h3_mom_480x288.api.json`
- **MoM mod asset roots:**
  - Original MoM extracted PNGs (`17,559` PNGs / `113` sheets): `H:\mom\extracted_pngs\` & `C:\Users\user\Documents\wiki\games\mom\artwork\INDEX.md`
  - MoM scenario staging & Phase sheets: `C:\Users\user\Documents\wiki\games\mom\` (`PHASE1_CITIES_SHEET.png`, `AB_KLEIN_ZIMAGE_MOSS.png`, `ASTRA_TOTAL_CONVERSION_ASSESSMENT.md`)
  - CTP2 build/encode tools: `H:\Program Files(x86)\Activision\Call To Power 2\tools\` (`makespr.py`, `dimension_sheets.py`, `build_sprites.py`)

## Verified Model & Loader Pairings

| Pipeline | UNET / GGUF | `CLIPLoader` | VAE | Critical Settings |
|---|---|---|---|---|
| **Klein-9B blend** | `flux3-image-klein-int8-convrot.safetensors` | `qwen3vl_4b_int8_convrot.safetensors` (`type=flux3`) | `flux2-vae.safetensors` | Must use `type=flux3` (20480-wide context); `steps=6`, `cfg=1.0`, `euler`, `Flux2Scheduler` |
| **Z-Image-Turbo polish** | `z_image_turbo_fp8_e4m3fn.safetensors` | `qwen_3_4b.safetensors` (`type=lumina2`) | `ae.safetensors` | `elusarca-pixel-art-zimage.safetensors` (`0.45`), `ModelSamplingAuraFlow` (`shift=3`), `denoise=0.30`, `steps=8`, `cfg=1.0` |
| **MOSS-Image SFT** | `moss_image_sft_bf16.safetensors` | `qwen3vl_8b_fp8_scaled.safetensors` (`type=moss_image`) | `flux2-vae_small.safetensors` | `er_sde`, `bong_tangent`, `steps=8`, `cfg=1.0` |
| **Krea-2 + IdeoKrea** | `krea2_turbo-Q5_K_M.gguf` (`LoaderGGUF`) | `qwen3vl_4b_int8_convrot.safetensors` (`type=krea2`) | `qwen_image_vae.safetensors` | `IdeoKrea-test.safetensors` + `krea2_turbo_lora_rank_64_bf16.safetensors` (`0.2`); `Q5_K_M` avoids `mxfp8` on P5200 |
| **MiniMax H3** | `minimax_h3_ref2va_pruned-Q5_0.gguf` (`LoaderGGUF`) | `qwen3vl_32b_heretic_minimax_h3_nvfp4.safetensors` (`type=minimax`) | `minimax_h3_video_vae_fp16.safetensors` + `minimax_h3_audio_vae_fp32.safetensors` | `minimax_h3_fl2v_turbo_4step_v1.1...` (`0.5`), `MiniMaxH3SigmaShift` (`6.0`/`3.0`), `steps=4` |
| **LTX-2.5** | `LTX-2.5-Distilled-Q4_K_M` (`LoaderGGUF`) | `gemma4-12b-with-proj-ltx-2.5-comfy-int8-convrot.safetensors` (`type=ltxv`) | `ltx-2.5-video-vae-bf16.safetensors` + `ltx-2.5-audio-vae-bf16.safetensors` | Requires `colour-science==0.4.7` (`numpy==1.26.4` pinned) |
| **Wan 2.1 VACE / 2.2 TI2V** | `Wan2.1_14B_VACE-Q5_0.gguf` / `Wan2_2-TI2V-5B-Turbo-Q6_K.gguf` (`LoaderGGUF`) | `umt5-xxl-encoder-Q5_K_M.gguf` (`type=wan`) | `wan_2.1_vae.safetensors` / `wan2.2_vae.safetensors` | Use GGUF/FP16 on P5200 (avoid `fp8_scaled`) |

## Hard-Won Guardrails

1. **CTP2 `.SPR` vs `.til`/`.tga` color formats:** Base `.SPR` sprites (`GC*.SPR`, `GU*.SPR`, `GG*.SPR`) are **RGB565** (`(v >> 11) & 31, (v >> 5) & 63, v & 31`). Decoding them as RGB555 produces neon pink/green corruption. Conversely, `.til` tilesets and picture `.tga` files (`160×120`, `250×150`) are **16-bit RGB555** (`bpp=16, desc=0x0`), and masked UI buttons (`42×52`) are **16-bit ARGB1555** (`bpp=16, desc=0x1`).
2. **Z-Image runner defaults:** Always match `mom_image_refine.api.json` (`--lora-strength 0.45 --denoise 0.30 --early-res 512 --denoise-late 0.0`) when refining Klein outputs or pixel sprites.
3. **MiniMax H3 prop continuity & audio:** Keep 5s shots (`124` frames) to one physical action with explicit hand/prop positions. `non-narrative music: N/A` stops score but not speech babble — add `"No speech, dialogue, whispers, or singing; mouths remain closed"` with physical `Audio:` foley, or disconnect `CreateVideo.audio` for silent/external scoring.
4. **SMB vs SSH:** `Y:\ComfyUI\comfyui-dockerfiles` is read-only over SMB; use `scp` / `ssh root@192.168.3.17` to write workflows or markdown updates.
5. **Thematic Modder Anchor Rule:** Never ship chintzy or off-style icons; feed the closest matching CTP2 UI/sprite asset (e.g., the Great Library book button) into **Klein-9B (`flux3`)** + **Z-Image-Turbo** so the new asset inherits exact CTP2 chrome, lighting, and perspective.
