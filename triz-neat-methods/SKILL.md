---
name: triz-neat-methods
description: >
  TRIZ + NEAT + AlphaEvolve method-combination protocol for ML architecture,
  kernel, and pipeline RSI. Separates structural loop/block ontologies (NEAT
  genes + TRIZ contradictions) from hyperparameter field-value distributions,
  mines pseudo-code methods from arXiv RAG, scores complexity-per-compute on a
  Pareto front, and enforces strict no-unbeaten-version promotion.
status: active
last_validated: 2026-12-25
supersedes: []
---

# TRIZ-NEAT Methods (Combinatorial Architecture & Pipeline RSI)

Use this skill when proposing, crossing, or gating ML architecture, CUDA/Rust kernel, or training-pipeline mutations in RSI (`alpha_evolve.py` + `autoresearch` + `recursive-harness-self-improvement`).

## 1. Mandatory Pre-Flight Survey & TRIZ/Optuna Space Shaping

Before proposing or running any new candidate:

1. **Survey prior evidence first:** Query MLflow (`sqlite:///mlflow.db`), read `docs/references/features_tested.md` and `docs/references/hypothesis.md`, and compare prior `64K`/`256K`/`1M`/`16M` dispositions so no `CLOSED`/`REJECTED` config is re-tested.
2. **TRIZ-embedding + Optuna shaping:** Map each candidate's TRIZ Contradiction Card / `method_code` to an embedding/feature vector and use **Optuna** (TPE / multi-objective sampler over field values conditioned on the active TRIZ-NEAT species) to prioritize high-information-gain combinations rather than blind sweeps.
3. **Time-budget sizing (95% CI across recent trials):** Always log per-trial `wall_s` and size `n_trials` using `rlv2.research.alpha_evolve.estimate_rsi_run_budget(durations_s, budget_s, window=5)` so `N * mean + 1.96 * sqrt(N) * sdev <= budget_s` stays within the 95% confidence window of the time budget.

## 2. Core Ontology: Separate Loops (Classes) from Values (Fields)

1. **Structural / Loop Genes (Class Ontology — NEAT + TRIZ):**
   - Nested loops, block topology, routing paths, gating, and kernel fusion (e.g., `4L × 4` looped block, pre-mixer `F-55` Shortcut MoE vs post-mixer, `F-58` Gated Attention, `CUDA Graph` decode capture).
   - **TRIZ recombination:** Express the Pareto bottleneck as an engineering contradiction (*improve metric A without regressing B*, e.g., depth/capacity vs parameter/VRAM budget → Looped Transformer). Recombine discrete `method_code` primitives from `~\documents\dev\graph` (`~\arxiv_id_lists\papers\post_processed`) that resolve that contradiction.
   - Do **not** translate RSI proposals into formal FOL (overkill); use a **TRIZ Contradiction Card** (`Contradiction:`, `SuField:`, `Lens:`, `Bridge:`) paired with pseudo-code.
2. **Field Values (Parameter Distributions — Within-Species Tuning):**
   - Continuous/discrete values inside a fixed topology (`n_loops`, `n_routed`, `top_k`, `beta2`, `loop_lr_scale`, `lr_schedule`).
   - Group candidates by NEAT species (`species_id`) so incompatible topologies compete within their own niche before cross-species pruning.

## 3. Candidate Tuple: `(Concept, Code, Eval)` + Decision Model

Every RSI candidate MUST be logged as a structured tuple before a decision model selects the next combination:

1. **Concept:** TRIZ Contradiction Card + source arXiv `method_code` / `doc_id` + hypothesis ID (`H-XX`).
2. **Code:** Exact structural/loop gene diff + field-value config (`AxisSpec` / `extra_args`).
3. **Eval:**
   - **Measured complexity per compute unit:** `val_bpb`, loop/router telemetry (`per_loop_entropy`, `per_loop_kl`, `least_used_log_odds`), `tok_per_s`, `peak_vram_gib`.
   - **Downstream gate (`1M`+):** Pinned holdout `Macro-F1`, `closed_think_rate`, and binomial SE / `z`-score vs active baseline.

