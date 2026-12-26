# Evidence — `infrastructure-scaling`

## Grounded Sources (`[observed]`)

1. **Operator design note & quantile table:**
   - `C:\Users\user\Documents\dev\RL_V2\docs\references\scaling.md` ("wet tea leaves in a `<= 9h` RTX 5000 tea sock", coupled `(TPP, B, S, sampling)` levers, Group 1 vs Group 2 split, `128M` / `7B–9B` RL trick, asymptotic `u < 1` headroom).
   - `C:\Users\user\Documents\wiki\data science\phi.xlsx` (`Summary` rows 4–46: 18-point symmetric `1-x` Fibonacci ladder, `16K..128M -> 0.00..0.92`, `5-pt Screen`).
2. **Project decisions (`RL_V2/.specs/requirements/decisions.md`):**
   - `DEC-041` (`F-62` PocketRL `ActGRA` + BF16/4-bit rounding remainder, `arXiv:2611.37942`, gated at `>= 128M` full-param RL).
   - `DEC-044` (`F-65` `"128m"` rung, `np.memmap` streams, zero per-step host syncs, sparse MoE, fused AdamW, batched Muon).
   - `DEC-045` (`64K–256K` 16-point manifold fit: `val_bpb(N, TPP) = 4.4418 - 0.7521 * log2(N/100k) - 0.4955 * ln(TPP/25)`, parameter doubling **`2.19×`** more potent than TPP doubling, conservative `0.010 bpb/TPP` elbow).
   - `DEC-049` (`<= 9.0h` unattended block ceiling & strict GPU tier floors).
3. **Reference implementations in `RL_V2`:**
   - `rlv2/cpt/phi_scaling.py` (`PHI_LADDER_18/19`, `PHI_5PT_QUANTILES`, `PhiScaleMap`, `select_phi_net2net_rungs`, `solve_coupled_budget`, `compute_elasticity_macd`).
   - `rlv2/cpt/curriculum_kde.py` (`PhiRRFWavePool` with lazy per-wave embeddings).
   - `rlv2/cpt/muon.py` (`MuonAdamW` full `state_dict`/`load_state_dict` incl. nested `_adamw`).
   - `rlv2/rl/actgra.py` (`ActGRAOptimizer` QR rank-`r` projection + basis-refresh moment rotation + stochastic `int4` remainder via `frexp`/`ldexp` ULP).
   - `.tmp/run_e2e_v2_ladder.py` (atomic `cpt_roll_hf`, `93°C` thermal guard `rc=42`, prefix-sliced `np.memmap`, capped non-lattice mid-train reads, `--val-max-windows`, `eval_wall_s` excluded from `tok/s`).
   - `.tmp/ladder_sizes.py` (`"128m"` solver: `d=832 L=9 H=8 KV=4 ffn=4566 params=134,217,616`).
4. **Incumbent check (`2026-12-25`):**
   - Checked `C:\Users\user\.skills` and `C:\Users\user\.agents\skills` → **no incumbent found**.

## Observed Validation Receipts (`[observed]`, `2026-12-25`)

- **Combined unit test gate (`S1 + S2 + S5 + curriculum_kde`):** `14 passed in 29.46s` (`py_compile` exit `0`), covering:
  - `tests/test_cpt_rolling_resume.py` (`3/3`: atomic `95°C >= 93°C` pause & resume parity, atomic swap, `MuonAdamW` state round-trip).
  - `tests/test_phi_scaling.py` (`6/6`: `PHI_LADDER_18/19`, Hill `u(128M)=0.92` invertibility, 3-pt/5-pt selector, `MACD_E` `±15%` elbow recovery across 3 scales on DEC-045 plane, `"128m"` solver, `PhiRRFWavePool`, `F-65` memmap reuse).
  - `tests/test_actgra_optimizer.py` (`3/3`: `< 15%` AdamW state bytes on `1024x4096`, descent parity + QR basis refresh, stochastic `int4` sub-ULP BF16 accumulation vs naive BF16 stall).
  - `tests/test_curriculum_kde.py` (`2/2`).
- **5-point Phi MMR update & ladder throughput patch:** `9 passed in 32.17s` (`task-187`) + `6 passed in 31.73s` (`tests/test_phi_scaling.py`, `task-208`).
- **Observed `10×` CPT throughput recovery (`RTX 5000 Max-Q`):**
  - Before (`seq_len=256, bsz=8`, uncapped mid-train reads, full 15-domain val every 69 steps): `5,176.4 -> 4,554.2 -> 3,951.1 tok/s` (`~159s` JSONL load, `33%` GPU util, projected `~4.5h` for S3).
  - After (`seq_len=1024, bsz=16`, capped non-lattice mid-train reads, `--val-max-windows 2`, shared prefix-sliced `np.memmap`, `eval_wall_s` excluded): **`39,677.9 tok/s`** on `256k_curve` (`86°C`, `2,552 MiB` VRAM), **`27,392.5–28,202.6 tok/s`** on `64k_curve` (`88°C`, `4,833 MiB` VRAM).

## Literature Cross-References (Named, Unverified External URLs Omitted)

