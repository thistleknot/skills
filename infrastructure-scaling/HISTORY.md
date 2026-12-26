# History — `infrastructure-scaling`

## 2026-12-25 — Initial creation (`status: active`, `validation_method: unit_tests`)

- **Incumbent check:** Searched `C:\Users\user\.skills` and `C:\Users\user\.agents\skills` for `infra|scal|chinchilla|net2net|budget|teasock|macd|phi` — **no incumbent found**. Cross-referenced complementary sibling skills without modifying or duplicating them: `phi-sampling`, `phi-warmup-decay`, `agentic-hyperparm-macd`, `token-budget-bin-packing`, `vram-downscale`.
- **Origin:** Distilled from operator design note `RL_V2/docs/references/scaling.md`, `C:\Users\user\Documents\wiki\data science\phi.xlsx`, `RL_V2` decisions (`DEC-041`, `DEC-044`, `DEC-045`, `DEC-049`), and verified implementations (`rlv2/cpt/phi_scaling.py`, `rlv2/cpt/curriculum_kde.py`, `rlv2/cpt/muon.py`, `rlv2/rl/actgra.py`, `.tmp/run_e2e_v2_ladder.py`).
- **Operator rulings folded in:**
  1. Hard `T_block <= 9.0h` unattended block ceiling with strict GPU tier floors (`16M`: `L4+`; `64M/128M`: `G4/A100+`).
  2. **5-point non-tail Phi MMR schedule** `(0.08, 0.21, 0.50, 0.79, 0.92)` superseding the throwaway 3-point `{0.08, 0.50, 0.92}` example (`4m -> [128k, 256k, 512k, 1m, 4m]`, `128m -> [512k, 2m, 4m, 32m, 128m]`).
  3. **Live throughput & fault-tolerance lesson:** Stopping launch-bound `seq_len=256, bsz=8` S3 (`3,951–5,176 tok/s`, `159s/cell` JSONL load -> `~4.5h` ETA) and switching to `seq_len=1024, bsz=16`, capped mid-train reads, `--val-max-windows 2`, and shared prefix-sliced `np.memmap` delivered a **`10×` speedup (`39,677.9 tok/s`)** on `RTX 5000 Max-Q`.
  4. Rolling `500`-step atomic CPT checkpoints (`model_fp32` + inner `MuonAdamW._adamw`) + `93°C` GPU thermal pause (`rc=42`) after `1m_v15_f68` lost `41m` at `94°C`.

## 2026-12-25 — Promoted `unit_tests -> benchmark` (S3 + S4 Empirical Receipts)

- **S3 (`phi_teasock_manifold_20261225.json`, `38.9m`, `0` NaNs):** Confirmed `2.635×` param-vs-TPP potency (`rmse=0.0568 bpb`), `12.33%` calibrated `MACD_E` error, late-trunk `custom_arxiv_papers` DAPT (`arxiv_val_bpb=2.7028`, `max_exp=0.1542`), and fixed-LR `B=16/32` step-count degradation vs wall-clock Pareto gain with extra tokens (`2.9418` in `372s` vs `2.9476` in `470s`).
- **S4 (`phi_net2net_3pt_4m.json`, `0` NaNs, live `93°C` thermal pauses/resumes clean):** Honest `H-10` falsification — cold 5-hop `128K→1M→4M[3.0]` (`58.3m`, `val_bpb=1.8755`, `max_exp=0.1510`) did **not** beat lean `4M[6.0]` scratch (`53.9m`, `val_bpb=1.6965`, `time_saving=-8.2%`), while `H-12` terminal-only SFT parity validated (`10/181=0.0500` vs `11/181=0.0550`, `-0.28 SE`). Added operational caveat: use `Net2Net` to amortize an already-sunk trunk (e.g., `16M`) rather than cold multi-hop chains against lean `<= 6 TPP` scratch.
