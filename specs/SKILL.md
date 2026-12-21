---
name: specs
description: >
  Orchestrate project specifications from intake through requirements,
  business and system use cases, entity models, and functional diagrams.
  Retrieves the specialist authoring rules and records project requirements
  and artifact paths through workspace-scoped Specs MCP tools. Use when
  starting, continuing, or reverse-engineering a project's specification set.
metadata:
  category: methodology
  complexity: advanced
---

# specs: ordered project specification workflow

This skill owns orchestration, stage order, `.specs` paths, and Specs MCP
registry calls. It does not duplicate the notation and artifact rules owned by
specialist skills.

## Retrieve the governing rules

Before authoring, call `retrieve_skills` for the relevant specialist guidance:

- Always retrieve `spec` for requirements and rendered specification rules.
- Retrieve `requirements` when deriving the requirements catalog.
- Retrieve `use-case-spec` for use-case format and `system-use-cases` for system behavior and file/symbol traceability.
- Retrieve `entity-model` for the entity model and its companion file ontology.
- Retrieve `use-case-diagram` or `business-process` when the requested diagram
  is a use-case diagram or BPMN process; retrieve the diagram skill for other
  functional diagrams.
- Retrieve `reverse-engineer` for brownfield reconstruction.

Read each returned skill before writing its artifact. The retrieved authoring
skill governs its artifact contents; this skill governs where and when it is
created.

## Project artifact layout

```text
.specs/
  FILE_REGISTRY.md                   # file ontology, when no registry exists
  features.md                        # feature catalog and acceptance status
  future_directions.md               # deferred/speculative ideas (kept out of reqs/decisions)
  lessons_learned.md                 # empirical state + action + outcome -> law log
  reqs/
    requirements.db                  # project requirement registry (SQLite)
    requirements.md                  # pure testable WHEN/SHALL requirements
    decisions.md                     # typed design decisions (how/why choices)
    interpretations.md               # decisions made where intent was derivable
  research/                          # paper/theory gap mappings and equations
  use_cases/
    business_use_cases/              # stakeholder outcomes and scope
    system_use_cases/                # concrete system interactions
  model/
    entity_model/                    # domain entities and relationships
    file_ontology.md                 # AST-style files, constants, classes, functions
    diagrams/
      functional/                    # use-case & data-flow diagrams and sources
      architecture/                  # layer, component, and schema diagrams and sources
    ecore/                           # Ecore metamodel
  tasks/                             # implementation handoff artifacts
  traceability/                      # REQ -> UC -> code -> test matrix
  validation/                        # verification receipts and acceptance evidence
```

Create only the directories needed for the current stage. Keep detailed,
reviewable artifacts as files under `.specs`; the SQLite registry stores
requirements and an index of artifact IDs, types, and relative paths.

## Stage order and gates

1. **Intake and evidence.** Identify the target workspace, stated objective,
   available source material, and existing `.specs` artifacts. For existing
   systems, inspect code/configuration and trace behavior before asserting it.
2. **Requirements.** Retrieve `spec` and `requirements`; author testable
   requirements first, validate them, initialize `.specs/reqs/requirements.db`,
   and store each requirement through `project_add_requirement` with the
   absolute workspace root. Query them back through
   `project_query_requirements` before advancing.
3. **Business use cases.** Retrieve `use-case-spec`; write stakeholder goals
   and outcomes under `.specs/use_cases/business_use_cases/`. These follow the
   approved requirement set; do not create system interaction detail here. Use
   the specialist `UC-XXX` ID and filename convention, assigning IDs uniquely
   across both business and system use-case folders.
4. **Entity model.** Retrieve `entity-model`; derive entities, attributes,
   and relationships from requirements, business use cases, and available
   evidence. Write under `.specs/model/entity_model/`. Plan and review the file
   ontology alongside it, including inputs and named constants, processes, and
   output contracts. Backfill requirement implementation references and
   refresh affected existing system use cases.
5. **System use cases.** Retrieve `system-use-cases` and `use-case-spec`; specify
   actor-system interactions, alternatives, and failures. Annotate project-owned
   steps with the corresponding input, process, and output references from the file ontology. Write under `.specs/use_cases/system_use_cases/`.
6. **Functional diagrams.** Retrieve the diagram-specific skill. Derive
   diagram elements and flows from system use cases, and save editable source
   plus rendered output under `.specs/model/diagrams/`.
7. **Registry and completion check.** Register each existing artifact with
   `project_register_artifact`, using an ID, type, and workspace-relative path.
   Verify all requirement records and artifact paths, run the specialist
   validators, and report missing evidence or open decisions.

The dependency chain is:

```text
intake -> requirements -> business use cases -> entity model + file ontology
        -> system use cases -> functional diagrams -> validation
```

Do not populate later-stage folders before their inputs pass the prior gate.
If a later artifact reveals a requirement gap, update the requirement and
re-run each dependent stage in order.

## Specs MCP contract

Use only these project-scoped tools for project records:

- `project_add_requirement(workspace_root, title, criteria, priority)`
- `project_query_requirements(workspace_root, query)`
- `project_register_artifact(workspace_root, artifact_id, artifact_type, relative_path)`

Pass the absolute workspace root on every call. The server fixes the database
to `<workspace>/.specs/reqs/requirements.db`; never use an arbitrary DB path
and never substitute the harness-global `add_requirement` or `render` tools.
Artifact registration requires the file to exist inside that workspace's
`.specs` tree. The MCP registry indexes files; it does not author, validate,
or render their content.

If a tool is absent from the live MCP catalog, stop relying on that tool and
report the stale service deployment as the blocking defect; keep project files
as the source artifacts and do not write records to the global DB.

## Validation

- Each stage's required inputs exist and passed its specialist validator.
- Requirements are present in the selected workspace database and query back.
- Every registered artifact path resolves within `.specs` and exists.
- Business use cases precede entity and file modeling, which precede system
  use cases and functional diagrams. Validate file/symbol annotations against
  the registry and backfill trace links in the requirement records or their
  existing traceability view.
- Claims derived from source evidence are distinguished from interpretation.
- No requirement or artifact was written to the harness-global Specs DB.
