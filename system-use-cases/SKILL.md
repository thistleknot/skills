---
name: system-use-cases
description: Create or review system-level use cases with traceable requirements, preconditions, ordered flows, alternatives, postconditions, and tagged business rules; apply them as the grounded intent source for action plans.
status: active
last_validated: 2026-11-27
supersedes: []
superseded_by: null
validation_method: theoretical
---

# System Use Cases

## Purpose

Specify one system-level action contract per use case so design work and
action plans share the same grounded intent, inputs, branches, and outcomes.
Use this skill when creating system use cases or when a plan needs a stable
behavioral source for implementation and critique.

## Applicability Envelope

**Works well when:** requirements, business use cases, and the entity model
provide traceable intent, and expected outcomes can be observed.

**Fails or degrades when:** source intent leaves behavior unresolved or a shared
artifact has multiple concurrent writers; record the gap and block dependent
work or serialize the shared edit.

**Environment assumptions:** stable requirement, entity, business-rule, and
task identifiers are available with accessible source artifacts.

## Boundary

- Business use cases state outcomes an end user wants; system use cases state
  how the system responds to an actor or event to produce those outcomes.
- Start from accepted requirements, business use cases, the entity model, and the file ontology maintained by `file-ontology`. A change made here to a step that alters entities or symbols goes back upstream in order: entity model first, then file ontology, each with a dated change entry.
  Cite their IDs and source locations; do not invent requirements, entities,
  actor permissions, data, or implementation architecture.
- Keep `use-case-spec` authoritative for project-specific file structure and
  validation. This skill defines the system behavior and provenance contract.

## Required record

Write one record per system use case with these fields, in this order:

| Field | Required content |
|---|---|
| Use Case ID | Stable unique identifier in the project format (`UC-XXX` in `use-case-spec` or `SUC-XXX` in a dedicated system-use-case namespace). Preserve existing IDs and never reuse a retired ID. |
| Use Case Name | Verb phrase naming the system goal. |
| Primary Actor | Person, external system, timer, or initiating system component. |
| Goal | Observable result the primary actor needs from the system. |
| Status | `Draft`, `Reviewed`, `Approved`, `Implemented`, or `Verified`; record the evidence for every transition. |
| Linked Requirements | Requirement IDs and source locations; mark an unresolved link as open instead of guessing. |
| Preconditions | Required starting state, actor authority, and available input; state none only when verified. |
| Main flow steps | Ordered actor/system exchanges. Each response states the input or state read and observable result, with input, process, and output references beside the step. |
| Alternative Flow(s) | Trigger, branch steps, and return point or terminal outcome for each material exception or choice. |
| Success postcondition | Observable state and response after successful completion. |
| Failure postcondition | Observable state after failure, including what is preserved, rejected, or compensated. |
| Tagged Business Rules | Stable `BR-XXX` IDs, normative rule text, and source; tag the flow steps they constrain. |

Do not collapse success and failure into one vague postcondition. Do not write
steps such as “validate,” “process,” or “handle error” without naming the
condition and observable result. A branch with no defined result is an open
specification question, not an implementation choice.

## Provenance and flow contract

1. Assign a stable ID and cite upstream requirement, business-use-case, entity,
   and business-rule sources wherever they apply.
2. Express each step as a concrete event/state/condition triplet:
   `when <event>, if <condition>, the system <observable response/state change>`.
   Cite the responsible modeled entity when applicable and attach the reviewed implementation references as described below.
3. Give each alternative an explicit trigger and outcome. Include rejected input,
   unavailable dependency, duplicate/replayed request, and concurrent change
   branches when the upstream intent or system boundary makes them applicable.
4. State exactly what remains unchanged on failure and what can be retried.
   Do not imply atomicity, idempotency, ordering, or rollback without a source
   rule or verified design decision.
5. Trace every flow step and tagged business rule to upstream evidence. If the
   source does not determine behavior, record an open question and block
   approval of that behavior.
6. Record status with evidence. A document existing does not mean it was
   reviewed, implemented, or verified.

## File and symbol annotations

For each project-owned step in the main flow and material alternatives, copy
its reviewed input, process, and output references from the file ontology.
Use `path :: QualifiedSymbol` for named definitions and the path alone for
whole-file schemas. Include each participating class, method, or function,
the input definitions and named constants the step uses, and the output
contract for that step or branch. An input or output column can be empty
when that role does not apply to the step.
Mark a purely actor or external step as such where ownership could be unclear.
If a required reference is missing or disputed, mark the step open and return it to the
ontology owner before handing off that work.

Keep the behavioral sentence separate from the annotation. Use a supported
step annotation or a table in the system use case keyed by main step or
alternative ID and step number. For `use-case-spec` documents, use an extra
`## Implementation Trace` section with a table such as this one.

| Flow step | Inputs | Processes | Outputs |
|---|---|---|---|
| Main 4 | `src/reservations/contracts.py :: ConfirmRequest`, `src/reservations/constants.py :: HOLD_TIMEOUT_MINUTES` | `src/reservations/service.py :: ReservationService.confirm` | `src/reservations/contracts.py :: ConfirmResponse` |

When a path or symbol changes, update the ontology first, then refresh every
affected system use case and requirement trace. Confirm every reference resolves to one registry entry and matches the
role, process relationship, and requirement links for that step. Check existing pairs against source definitions and planned pairs
against the reviewed design.

## Action-plan use

Use an approved system use case as the source of truth when forming a plan of
action. Each plan item must identify its system use case ID and the exact flow,
alternative, rule, or postcondition it advances. Carry the source IDs and
locations into the item so the intent survives task import and reassignment.
Carry the affected input, process, and output references into each task.

Before parallel execution, freeze the approved use-case revision and make the
plan's task IDs and file ownership unique. State dependencies explicitly; two
workers must not own the same mutable plan row or shared artifact at once.
Keep one coordinator as the writer of shared plan and burndown state, reconcile
worker results by task ID, and advance a dependent item only after its required
predecessor evidence is recorded. If evidence changes the use case, pause only
dependent work, revise and re-approve the affected contract, then update the
plan with a dated provenance note. Never silently rewrite the source intent to
match implementation.

## Validation gate

An approved system use case has all required fields, unique ID, linked source
requirements, observable preconditions and postconditions, complete main and
material alternative flows, tagged sourced rules, and no unresolved behavior
that the plan depends on. Review success and failure paths separately.

For use-case records used to derive an action plan, also confirm every plan
item points to one or more specific source steps or rules, its expected result
is observable, its dependencies form an acyclic order, and shared mutable
artifacts have a single writer.
