---
name: dspy-alphaevolve
description: >
  Evolutionary prompt and DSPy-module optimization using a hard deterministic
  correctness floor, cheap rephraser mutations (N=10 variants), and a
  position-bias-controlled LLM-as-a-judge tournament (3 randomized orderings of
  packaged outputs) that feeds structured failure critiques back to the rephraser
  until stakeholder requirements pass.
---

# DSPy-AlphaEvolve (Prompt & Pipeline Evolution)

Evolve prompts, DSPy signatures, and structured inference pipelines by combining **deterministic hard gates** with a **position-bias-controlled judge tournament** and **critique-driven mutation**.

## Separation of Concerns (vs. Sibling Skills)

| Skill | Evolves | Primary Gate |
|---|---|---|
| `dspy-alphaevolve` | Prompts, DSPy signatures/modules, extraction/synthesis pipelines | Deterministic floor + 3× randomized-order stakeholder judge |
| `alphaevolve` | Code kernels, optimizers, ML architectures (`# EVOLVE-BLOCK-START`) | Unit/NaN floor + `64K` A vs B GPU tournaments |
| `dspy-optimize` | Spec-to-code alignment (`Ecore` -> `pyecoregen` -> surgical diffs) | `pytest` / NLI / `sphinx` contract gates |

**How they compose:** Use `dspy-optimize` when a failure exposes a missing schema or contract field; use `alphaevolve` for code/model-architecture blocks; use `dspy-alphaevolve` to optimize the prompts and DSPy modules inside those pipelines against qualitative + quantitative stakeholder criteria.

## 4-Stage Evolutionary Loop

1. **Mutate (Cheap Rephraser, `N = 10`):**
   - Use a fast, low-cost model (or DSPy mutator) to generate `10` prompt/signature variants from the current incumbent and the previous round's judge critique.
   - Keep output schemas, IDs, and hard constraints frozen outside the mutable prompt block.

2. **Hard Deterministic Correctness Floor (0 Judge Calls):**
   - Run all `10` variants on a pinned input battery (with fixed seeds/inputs).
   - Reject immediately—before spending any judge calls—if a variant fails deterministic checks: schema validity, abstention calibration on sparse inputs, attribution/mediation rules, or held-out quantitative floors (e.g., Brier score / accuracy).
   - **Production-path parity check:** Ensure the deterministic floor executes the exact downstream runtime and field contract (no silently dropped fields, adapters, or schema flags between prompt eval and production); missing consumer support or provider/judge HTTP `503`/timeout faults record **`NOT TESTED`**, NEVER candidate rejection.

3. **Position-Bias-Controlled Judge Tournament (`3×` Randomized Orderings):**
   - Package the surviving outputs together under anonymized labels (`Candidate_A`, `Candidate_B`, ...) and present the bundle to the stakeholder judge (e.g., `gpt-6.3-astra`) in **3 independent randomized orderings** (`3` judge calls per generation, not `N × 3`).
   - **Randomization as control:** Comparing the 3 orderings separates genuine quality preference from position bias and sampling noise. If the winner is invariant across orderings (or wins ≥ 2/3) *and* the judge confirms all requirements are met, promote the winner and stop.
   - **Sample=1 shortcut:** Only collapse to `1` ordering when deterministic/empirical checks already show zero order sensitivity on the target judge.

4. **Critique-Driven Next Generation (Bounded):**
   - If no candidate satisfies the judge's requirements, extract the judge's stated defects and feed them directly to the cheap rephraser to produce `10` targeted mutations.
   - **Per-slice critique preservation:** Track per-slice pass vectors alongside overall tournament rank so partial-slice strengths feed cross-candidate recombination in the next generation rather than being erased by aggregate averages. Tag HTTP `503`/timeout failures as `NOT TESTED` and exclude them from negative critiques.
   - Bound the loop (e.g., max `3` generations, `< 15 min` total) and log each generation's survivors, order-consistency, and disposition.

## Anti-Patterns

- **Judging unvalidated outputs:** Never pay for LLM-as-a-judge calls on candidates that fail deterministic schema, abstention, or held-out checks.
- **Uncontrolled single-order ranking:** Never pick a winner from one fixed presentation order when comparing ≥ 2 candidates; always randomize order across ≥ 3 calls unless order invariance is already established.
- **Prompt-patching schema gaps:** If the judge rejects outputs for missing fields or wrong data semantics, update the schema/spec (`dspy-optimize`) instead of mutating the prompt.
- **Rejecting on unverified downstream paths:** Never log a prompt/module as failed if the eval harness silently drops a required field, flag, or adapter relative to production (`NOT TESTED`).
- **Conflating infra `503`s with candidate quality:** Never feed provider/judge HTTP `503` or timeout errors back to the rephraser as negative critiques (`NOT TESTED` + backoff instead).
