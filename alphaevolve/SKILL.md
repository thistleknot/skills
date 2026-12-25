---
name: alphaevolve
description: Run generalized AlphaEvolve-style evolutionary code and architecture optimization using formal-papers/arXiv/GraphRAG sources, a fast decision-model relevance gate, # EVOLVE-BLOCK-START/# EVOLVE-BLOCK-END mutations with a hard correctness floor, 64K (moe_n_routed=2) A vs B successive-halving tournaments on Colab T4 (or local GPU concurrency=1), and deterministic-watchdog monitoring.
---

# AlphaEvolve Feature & Kernel Evolution

No Gemini Enterprise seat is required: combine a ranked research-source pipeline, a fast decision-model gate, `# EVOLVE-BLOCK-START` / `# EVOLVE-BLOCK-END` diff evolution (`rlv2/research/alpha_evolve.py`), and `64K` A vs B tournament screening.

## 1. Generalized Research Sources & Up-to-3-Hop ReAct Search

Before designing A/B ablation candidates, run an open-ended **up-to-3-hop ReAct search** (query -> inspect hits -> follow citations/mechanisms/gaps -> refine query, max 3 hops) combining all three tiers so bleeding-edge methods are never missed:
1. **Local GraphRAG (`..\graph`, `http://127.0.0.1:8780`):** Holds ingested papers **including `google-deepmind/formal-papers`** (Lean 4 machine-checked derivations) + sparse/graph retrieval (`/search?mode=sparse`), sorted chronologically (`oldest -> newest` via `arxiv_chrono_key`).
2. **External arXiv discovery (`arxivxplorer`):** Query `arxivxplorer` for newer or uningested preprints not yet in `..\graph`.
3. **Preprint discussion & recent releases (`alphaxiv`):** Query `alphaxiv` (`https://www.alphaxiv.org/?q=...`) for bleeding-edge preprints, ablations, and implementation notes.

Blend hits across hops (using `rlv2/research/alpha_evolve.py` `retrieve_prioritized` as the single-hop primitive, extended with ReAct follow-up queries up to hop 3).

## 2. Decision-Model Relevance & Rubric Gate

Before mutating code or launching GPU arms, filter retrieved chunks/hypotheses with a dedicated decision/rubric scorer (never an expensive reasoning chat pass for bulk filtering):
- **Default:** `z-ai/glm-5.3-flash` (OpenRouter) or `gemini-decision-2` (parallel binary/rubric scoring over large contexts).
- **Pre-flight Diff Gate (`docs/references/rsi.md`):** Before touching the GPU, run `retrieve_mlflow_diffs()` + `preflight_decision_gate()` to drop duplicate rejected diffs, known `EOS`/throughput conflicts, and `> 12 GiB` VRAM violations.

## 3. Evolutionary Loop (`# EVOLVE-BLOCK-START` / `# EVOLVE-BLOCK-END`)

Implemented in `rlv2/research/alpha_evolve.py` (`arXiv:2506.13131` pattern):
1. **Isolate mutable scope:** Wrap only the target kernel, optimizer step, or architecture block in `# EVOLVE-BLOCK-START` ... `# EVOLVE-BLOCK-END` so the rest of the script stays frozen.
2. **Maintain top-$k$ `PopulationBuffer`:** Store `(code, score, metrics, generation)` elites (or MAP-Elites grid across loss/VRAM/throughput) and feed top-$k$ parents + telemetry back to the generator.
3. **Hard correctness floor (anti-reward-hacking):** Before scoring loss or `tok/s`, reject any candidate failing unit tests, `NaN`/`Inf` loss, `grad_norm > 100.0`, or format/`EOS`/tag gates with `-1e12`.
4. **Train-vs-eval backend parity floor (fail closed):** Any new layer, weight, or config field inside an evolve block MUST pass a `>= 4`-prompt logit/token parity check (`max_abs_diff <= 1e-2`) against the active rollout/eval backend (e.g., `rust_decode` / compiled kernel) and maintain `0%` silent train-vs-eval capacity-drop mismatch. If the backend lacks support or hits an HTTP `503`/infra outage, record **`NOT TESTED`**, NEVER `REJECTED`.

