---
name: infrastructure-scaling
description: >
  Scale LLM training pipelines under hard hardware, VRAM, thermal, disk, and
  unattended wall-clock ceilings (`T_block <= 9.0h`, strict GPU floors) using
  a coupled "tea-sock" optimization frame: two-group trunk vs terminal-only tail
  partition, asymptotic Hill Phi-quantile scaling (`u(N_target) = 0.92`),
  5-point non-tail MMR Net2Net checkpoint selection (`0.08, 0.21, 0.50, 0.79,
  0.92`), coupled 2-DOF `(N, TPP, B, S, M)` budget solving with online `MACD_E`
  log-elasticity crossover, multi-fidelity caching (`L1 -> L2 -> L3 -> Backing
  Store`), `np.memmap` streaming, atomic rolling thermal checkpoints, and
  low-rank QR + 4-bit rounding-remainder RL (`ActGRA` / GaLore class).
status: active
last_validated: 2026-12-25
supersedes: []
validation_method: benchmark
---

# Infrastructure Scaling ("The Tea-Sock Machine")

## Core Thesis

When hardware and unattended wall-clock time are binding constants (e.g.,
`T_block <= 9.0h` between check-ins, `16 GB` consumer GPU `< 12 GiB` WDDM cap,
`93°C` thermal guard, strict GPU tier floors), naive fixed-partition Chinchilla
scaling overflows the clock.

Treat training data as **wet tea leaves inside a fixed hardware sock** and treat
`(TPP, batch_size B, gradient_steps S, stratified_sampling M, Net2Net rungs)` as
**coupled, dynamically scalable levers** — never rigid constants. Extract the
most capability per data leaf and per wall-clock hour inside the feasible
polytope before scaling up.

---

## Decision Gate (When to Use vs. Exit)

| Regime | Action |
|---|---|
| Single/small-node GPU, consumer VRAM cap, or hard `<= 9h` unattended block ceiling | **Use this skill** |
| Unconstrained multi-node compute cluster with unlimited run duration | Exit to standard Chinchilla / IsoFLOP scaling |
| Narrow sub-task only (parameter sweep grid, LR schedule, packing, VRAM shrink) | Delegate to sibling skill below rather than duplicating |

**Sibling skills (cross-referenced, not superseded):**
- `phi-sampling` — layered `1-x` Fibonacci quantile ladders and MMR subselection.
- `phi-warmup-decay` — WSD warmup/decay scheduling shapes.
- `agentic-hyperparm-macd` — MACD oscillation heuristics for hyperparameter loops.
- `token-budget-bin-packing` — sequence bin packing by token budget.
- `vram-downscale` — general VRAM reduction tactics when fitting smaller cards.

---

## Mathematical & Architectural Contract

### 1. Two-Group Partition (Scalable Trunk vs. Bounded Terminal Tail)

Separate workloads by scaling exponent and reusability:

- **Group 1 — Plastic Scalable Trunk (primary wall-clock consumer):**
  General pretraining (`CPT`) + late-trunk unlabeled domain continued
  pretraining (`DAPT`, e.g., raw chunked papers at progress `p in [0.55, 0.75]`).
  Run **plastic (`WSD` stable LR, no cooldown decay)** across intermediate
  `Net2Net` rungs so learned weights carry forward cleanly.
- **Group 2 — Bounded Sub-Linear Terminal Tail ("fixed overhead"):**
  Cooldown decay (`75% -> 100%`) + prompt-only mid-training / Information
  Lattice + 1-epoch SFT + verifier RL + eval. Execute **once at the terminal
  rung**, never repeatedly at intermediate stepping stones.

### 2. Asymptotic Hill Phi-Quantile Map & 5-Point Non-Tail MMR Schedule

Instead of linear parameter spacing (or treating the terminal model as `1.0`),
map finite parameter count $N > N_0$ onto $[0, 1)$ with a saturating Hill
transform:

$$u(N) = \frac{x(N)^\gamma}{x(N)^\gamma + x_{0.5}^\gamma}, \qquad x(N) = \ln\!\left(\frac{N}{N_0}\right)$$

