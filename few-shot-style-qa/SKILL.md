---
name: few-shot-style-qa
description: Converge game/mod visual assets (units, buildings, wonders, advances, governments, terrain tiles) onto one cohesive high-fidelity aesthetic using 3 passes of 20-sample randomly drawn generated-only few-shot contact sheets on local ComfyUI (192.168.3.17:8188), bounding-box scale normalization, exterior+interior edge defringing, and visual contact-sheet QA.
---

# Few-Shot Style & Scale QA

Converge an entire visual dimension (units, buildings, wonders, advances, governments, tile improvements, terrain) onto a single cohesive aesthetic without drifting toward low-res original/stock game art.

## Core Rules

1. **Local ComfyUI (`http://192.168.3.17:8188`) only.**
   - Use Klein-9B (`flux3-image-klein-int8-convrot.safetensors`, `steps=4`, `512x384`) or `Z-Image-Turbo` with checkpointing to `.tmp/gen_cache*/`.
   - Before launching, check `/queue` on `192.168.3.17:8188`; if another heavy job is running, apply `model-contention-backoff`.
2. **Cross-dimension + generated-only anchor pool (exclude ALL original/stock art from style refs).**
   - Anchor the target "'in' style" with high-fidelity cross-dimension generated examples (`Advances`, `Wonders`, `Buildings`, `Grassland`/`Forest`) alongside **20 randomly chosen generated assets** (`5×4` mini sprite sheet, `640×480`) from the current dimension as `REF_MOM_STYLE` (`node 5`) to identify "odd man out" outliers without drifting or overfitting.
   - Never include original/stock game sprites in the style reference pool; stock assets may only be used as a temporary `img2img` geometry base (`REF_GEOMETRY`) until re-rendered into the consensus style.
3. **Never pass a multi-item `REF_MOM_STYLE` sheet with empty `REF_GEOMETRY`.**
   - `ReferenceLatent` in Flux-Klein clones subjects if `REF_GEOMETRY` (`node 4`) is omitted.
   - Always supply `REF_GEOMETRY` (`node 4`) with the target asset's pose/composition (brightness-enhanced ~`1.35x` if the source is a dark silhouette on black).
4. **3-Pass Bounded Convergence (`< 15 min` per pass):**
   - **Pass 1:** Re-style remaining stock/non-generated dimensions (e.g., `Governments`, legacy `Buildings`/`Wonders`, and the top `12–20` style-outlier units) against the `20`-sample generated sheet.
   - **Pass 2 & Pass 3:** Sample `20` random generated assets from the newly upgraded pool and harmonize the next `20`-asset batch per pass until the entire sheet shares one cohesive lighting, contrast, and painterly finish.
   - Never exceed ~25–30 calls per batch (`~20–24s` each on Quadro P5200 -> `~9–11 min` per pass).
5. **Scale Normalization + Exterior & Interior Edge Defringing:**
   - Normalize foreground bounding boxes per size class (e.g., `0.66` vertical fill for small creatures like goblins/dwarves/sprites, `0.72` for slender humanoids, `0.84` for standard/mounted/giant units, width-clamped `<= 0.78`).
   - Clean gray anti-aliased halos **everywhere near any black/cutout edge** (both exterior borders AND interior gaps between legs/arms/weapons) by seeding pure/near-black pixels (`max <= 16`) everywhere and running 2–3 conservative `1px` edge passes (`sat <= 16`, with a lower `max <= 48` threshold for monochrome dark-armor sprites).
6. **Verify visually after every pass:**
   - Rebuild sprites (`tools/build_sprites.py` where `.SPR` map tokens apply) and contact sheets (`tools/dimension_sheets.py`).
   - Inspect the regenerated PNG contact sheets directly (`read_file`) before starting the next pass or committing.