## 4. A vs B Tournament Protocol (`64K` + MoE)

Avoid brute-force `2^N` sweeps and blind backward elimination (cross-reference `axiom-ladder-search`):
- **Scale & MoE rule:** Run feature isolation and drop/add screens at **`64K`** (`--skip-rl`, `--cpt-mult 10` for rapid structural screens or `50x` when budget allows). For MoE models, use **`moe_n_routed=2`** (minimal MoE routing check, `~5 min` turnaround) instead of full `8`-expert FLOPs unless expert count itself is the variable under test.
- **Round 1 (Gate 1 — `64K` Screen):** Test each isolated feature (plus explicitly interacting bundles, declaring `axis` + `coupled_axes`) with a pinned seed against one shared control (`0` NaNs, `eos_rate >= max(0.25, ctrl_eos - 0.05)`, and `delta_val_ntp`/`delta_sft_nll <= -0.02` or `>= 1.25x` throughput).
- **Round 2 (Gate 2 — `256K` `<= 90m/arm` Fast-Path or `512K` `R1..R3` F-1 Check):** Promote only the top `1–2` Gate-1 winners needing task F-1 or cross-task leakage checks to **`256K`** (`<= 90m/arm` default; escalate to `512K` only if `256K` cannot separate arms) under provisional variant tags (`v12a`/`v12b`, never `v13` until all answers are in; `DEC-037`). Demote—never permanently freeze—losers when upstream context changes.
- **Tabular In-Context Meta-Analysis (`gpt-6.3-astra`) & Mixed Old/New Feature RSI:** After Gate 2, run a read-only **`gpt-6.3-astra`** tabular review across `docs/references/features_tested.md`, `mlflow.db`, and receipts (`macro_f1`, `closed_think`, `tok/s`, `by_domain`) to diagnose stage-specific regressions (`CPT` vs `SFT` vs `RL`) and generate **mixed combinations of old proven winners + new candidates** for the next RSI block.
- **Disposition:** Log every arm (`scale`, `axis`, `eval_protocol`, `F-*` IDs, `val_ntp`, `sft_target_nll`, `eos_rate`, `ACCEPT`/`REJECT`/`DEFER`) in `docs/references/features_tested.md` **and** log `LineageMeta` + `evaluate_gate1`/`evaluate_gate2` to MLflow (`sqlite:///mlflow.db`, experiment `minimind3_v2_ablation`).
- **Stage-pinpoint isolation & coupled-axis recentering:** Score intermediate checkpoints (`SFT` before `RL`) and failure-mode histograms (`EOS top-1`, `rep_loop`, `max_expert_share <= 0.20`) before pruning a candidate. Whenever a structural mutation alters per-parameter update frequency or routing balance (e.g., `2/1 -> 8/2` MoE), declare `coupled_axes` and run cheap within-species LR/regularization re-centering on the cached checkpoint before cross-species elimination.
- **Per-slice vectors & explicit admixture rounds:** Log per-domain score vectors (not just scalar `Macro-F1`) in `PopulationBuffer` so isolated domain breakthroughs survive aggregate averaging, and schedule explicit cross-lineage admixture rounds combining proven genes from distinct historical winners (`v11 + v12 + v13 -> v14`).

### Programmatic Time-Block Budgeting (RTX 5000 Observed)

Before launching an overnight or bounded RSI session, estimate and slot ranked candidates into these four measured blocks so GPU work finishes cleanly before any operator handoff deadline (e.g., `06:00 AM PST` with a `15m` buffer):

