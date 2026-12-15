---
name: file-ontology
description: Derives the file ontology from requirements and the entity model, as one AST-style markdown file listing every planned or existing source file with its constants, classes, and functions. Use right after the entity model is built and before system use cases, when a Ranger or Fighter needs to know which files and symbols a feature touches, or when a system use case step must cite a defining file and function. Part of the sw-design chain.
---

# File ontology

One markdown file that lists every file the system needs and, under each file,
its constants, classes, and functions in the shape of a syntax tree. It is the
contract a Ranger works from and a Fighter's single-file brief is cut from.

Operator, 2026-12-14: the LLM sees the requirements plus the entity model,
derives the ontology once, and may overwrite its own earlier plan. The intent is
a single set of files with their symbols, not a history of drafts.

## Where it sits

`requirements -> business use cases -> entity model -> FILE ONTOLOGY -> system use cases`

- Input: the project requirements and the entity model (`entity-model` skill).
  Existing code, when there is any, is read through its real AST.
- Output: `.specs/model/file_ontology.md`, linked from the project file registry
  (`.specs/FILE_REGISTRY.md`). The registry still owns file-to-task ownership;
  this file owns what is defined inside each file.
- Consumers: `system-use-cases` cite `path :: Qualified.symbol` on the step that
  uses it. Ranger reads the whole file for multi-file work. A Fighter receives
  only its one file's block.

## Format

One `##` block per file, in dependency order. Nested bullets mirror the AST:
module, then constants, classes, functions, then methods.

```markdown
## src/reservations/constants.py  [Planned]  REQ: FR-014
- const HOLD_TIMEOUT_MINUTES: int = 15 -- hold expiry threshold; UC-012 step 3

## src/reservations/contracts.py  [Planned]  REQ: FR-014
- class ConfirmRequest -- entity: RESERVATION; identifies the reservation
  - field reservation_id: int
- class ConfirmResponse -- entity: RESERVATION; confirmation result
  - field status: str

## src/reservations/service.py  [Planned]  REQ: FR-014
- class ReservationService -- entity: RESERVATION
  - def confirm(self, req: ConfirmRequest) -> ConfirmResponse
    -- reads: HOLD_TIMEOUT_MINUTES, ConfirmRequest; produces: ConfirmResponse; UC-012 steps 3-5
```

Each symbol line carries: kind (`const`, `class`, `field`, `def`), name, type or
signature, a one-line responsibility, and what it reads and produces where it is
a process. Each file header carries its status (`Planned` or `Existing`) and the
requirement IDs it serves. Attach entity names from the entity model and use
case steps once system use cases exist.

Rules for the file:
- Record each definition once, in the file that owns it; refer to it elsewhere
  by `path :: Symbol`.
- Named constants live in the project's defining constants module; list each one
  that a process reads or that decides a branch.
- Mark generated code versus handwritten code in the file header.
- Unresolved owners are marked `[Open]` with the affected steps named, not guessed.

## Procedure

1. Read the requirements and the entity model. Read the existing code's AST where
   code exists (for Python, `ast` module output) and mark those definitions `Existing`.
2. Derive the files and symbols the requirements need. Prefer the project's
   existing modules and names over new ones; add a file only when no incumbent fits.
3. Write the whole file. A second pass may overwrite the first: regenerate the
   file, do not append a revised copy. One pass is usually enough.
4. Check the gates below, then hand off to `system-use-cases`.
5. After implementation, reconcile: re-derive `Existing` entries from the real
   AST and flag any symbol the code defines that the ontology does not list.

## Gates

- Every requirement that has observable behavior maps to at least one symbol.
- Every symbol traces to a requirement or entity; a symbol with neither is removed
  or justified.
- Every system use case step that names a file or function cites a symbol that
  exists in this file.
- No symbol appears under two files.
- Entities from the entity model each have a defining class or schema here, or a
  stated reason they do not.

## Change flow and history

Changes that start downstream (a system use case step that needs a new entity,
field, file, or function) update the artifacts in this order, never the
reverse:

1. Entity model (`entity-model`).
2. File ontology (this file).
3. The system use case step that cited the change.

Each artifact keeps the current schema as one set, plus a `## Change log` at
the bottom with one dated entry per change: what was added, removed, renamed or
moved, the trigger (system use case step or requirement ID), and the entry in
the entity model that caused it. Overwrite the current schema; append, never
rewrite, the change log. Commit the file with the change so git history and the
change log agree. This is how the file and function schema's change over time is
read back.

```markdown
## Change log
- 2026-12-14 add `ReservationService.confirm`; moved `HOLD_TIMEOUT_MINUTES` to constants.py
  -- trigger: UC-012 step 3; entity model entry 2026-12-14 (RESERVATION.hold_expires_at)
```

## Does not

- Decide behavior. A change in observable behavior goes back to requirements.
- Hold function bodies, test code, or task status.
- Replace the entity model's ER diagram or attribute tables.

## Provenance

Operator instruction, 2026-12-14 (this session). Supersedes the file-ontology
table that lived inside `entity-model/SKILL.md` ("File ontology for system
design"), which now points here.
