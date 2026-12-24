---
name: comfyui-search
description: >
  Fast, bounded A/B testing and parameter search for ComfyUI video and image pipelines on 192.168.3.17
  (16 GB Quadro P5200). Tests post-decode stages on existing renders first, runs 33-41 frame bounded
  diffusion probes (< 15 min) with pinned seeds, checks both visual frames and ffmpeg volumedetect,
  and promotes winners into atomic .api.json + .bat pipelines. Use when tuning ComfyUI video/image
  settings, debugging blurriness or silent audio, or comparing LoRA/shift/step combinations.
---

# ComfyUI Bounded Search & A/B Testing

Never burn 30+ minutes on a full 124-frame diffusion run to test a hypothesis. Separate post-decode effects from diffusion changes, bound every probe under 15 minutes, and verify both video frames and audio levels.

## Workflow

### 1. Isolate Post-Decode Improvements First (~30-60s)

Before re-running diffusion, test whether post-processing solves the defect on an **already-generated** clip:
1. Copy the existing `.mp4` into ComfyUI's `input/` inside the container (`docker exec comfyui cp ... /default-comfyui-bundle/ComfyUI/input/`).
2. Submit an atomic post-decode `.api.json` graph:
   `LoadVideo` -> `GetVideoComponents` -> `UpscaleModelLoader` (`RealESRGAN_x2.pth` / `4x-UltraSharp.pth`) -> `ImageUpscaleWithModel` -> `CreateVideo` (preserving `audio` + `fps`) -> `SaveVideo`.
3. Compare the upscaled output against the raw `480x288` render at the same timestamp before touching sampler/LoRA settings.

### 2. Bound Diffusion Probes (< 15 min per Run)

When testing sampler, `shift_video`, LoRA strength, or step count:
1. **Pin controls:** Keep `noise_seed`, `prompt`, `ref_image`, and `width x height` (`480x288` or `512x288`) identical across runs.
2. **Shrink frame count, not resolution:** Drop `length` to **`33-41` frames** (`~1.5-2.3s`) and `steps` to **`6-8`** (`~3-6 min` on P5200) instead of running `124` frames (`~33 min`).
3. **Vary at most 1-2 interacting knobs per round** (e.g., `shift_video` `12.0 -> 6.0` + `fl2v_turbo` `0.0 -> 0.5`).
4. **Chain post-decode upscale directly** when evaluating final display sharpness (`decode_video -> ImageUpscaleWithModel -> CreateVideo -> SaveVideo`).

### 3. Verify Both Modalities & Fetch Reliably

1. Poll `http://192.168.3.17:8188/history/<prompt_id>` for `status_str == "success"` and read the exact `subfolder`/`filename`.
2. If `Y:\comfyui\output\...` SMB cache lags, fetch directly via `scp`:
   ```powershell
   scp -o BatchMode=yes "root@192.168.3.17:/home/user/ComfyUI/output/<subfolder>/<filename>" "C:\Users\user\Documents\ComfyUI\output\<local_name>.mp4"
   ```
3. **Visual check:** Inspect matching timestamps (`00:01` / `00:02`) side by side for edge sharpness, face/eye fidelity, and artifacts.
4. **Audio check:** Never assume an AAC stream has audible sound—run `volumedetect` on `.17`:
   ```bash
   ffmpeg -i <video.mp4> -af volumedetect -f null - 2>&1 | grep -iE 'mean_volume|max_volume'
   ```
   (`mean_volume ~ -51 dB` = effectively silent; `~ -37 dB` or higher = audible foley.)

### 4. Promote Winners to Atomic Pipeline

1. Only run full `124`-frame renders after the bounded probe wins on both visual quality and audio.
2. Keep each stage as an atomic `.api.json` (`SnapRef-Moss`, `MiniMax H3`, `RealESRGAN_x2`, `CoWTracker2`, `WanVideo ATI`, `ActionMeshV2`) chained by `.bat` / Python API scripts using the standardized input contract (`image_n`, `video_n`, `text_prompt`, `tracks_json`, `mask_n`).
3. Sync `C:\Users\user\Documents\ComfyUI\AGENTS.md` and `root@192.168.3.17:/home/user/ComfyUI/AGENTS.md` whenever defaults change.