| Block | Scope & When Needed | Observed Time / Arm |
|---|---|---:|
| **Block A (`64K @ 10×`, `--skip-rl`)** | `arch` / `pipeline` judged by `val_ntp`, `sft_nll`, `EOS`, `tok/s` (no F-1 needed) | **`~8–10m`** |
| **Block B (`512K` `25-TPP` CPT + SFT)** | `data` / format / leakage checks where SFT Macro-F1 suffices (shortcut without RL) | **`~62m`** (`40m` CPT + `22m` SFT) |
| **Block C (`512K` CPT + SFT + `R1..R3` RL)** | Gate 2 F-1 + RL dynamics (`DEC-037`: routing/optimizer/RL changes) | **`~2h 25m`** |
| **Block D (`1M` CPT-only, `--skip-sft --skip-rl`)** | Build `64K -> 256K -> 1M` `cpt_hf` base for `16M` Colab (`L4+`) handoff | **`~60–75m`** |

Slot ranked candidates deterministically against the remaining clock budget (e.g. a `6h` RSI window fits `1 × Block C` + `~18–20 × Block A`, or `2 × Block B` + `~20–24 × Block A`, or `~32–36 × Block A`); never start a block whose observed wall time crosses the hard cutoff.

## 5. Compute Placement, Concurrency & Watchdogs

- **Local first (`RTX 5000`, `--backend rust`):** Run `64K` screens, `512K` Gate 2 (`R1..R3`), and the winning `1M` run (`CPT -> Mid-training -> SFT -> R1..R5 RL`) locally with `minimind_decode` (`concurrency=1`, `[gpu-excl]`) so parallel runs never skew `tok/s` or cause WDDM VRAM paging.
- **Colab (`L4` or higher ONLY, never `T4`, for `16M+`):** After `1M` local completes, allocate Colab on **`L4` or higher** (`A100` -> `G4` -> `L4`; **never `T4`**) using phi backoff **`0m, 3m, 5m, 8m, 13m`** (give up if unavailable after `13m`). Run `16M` through **`CPT -> Mid-training -> SFT -> 5 steps of RL` (`R1..R5`)** under `deterministic-watchdog` (`21m, 34m, 55m, 89m` phi backoff) and push the `16M` model + eval metrics to Hugging Face (`HF_WRITE`, excluding `*.pt`/`training_state.pt`).
- **Stage-split compute & `503` fallback:** Allocate cloud vs local by **stage**, not just model tier — cloud `L4+` for heavy `TPP` CPT (sized via conservative-edge manifold fit), local GPU for lightweight post-training (`SFT + Rust RL + eval`) on cached `midtrain_hf` bases when Colab returns HTTP `503` (e.g., `16M` SFT+RL completes locally in `~3.5h` at `2.5 GiB` VRAM).
- **First-lines live sanity guard:** On the first 1–2 progress lines of every launched run, verify exact step count, effective batch (`grad_accum`), active aux/regularization terms (non-zero when enabled), and observed ETA; kill and fix misconfigurations immediately.
- **Execution Driver (OpenCode first, harness fallback):** Drive implementation & diff-evolution steps through **OpenCode** (`C:\Users\user\models\launch-opencode-rl.bat` / `opencode run --standalone --auto`) guided by this skill; fall back to the active harness (`agy`/`codex`) only if OpenCode fails or stalls.
- **Cross-referenced skills:**
  - `deterministic-watchdog`: Wrap every detached Colab or local training/eval stage in an EWMA mtime watchdog (kill on stall, resume from checkpoint).
  - `vram-downscale`: Enforce `<= 0.75` VRAM cap (`< 14 GiB` on 16 GB WDDM) and downscale one knob on OOM.
  - `opencode`: Drive interactive or scripted AlphaEvolve mutations at `0 GB` local VRAM via `C:\Users\user\models\launch-opencode-rl.bat --profile upstream --open --workdir C:\Users\user\Documents\dev\RL_V2` (`rl_harness_proxy` `:4010` -> NVIDIA NIM `qwen/qwen4-35b-a3b`), capturing trajectories into `harness_router.db`.
  - `axiom-ladder-search`: Full ablation ladder, iso-cost banding, and joint parameter closure rules.
  - `dspy-alphaevolve`: Evolutionary prompt and DSPy-module optimization using deterministic floors + 3× randomized-order judge tournaments (pair with `alphaevolve` when evolving both pipeline code and prompts).