Anchored at $u(N_{\text{target}}) = 0.92$ (reserving `10–25%+` asymptotic tail
headroom so $u \to 1^-$ as $N \to \infty$ is never reached) and $u(N_{0.5}) = 0.50$,
with exact analytic inverse $N(u) = N_0 \exp\!\big(x_{0.5} (u / (1 - u))^{1/\gamma}\big)$.

Select **5 equidistant non-tail Phi MMR quantiles** (operator ruling
`2026-12-25`, superseding 3-point throwaway examples):

$$\mathcal{Q}_5 = (0.08,\; 0.21,\; 0.50,\; 0.79,\; 0.92)$$

Mapping onto binary doubling rungs keeps every `Net2Net` jump gentle (`2×–4×`),
avoiding the `16×–32×` width-jump router-collapse risk of 3-point schedules:
- `4M` gate: `128K -> 256K -> 512K -> 1M -> 4M`
- `16M` target: `256K -> 512K -> 2M -> 4M -> 16M`
- `64M` target: `512K -> 1M -> 4M -> 16M -> 64M`
- `128M` target: `512K -> 2M -> 4M -> 32M -> 128M`

### 3. Coupled 2-DOF Budget & `MACD_E` Log-Elasticity Trigger

At fixed $(N, L)$ (parameter count and sequence length), the token budget obeys:

$$D = N \cdot \text{TPP} = B_{\text{eff}} \cdot L \cdot S, \qquad B_{\text{eff}} = B_{\text{micro}} \cdot G_{\text{accum}}$$

This has **2 free numerical degrees of freedom** (e.g., `TPP` and `B_eff`,
which uniquely determine gradient steps `S`), plus the orthogonal stratified
sampling axis `M`. Enforce **`S >= S_min` (`>= 400`)** after every `Net2Net`
`1/k` split so symmetry breaking completes.

Because raw power-law `val_bpb(t)` is non-stationary (a naive price-style MACD
always signals deceleration), apply dual-EMA `MACD_E` to **log-token
cross-entropy elasticity** and **marginal return per TPP**:

$$E_D(t) = -\frac{\Delta \text{val\_bpb}}{\Delta \ln D}, \qquad r_{\text{TPP}}(t) = -\frac{\Delta \text{val\_bpb}}{\Delta \text{TPP}}$$

Exit/grow a rung when smoothed marginal return falls to or below the
conservative elbow (e.g., `0.010 bpb/TPP`, 90th-percentile bootstrap edge) **and**
`EMA_fast - EMA_slow <= 0` for `patience` consecutive intervals — compared
against parameter-doubling potency (`~2.19×` stronger than doubling `TPP` in
`RL_V2` `64K–256K` fits).

### 4. Multi-Fidelity Cache Hierarchy (`L1 -> L2 -> L3 -> Backing Store`)

Multiply search efficiency `100×–1,000×` by gating across tiers and demoting
(never permanently freezing) losers screened below their unlock tier:

1. **L1 (`64K–256K`):** Fast plastic curves calibrate coupled `(N, TPP, B, S, M)`
   exponents, screen NaNs, routing balance, and throughput.
2. **L2 (`1M`):** Confirms task F1, format closure, and RL dynamics (reusing
   cached trunk/midtrain checkpoints).
3. **L3 (`16M`):** Confirms scale transfer before cloud burst.
4. **Backing Store (`64M / 128M`):** Written **only** on verified hits, under
   strict GPU floors (`16M`: `L4+`; `64M/128M`: `G4/A100+`; never fall back below
   the tier floor).

### 5. Systems Envelope & Fault-Tolerance Floor

- **Pre-tokenized `np.memmap` (`uint16` tokens/pos, `int32` doc_ids)** with
  prefix-slicing reuse across plastic runs (`has_midtrain=False`) to eliminate
  host RAM OOMs and repeated JSONL parsing.
- **Cap non-lattice mid-train reads** before tokenizing and use **Tensor-Core
  micro-batches** (`seq_len >= 1024`, `bsz >= 8–16`) with zero per-step host
  syncs and bounded validation windows (`--val-max-windows 2..4`), excluding
  eval time from `tok/s` telemetry.