## 4. Multi-Gate Ladder & Strict Promotion Rule (`DEC-040`)

1. **Gate 1 (`64K`, `--skip-rl`):** Fast Pareto screen (`val_bpb` + `log(tok/s)`), paired same-seed control, `0` NaNs, `eos_rate >= max(0.25, ctrl_eos - 0.05)`.
2. **Gate 2 (`256K / 512K`, `25 TPP`):** Verify scaling transfer before spending `1M` RL compute.
3. **Gate 3 (`1M` `SFT + R1..R5` RL):** Measure true downstream `Macro-F1` + `closed_think_rate` (note: `256K` `val_bpb` wins like `--short-conv` `-0.0242 bpb` can still fail at `1M` RL).
4. **No Unbeaten Version Promotion:** NEVER mint or promote a new `vN+1` tag unless it **strictly beats** the active `vN` baseline (`> 2 SD` / outside binomial SE, zero format/EOS regression). Keep unverified/experimental runs tagged provisionally (`vN_cand_*`), log every `REJECT`/`DEMOTE` to `docs/references/features_tested.md` + `docs/references/hypothesis.md`, and consult the reject log so the decision model does not re-test closed losers unless upstream context changes.

## 5. Pragmatic Failure-Hardening Gates (Earned 2026-12-25)

1. **Backend / Runtime Parity Gate (Fail Closed):** Never trust a fast rollout/eval backend (e.g., `rust_decode`, CUDA Graph, compiled kernel) on a mutated architecture without first passing a `>= 4`-prompt logit/token parity check (`max_abs_diff <= 1e-2` / exact greedy match) and verifying zero silently skipped weights/fields or train-vs-eval capacity-drop mismatches (e.g., `--short-conv` silently ignored in `rust_decode`; fixed `1.35×` token drop in CPT MoE vs `0%` in SFT/eval). Any failure on an unverified backend or HTTP `503`/infra outage is **`NOT TESTED`**, NEVER `REJECTED`.
2. **Stage-Pinpoint Isolation & First-Lines Sanity Check:** Score intermediate checkpoints (`CPT -> Midtrain -> SFT -> RL`) and inspect failure-mode histograms (`EOS top-1`, repetition loops, router `max_expert_share`, unclosed tags) before blaming the final stage; isolate and fix the earliest broken stage cheaply on a cached checkpoint before re-running the full pipeline. On the first 1–2 progress lines of every run, verify exact step count, effective batch (`grad_accum`), active regularization terms (`moe_aux`/`entropy_reg` non-zero), and ETA — kill and fix misconfigurations immediately.
3. **Coupled-Axis Within-Species Recentering:** When a structural/NEAT gene alters gradient dilution, expert fan-out, or routing/normalization dynamics (e.g., `2/1 -> 8/2` MoE halving per-expert update frequency and concentrating sigmoid routers), declare `coupled_axes` and run a cheap within-species LR/regularization/balance re-centering before cross-species pruning.
4. **Per-Slice Archive & Cross-Lineage Admixture:** Store per-domain/per-slice score vectors alongside scalar `Macro-F1` so isolated slice wins (e.g., `Math 6/50`, `Inst 6/50`, FOL `closed_think +35.6 pp`) are not erased by aggregate averages. Schedule explicit **cross-lineage admixture** rounds combining complementary proven genes from distinct historical winners (`v11 + v12 + v13 -> v14`) rather than hill-climbing a single lineage.

## 6. Vocabulary and Solution-Space Bounds (Earned 2026-12-26)

1. **EOS-bounded solution space (AHA-20261224-027):** Add an EOS token to TRIZ candidate decoding so generation terminates inside the discovered solution space. Once a problem decomposes into TRIZ, the candidate space is well-defined up to EOS; unbounded decoding wastes budget and emits unclosed candidates.
2. **Semantic warm-start of `tok_emb` (AHA-20261224-028):** Initialize `tok_emb.weight` from an embedding model instead of random init: embed the 55 TRIZ token names/definitions with `nomic-embed-text:latest` (768d), project to 32d via SVD, and load into `tok_emb.weight`. The semantic prior speeds convergence for small-vocabulary TRIZ decoding.
