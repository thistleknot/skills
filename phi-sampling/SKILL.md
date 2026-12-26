---
name: phi-sampling
description: Layered Phi Quantile Sampling (Fibonacci 1-x ladder + optional 0.50 midpoint, Box-Cox pre-warp, SME prior gate, multiplicative MMR subselection, coarse-to-fine zoom, and Phi temporal video coherence grids). Use when sweeping hyperparameters, ComfyUI parameters (CFG, Denoise, Shift, Steps, LR), or sampling video frames to inspect coherence without wasting budget on dead tails or redundant midpoints.
---

# Layered Phi Sampling

## Core Pipeline (5 Layers)

1. **Layer 1 — Canonical Phi Quantile Ladder (`PHI_LADDER_18` / `PHI_LADDER_19`)**
   - Base 18-rung symmetric `1 - x` Fibonacci ladder:
     `0.00, 0.01, 0.03, 0.05, 0.08, 0.13, 0.21, 0.34, 0.45, 0.55, 0.66, 0.79, 0.87, 0.92, 0.95, 0.97, 0.99, 1.00`
   - **Optional `.50` midpoint (`include_midpoint=True` → `PHI_LADDER_19`):** Keep `0.50` when a center anchor is useful; omit it (`PHI_LADDER_18`) whenever you want to **break symmetry** and avoid clustering at the median.
   - Standard subsets:
     - `4-pt Fast`: `(0.08, 0.34, 0.66, 0.92)`
     - `6-pt Default`: `(0.03, 0.13, 0.34, 0.66, 0.87, 0.97)`
     - `Scale > 1.0`: `(1.00, 1.03, 1.05, 1.08, 1.13, 1.21, 1.34, 1.45, 1.50)`

2. **Layer 2 — Box-Cox Pre-Warp (`boxcox_inv` / `boxcox_fwd`)**
   - Map `u ∈ [0, 1]` into the parameter's natural geometry before sampling, then invert:
     - `λ = 0.0` (log): learning rates, scales spanning orders of magnitude (`1e-6..1e-4`)
     - `λ = 0.25`: right-skewed perceptual scales (`CFG 3..8`, `Shift 3..12`, `Steps`)
     - `λ = 0.50`: square-root / moderate skew (`Denoise 0.15..0.65`)
     - `λ = 1.0`: linear

3. **Layer 3 — SME Prior Gate (`evaluate_ladder`)**
   - Evaluate the domain prior PDF at each warped rung, normalize discrete mass `p_i`, and prune dead tails (`p_i < 0.02` → `SKIP`).

4. **Layer 4 — Multiplicative MMR (`select_mmr` / `select_2d_mmr`)**
   - Anchor on the highest-mass mode, then greedily pick `k` (4–6) eligible rungs maximizing:
     `(norm_mass ** w) * (min_u_dist ** (1 - w))` (default `w = 0.40`).
   - Prevents clustering on adjacent rungs while covering secondary modes (e.g. bimodal Denoise).

5. **Layer 5 — Coarse-to-Fine Zoom & 2D Video Coherence Grids**
   - **Zoom (`zoom_bracket`)**: Bracket `[x_best-1, x_best+1]` around the Stage-1 winner and run `SUBSET_4PT`.
   - **Video Coherence (`phi_t`)**: Sample video frames at Phi temporal quantiles `(0.00, 0.21, 0.55, 0.87)` (`anchor → early motion → mid coherence → late tail`) to verify coherence doesn't drift or blow out mid-clip.

## Reference Implementations & Workbook
- Core sampler: `C:\Users\user\Documents\ComfyUI\phi_layered_sampler.py`
- ComfyUI sweep runner + Phi contact sheets: `C:\Users\user\Documents\ComfyUI\comfy_phi_sweep.py`
- Reference workbook & charts: `C:\Users\user\Documents\wiki\data science\phi.xlsx`