- **Atomic `500`-step rolling CPT checkpoints** saving `model_fp32` + complete
  optimizer (incl. nested `MuonAdamW._adamw`) + scaler + RNG state via
  `.tmp -> rename` swap, paired with a **GPU thermal guard** (e.g., `93°C` on
  `97°C` slowdown mobile silicon -> clean `rc=42` pause, cool, auto-resume).
- **Low-rank QR optimizer + 4-bit rounding remainder (`ActGRA` / GaLore class)**
  for `>= 128M` full-parameter RL: project 2D matrices along the larger
  dimension (`< 15%` of FP32 AdamW state bytes at `r=128` on `1024x4096`), rotate
  moments on basis refresh (`R = Q_new^T Q_old`), and pack stochastic `int4`
  sub-ULP residuals with exact `frexp`/`ldexp` ULP scaling.
- **Detached execution outside harness job objects** (`WMI Win32_Process.Create`
  on Windows, `setsid` on Linux/macOS) wrapped in an EWMA mtime-staleness
  watchdog with live-resume snapshot headers in `.tmp/plan.md`.

---

## Execution Protocol (7 Steps)

1. **Pin hard constraints:** `T_block` ceiling (e.g., `9.0h`), VRAM cap (`0.75`
   WDDM / `0.90` Linux), thermal limit, disk headroom (`>= 18 GB` before runs,
   floor `5 GB`), and strict GPU tier floors.
2. **Audit incumbents & free disk** before launching; remove only superseded
   experiment directories with archived receipts.
3. **Partition** into Group 1 (scalable plastic trunk + late-trunk DAPT) and
   Group 2 (terminal-only cooldown + lattice + SFT + RL + eval).
4. **Construct the 5-point Phi MMR schedule** `(0.08, 0.21, 0.50, 0.79, 0.92)`
   via `PhiScaleMap.for_terminal(N_target, u_anchor=0.92)`.
5. **Calibrate L1 (`64K–256K`)** using shared prefix-sliced `np.memmap`, varying
   one free DOF at a time (`(N, TPP)`, then `B_eff` with `S >= 400`, then `M`
   prototype-to-novelty waves). Measure observed `tok/s` on the first 50–100
   steps and kill/resize immediately if ETA violates budget.
6. **Run the 5-point `Net2Net` gate** on a cheap terminal rung (e.g., `4M` vs
   scratch) checking `delta_val_bpb`, MoE `max_expert_share`, wall-clock saving,
   and terminal Group-2 F1 parity.
7. **Scale to target (`64M / 128M`)** in `<= 9h` blocks (hybrid local + cloud
   when needed), enabling low-rank QR + `int4` remainder RL at `>= 128M`, and
   keep `.tmp/{plan,critique-todo,critique}.md` updated with a live resume
   snapshot after every wave.

### Nightly Plastic-Trunk Relay (Cross-Session & Cloud-Accelerated Blocks)

When scaling across multiple nights (or accelerating a local `<= 9h` block on a
faster cloud GPU):

1. **Persist `cpt_stable_hf` at `75%` (pre-cooldown)** alongside the cooled
   terminal artifacts (`cpt_hf`, `sft_epoch1`, `rl_r*`). The plastic trunk is
   what carries forward into the next rung via `Net2Net`.
2. **Optional short shore-up before growth:** resume from `cpt_stable_hf` with
   `--stream-offset-tokens <cumulative_tokens_seen>` (never repeat corpus
   tokens) before stepping up via `Net2Net` to the next binary rung
   (`16M -> 32M -> 64M -> 128M`).
3. **Speedup-scaled cloud equivalence:** To run an exact `<= 9h`-local-equivalent
   block faster on Colab (`A100 -> G4 -> L4`, never `T4`), fix the fresh token
   budget `D = tok_per_s_local * T_local_sec` and measure
   `speedup = tok_per_s_cloud / tok_per_s_local` right after step 50 to report
   the scaled-down ETA (`T_cloud = D / tok_per_s_cloud`).

