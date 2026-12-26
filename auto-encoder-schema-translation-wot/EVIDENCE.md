# Evidence — `auto-encoder-schema-translation-wot`

## Grounded Sources (`[observed]`)

1. **Primary companion post & paper — Barycentric Weak Inner-Product Gromov–Wasserstein (`wIGW_bar`):**
   - Youssef Mroueh (2026-12-24), *"From weak optimal transport to weak Gromov–Wasserstein"* (companion blog post, IBM Research / MIT–IBM Watson AI Lab).
   - Paper: *Barycentric Weak Inner-Product Gromov-Wasserstein*, `https://arxiv.org/abs/2608.25145` (confirmed via web search: establishes `wIGW_bar` convex-order formulation, finite second-moment existence, martingale gluing, ridge-regularized A–B min-max reduction to inner WOT, explicit contraction bounds for finitely supported measures, point-cloud/graph feature refinement, and PBMC RNA/ATAC prototype-to-cell transfer).
2. **Weak Optimal Transport (WOT) foundations:**
   - Gozlan et al. nonlinear conditional-law OT framework (barycentric OT, convex l.s.c. duality, connection to martingale OT and Strassen's theorem).
   - Cited references: `https://arxiv.org/pdf/2201.12220`, `https://arxiv.org/abs/2203.16227`.
3. **Gromov–Wasserstein (GW) foundations:**
   - Cited references: `https://arxiv.org/pdf/2509.04089`, `https://ecommons.cornell.edu/bitstreams/98038680-e13b-48d9-ac94-925afa68a722/download`, NeurIPS 2019 `https://proceedings.neurips.cc/paper/2019/hash/a9cc6694dc40736d7a2ec018ea566113-Abstract.html`.
4. **Incumbent check (`2026-12-25`):**
   - Searched `C:\Users\user\.skills` and `C:\Users\user\.agents\skills` for `gromov|wasserstein|optimal.transport|barycentric|martingale|schema.*translat` → **no incumbent found**.

## Validation State

- **Current status:** `benchmark` (`2026-12-25`, verified via [`scripts/wigw_bar_bench.py`](scripts/wigw_bar_bench.py), exit `0`, `ALL_GATES_PASS`).
- **Observed synthetic benchmark results:**
  - **Gate 0 — Finite-difference gradient check:** `max_err = 5.384e-09` (`< 1e-5`).
  - **Gates 1–3 — Mean-preserving spread batteries (shuffled targets, zero paired anchors, 3515 FW iters):**

| Battery | $n \to m$ | $d_x \to d_y$ | $\mu$ | `row / col L1` | `wIGW_bar^2` ↓ | Classical `IGW^2` | Gram `r` (`wIGW_bar`) ↑ | Gram `r` (random) | `ab_wot_final_j` |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|
| `iso_3d_to_5d` | `24 → 72` | `3 → 5` | uniform | `0.0 / 0.0` | **`1.631e-4`** | `13.6010` | **`0.999994`** | `-0.0342` | `2.862e-4` |
| `hier_4d_to_8d` | `20 → 80` | `4 → 8` | uniform | `0.0 / 0.0` | **`6.258e-4`** | `49.9596` | **`0.999996`** | `0.0380` | `3.773e-4` |
| `nonuniform_3d_to_6d` | `18 → 54` | `3 → 6` | skewed | `0.0 / 0.0` | **`1.373e-4`** | `14.8448` | **`0.999992`** | `-0.0798` | `3.417e-4` |

  - **Gate 4 — Hubness / coverage vs greedy kNN (`k=3`) on skewed shared coordinates:**
    - Global OT: `norm_entropy = 1.0`, `target_util = 1.0`
    - Greedy kNN (`k=3`): `norm_entropy = 0.84556`, `target_util = 0.6333`
- **Next promotion gate (to `production`):** Validate on a real unpaired multi-scale schema/ontology alignment dataset (with unmatched columns handled via dummy/sink mass).
- **Note on paired `cond_bridge` cross-test (`2026-12-25`):** Borrowing only the centered relational Gram-matrix term (`gram_weight=5.0, ccos_weight=5.0, norm_weight=10.0`) inside `cond_bridge/train_bridge.py` (`26.96 MB`, identical architecture) improved held-out video `centered_cos_pool` `0.35474 → 0.55749`, `gram_mse` `0.29474 → 0.05197`, `norm_ratio` `0.69629 → 0.80914`, null-control `cos_pool` gap `+0.052 → +0.246`; audio `centered_cos_pool` `0.48372 → 0.66080`, `gram_mse` `0.22873 → 0.05933`, `norm_ratio` `0.79035 → 0.86703`; and lowered MSE on both slices (`24.317 → 24.232`, `16.271 → 16.168`).