- Data-Constrained Scaling (Muennighoff et al., 2023); Cramming (Geiping & Goldstein, 2022); Beyond Chinchilla / Inference-Optimal Scaling (Sardana & Frankle, 2023).
- Critical Batch Size (McCandlish et al., 2018); DeepSeek LLM (Bi et al., 2024).
- Warmup-Stable-Decay / MiniCPM (Hu et al., 2024); DAPT (Gururangan et al., ACL 2020); OLMo 2 / SmolLM2.
- Net2Net (Chen et al., ICLR 2016); LiGO (Wang et al., ICLR 2023); HyperCloning (Samragh et al., 2024); Successive Halving / Hyperband (Li et al., 2018).
- Beyond Neural Scaling Laws via Data Pruning (Sorscher et al., NeurIPS 2022); SemDeDup (Abbas et al., 2023); D4 (Tirumala et al., 2023).
- Bayesian Optimization Input Warping (Snoek et al., ICML 2014).
- GaLore (Zhao et al., ICML 2024); PocketRL `ActGRA` (`arXiv:2611.37942`, cited in `DEC-041`).

## S3 Empirical Manifold Receipt (`[observed]`, `2026-12-25 16:57`, `phi_teasock_manifold_20261225.json`, `38.9m`, `0` NaNs)

- **Surface fit (`n=40` plastic curve pts, `rmse=0.0568 bpb`):** `val_bpb = 4.6957 - 0.8681*log2(N/100k) - 0.4753*ln(TPP/25)` — doubling `N` is **`2.635×`** more potent than doubling `TPP` (confirming & strengthening `DEC-045` `2.19×`).
- **`MACD_E` calibration:** median calibrated elbow error **`12.33%`** (`64k: 13.6%`, `128k: 12.3%`, `256k: 12.0%`; `raw_macd_exit_tpp=null` because `28–40 TPP` plastic curves stayed above `0.010 bpb/TPP` at `0.0167–0.0201`).
- **Batch size `B` sweep (`256K @ 18 TPP, seq_len=512`, fixed LR `1e-3`):**
  - `B=8` (`1593` steps): `2.9476 bpb`, `15,741.6 tok/s`, `max_exp=0.1465`
  - `B=16` (`796` steps): `3.0534 bpb` (`+0.1058`), `32,376.6 tok/s` (`2.06×`), `max_exp=0.1641`
  - `B=32` (`398` steps): `3.2775 bpb` (`+0.3299`), `59,381.8 tok/s` (`3.77×`), `max_exp=0.1709`
  - *Operational lesson:* Fixed-LR batch doubling degrades `val_bpb` at fixed `TPP` (step-count loss), **but** pairing `B=16, seq=1024` with extra tokens wins on wall-clock Pareto (`256k_curve` `10.1M tok`: `2.9418 bpb` in **`372s`** vs `256k_tpp18_b8` `6.5M tok`: `2.9476 bpb` in **`470s`**).
- **Sampling + Group-1 late-trunk arXiv (`256K @ 18 TPP, B=16, seq_len=512`):** `uniform` `3.0433` vs `centroid` `3.0534` (`+0.0101`) vs `phi_rrf_late_arxiv` `3.0476` (`+0.0043` vs uniform, `-0.0058` vs centroid, lowest `max_exp=0.1542`, `arxiv_val_bpb=2.7028` with zero general regression).

## S4 Empirical 5-Point Phi `Net2Net` `4M` Gate (`[observed]`, `2026-12-25 19:59`, `phi_net2net_3pt_4m.json`, `0` NaNs)

- **Reconciled true Group-1 CPT wall time (summing `rc=42` thermal-resume segments from `.tmp/logs/s4_phi_net2net_5pt_4m.log`):**
  - `phi5_net2net` (`128K[12]→256K[10]→512K[8]→1M[5]→4M[3.0]`, `38.7M` tot tok): `3,498.63s` (**`58.3m`**)
  - `ctrl_4m_scratch` (`4M[6.0]`, `35.6M` tot tok, 3 clean `93°C` thermal pauses/resumes): `3,233.99s` (**`53.9m`**)
  - True `time_saving_frac`: **`-0.0818` (`-8.2%`)** — *caveat:* receipt JSON reported `-9.3183` because `run_cpt_stage` logs only the final resumed segment's `elapsed_s` after `rc=42`.
- **MoE routing health (`max_expert_share`):** `phi5` terminal `4M` **`0.1510`** vs `ctrl` `0.1521` (hops: `0.2062, 0.1630, 0.2201, 0.1743, 0.1510`).
- **Terminal `val_bpb` (`H-10` — FALSIFIED vs lean `6-TPP` scratch):** `phi5` **`1.8755`** vs `ctrl` **`1.6965`** (`+0.1790 bpb`).
  - *Operational law:* **Do NOT** run cold multi-hop `Net2Net` chains against already-lean `<= 6 TPP` scratch; `Net2Net` pays off only when **amortizing an already-sunk trunk** (e.g., `16M v14`) or replacing high-TPP (`>= 20+ TPP`) scratch.
- **Terminal Group-2 SFT parity (`H-12` — VALIDATED at `4M` SFT, `N=181` Rust):** `phi5` **`10/181` (`0.0500`, `think=0.7514`)** vs `ctrl` **`11/181` (`0.0550`, `think=0.8066`)**, `delta = -0.0050` (`-0.28 SE`, `1 SE = 0.0178`).
- **Thermal fault tolerance proven live:** `S1` `93°C` guard paused cleanly `3×` on `ctrl_4m_scratch` and `1×` on `phi5_hop5_4m`, resuming from atomic `cpt_roll_hf` with `missing=0, unexpected=0` and zero lost work.

## Promotion State (`benchmark`, `2026-12-25`)

- Both empirical gates (**S3** tea-sock manifold + **S4** 5-point Phi `Net2Net` `4M` gate) completed with `0` NaNs and full positive + falsified receipts recorded above.
- **Next promotion gate (`benchmark -> production`):** Verify `128M` (`F-62 ActGRA` + `F-65` memmap + `<= 9h` block ceiling) live in `S8`.