### Mandatory Verification Gates

- **Surface & `MACD_E`:** `0` NaNs; `MACD_E` recovers analytic `0.010 bpb/TPP`
  elbow within `±15%` tokens.
- **Budget coupling:** `S >= 400` (`min_steps_satisfied == True`) for every
  `Net2Net` rung.
- **MoE routing health:** `max_expert_share <= 0.22` across every hop.
- **Fault tolerance:** Thermal pause (`>= 93°C`) writes complete atomic
  `cpt_roll_hf` and resumes within `<= 0.015 bpb` of uninterrupted control.
- **Memory envelope (`>= 128M` RL):** Optimizer state `< 15%` of FP32 AdamW on
  `1024x4096` matrices; stochastic `int4` remainder accumulates sub-ULP updates
  where naive BF16 stalls at `0.0`.
- **Disk & liveness:** `W:` free space `>= 5 GB`; detached watchdog mtime
  advancing; exact observed ETA logged with local timestamp.

---

## Literature Alignment vs. Original Synthesis

| Concept | Literature Counterpart | Role |
|---|---|---|
| Fixed-data / fixed-wall-clock tea sock | Data-Constrained Scaling (Muennighoff et al., 2023); Cramming (Geiping & Goldstein, 2022); Beyond Chinchilla (Sardana & Frankle, 2023) | Established |
| Coupled `(TPP, B_eff, S)` scaling | Critical Batch Size (McCandlish et al., 2018); DeepSeek LLM (Bi et al., 2024) | Established |
| Group 1 plastic trunk vs. Group 2 terminal tail | WSD / MiniCPM (Hu et al., 2024); OLMo 2 / SmolLM2; DAPT (Gururangan et al., ACL 2020) | Established |
| Multi-rung weight growth | Net2Net (Chen et al., ICLR 2016); LiGO (Wang et al., ICLR 2023); HyperCloning (Samragh et al., 2024); Successive Halving / Hyperband (Li et al., 2018) | Established |
| Prototype-to-novelty data waves | Data Pruning (Sorscher et al., NeurIPS 2022); SemDeDup (Abbas et al., 2023); D4 (Tirumala et al., 2023) | Established |
| `>= 128M` / `7B–9B` RL VRAM compression | GaLore (Zhao et al., ICML 2024); PocketRL `ActGRA` + BF16/4-bit remainder (`arXiv:2611.37942`) | Established |
| **Hill Phi-quantile scale `u(N_target)=0.92` + 5-pt MMR `(0.08, 0.21, 0.50, 0.79, 0.92)`** | Extends BO input warping (Snoek et al., ICML 2014) onto symmetric `1-x` Fibonacci quantiles | **Original synthesis** |
| **Online `MACD_E` log-elasticity crossover** | Operationalizes marginal rate of technical substitution ($\partial L/\partial D$ vs. $\partial L/\partial N$) as a dual-EMA early-exit trigger | **Original synthesis** |

---

## Applicability Envelope

**Works well when:**
- Iterating up a multi-rung parameter ladder on constrained local silicon
  (`RTX 5000 Max-Q`, consumer 16–24 GB GPUs) paired with bounded cloud bursts
  (`L4`, `G4`, `A100`).
- Comparing architecture/pipeline/data interventions without paying terminal
  training cost on every miss.

**Fails or degrades when:**
- `S < S_min` after a `Net2Net` split (starves symmetry breaking and stalls MoE
  router differentiation).
- Fewer than 5 Phi quantiles are used on `> 32×` total span (`16×–32×` width
  jumps destabilize attention/MoE routing).
- `MACD_E` is computed on raw non-stationary `val_bpb` instead of log-token
  elasticity $E_D$ or marginal return $r_{\text{TPP}}$.
- Small launch-bound micro-batches (`seq_len=256, bsz=8`) + frequent full val
  sweeps waste wall clock (observed `10×` slowdown vs `seq_len=1024, bsz=16`
  with capped val windows).
- Memmap prefix slicing is attempted across runs with `has_midtrain=True`
  (midtrain/cooldown schedules depend on total length and must not be sliced).
