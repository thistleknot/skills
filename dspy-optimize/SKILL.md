---
name: dspy-optimize
description: >
  Contract-first 3-tier optimization loop: DSPy/MLflow (triage & spec alignment) ->
  PyEcoreGen (deterministic schema generation) -> pi on NVIDIA NIM (surgical file diffs
  over an existing starting-state codebase). Use when evolving a codebase against a spec
  kit (entity model, AST file ontology, system use cases, Ecore) without rewriting files
  from scratch.
metadata:
  status: active
  last_validated: 2026-12-25
  validation_method: session
---

# DSPy-Optimize (Contract-First Spec-to-Code Alignment)

## Core Principle

Never ask a single DSPy prompt to hold or rewrite an entire codebase. Start from the **existing working codebase** as the initial state, anchored by an AST-verified file ontology and Ecore metamodel, and evolve it through targeted deltas.

## Prerequisites (Starting-State Anchor)

Before running the optimization loop, ensure the workspace has:
1. **Requirements & System Use Cases:** `docs/requirements.md`, `docs/use_cases/UC-*.md`, and `.specs/use_cases/system_use_cases/` with `## Implementation Trace` (`Inputs | Processes | Outputs`).
2. **Entity Model & AST File Ontology:** `docs/entity_model.md`, `.specs/FILE_REGISTRY.md`, and `.specs/model/file_ontology.md` (derived from AST of existing modules; zero duplicate symbol owners).
3. **Ecore Metamodel & Generated Types:** `.specs/model/ecore/*.ecore` -> `pyecoregen -e <model.ecore> -o <generated_dir> --auto-register-package` (byte-identical regeneration).

## 3-Tier Execution Loop

1. **Tier 1 — Triage & Spec Alignment (`DSPy` + `MLflow`):**
   - Inputs: failing gate/test trace, `.specs/model/file_ontology.md`, and relevant `UC-*.md` / `entity_model.md`.
   - Classify which layer owns the defect (`Ecore`, `UseCase`, `Runtime`, `DSPySignature`).
   - Emit only the affected spec/markdown diff and a **scoped target list**: `(file_path, symbol_names, action: edit|create|delete, change_intent)`.
   - Use **shaped** `[0.0..1.0]` partial-credit metrics (e.g. `episode_opt_metric`: schema + IDs + delta + NLI fraction) for DSPy/MLflow optimization while keeping **strict binary** acceptance metrics (`episode_metric`) for gating.
2. **Tier 2 — Deterministic Regeneration (`pyecoregen`):**
   - Whenever `.ecore` changes, run `pyecoregen` deterministically to regenerate `generated/` classes and enums with zero LLM involvement.
3. **Tier 3 — Surgical File Edits via `pi` (NVIDIA NIM, e.g. `qwen/qwen4-35b-a3b`):**
   - Visit **only** the tagged files from Tier 1.
   - Read only the relevant symbol ranges and the updated `UC-*.md` `Implementation Trace`.
   - Apply `edit`, `create`, or `delete` operations (syncing `.specs/FILE_REGISTRY.md` and `file_ontology.md` when files/symbols change).
   - Run the named `pytest` / NLI / `sphinx` / `verify_deliverables` gate and feed pass/fail + diff footprint back to MLflow/DSPy as the Tier 1 reward.

## Bidirectional Alignment Rule

- **Upstream -> Downstream:** Spec/Ecore edits flow through `pyecoregen` -> `pi` diff edits -> `pytest` verification.
- **Downstream -> Upstream:** When a runtime or NLI gate exposes a contract gap (e.g., unconstrained free text failing copula NLI), backfill `entity_model.md` / `file_ontology.md` / `UC-*.md` / `.ecore` first rather than piling on prompt-only patches.
- **End-to-End Consumer Parity:** Whenever Tier 3 introduces a new config, schema, or model field, enumerate and verify every downstream consumer (train, export, fast inference backend, eval) either implements it or fails closed — silent no-op consumers invalidate downstream metrics (`NOT TESTED`, never `REJECTED`).

## Dead Ends — Do Not Use

- **Monolithic full-file DSPy rewrites:** Blows context, drops existing invariants, and creates `0.0` optimization cliffs.
- **Unconstrained free-text fields in strict NLI slots:** Enforce atomic single-clause descriptors (e.g. `<= 5` words, no `;`) at the schema boundary before NLI.
- **Binary-only optimization metrics:** Causes `Bootstrapped 0 full traces` during DSPy compilation; separate shaped optimization metrics from binary acceptance gates.
- **Silently ignored fields in fast inference/eval backends:** Adding a field to training/export without implementing or failing closed in the fast rollout/eval backend creates fake regressions; verify parity on `>= 4` inputs before trusting any delta.
