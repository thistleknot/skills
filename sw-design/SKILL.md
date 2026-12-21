---
name: sw-design
description: Starts with project requirements and chains business use cases, entity models, system use cases, functional diagrams, Ecore, and generated classes before handing validated implementation work to agentic-kanban. Verifies downstream objectives against upstream intent with concrete inputs, expected output formats, and observed evidence. Retrieves specialist guidance through the specs skill and workspace-scoped Specs MCP records. Use for sw-design, spec-to-model workflows, AIUP, Ecore, DDSE, decision records, or intent-to-output verification.
license: MIT
metadata:
  category: methodology
  complexity: advanced
---

# sw-design: specification to requirements to models to generated classes

Each stage narrows the one before it. Use the earlier stage's output when it
exists. Later stages augment it and never restart from scratch.

## Required completion contract

A full `sw-design` request selects the complete chain below. A small example,
working app, PRD/design pair, tracker title, or imported story does not reduce
that scope. A narrower request must explicitly name omitted stages and reasons
in the project deliverables manifest; never infer omission from app size.
Read [references/completion-contract.md](references/completion-contract.md)
before producing or repairing a project. This contract and the current `.specs`
order supersede conflicting historical layout/order guidance.

High owns requirements, user stories, business/system use cases, entity model,
UML, Ecore, generation design, and implementation contracts. Medium sequences
work and checks evidence. Low implements those contracts and must not repair
or invent upstream architecture. Return missing upstream artifacts to their
design owner before continuing. These are responsibilities; do not claim a
model profile performed work unless that profile actually ran.

Before saying complete, enumerate physical artifacts and run
`python <this-skill>/scripts/verify_deliverables.py <workspace>`. Include current
requirements/stories, both use-case layers, entity model, UML source and render,
decisions, Ecore, generated classes, tasks, traceability, and validation evidence.
Verify model loading, actual generation, generated imports, operation coverage,
and application behavior separately. After derivation changes, reconcile
handwritten behavior, regenerate structure, rebuild executables, and validate
the rebuilt output. Preserve hashes and command evidence. Missing tools or a
failed gate means partial completion with the exact missing artifact; never
fabricate approval, a registry, or successful generation. Historical exports
do not satisfy current artifact requirements.

## Flow

For project specification intake and artifact creation, invoke the `specs`
skill first. `specs` retrieves the specialist `spec`, requirements, use-case,
entity-model, reverse-engineering, and diagram rules as needed, then enforces
the ordered project `.specs` layout and uses workspace-scoped Specs MCP tools.
This skill continues the design stages beyond that handoff (decisions, UML,
Ecore, generation, and implementation planning).

For a harness-tracked workflow, the artifact envelope, required output kinds,
approval authority, validation, and resume behavior come from
`~/.harness/sdd-deliverables-contract.md`; this skill remains authoritative for
the design content and dependency order. The typed checkpoint gate is
`~/.harness/specs/sdd_workflow.py`; run `python -m specs.sdd_workflow` from the
`~/.harness` root and pass the target project as `--workspace`. Its `init`,
`advance`, and `resume` commands validate ordered artifact handoffs, hashes,
and approvals; they do not author artifact contents. It is a typed sequential
checkpoint gate; its current module contract defers the LangGraph dependency.
Use this gate when it is installed and validate each output before advancing.

Specification order: intake and source evidence → project requirements registry → business use cases → entity model + file ontology → system use cases → functional diagrams → optional UML/Sphinx-Needs mapping → Ecore → pyecoregen classes. Capture typed decision records (MDD/ADR/CDR/EDR/IDR) at the stage where a consequential choice is made; they clarify or constrain requirements and downstream artifacts, but do not move the project registry behind a tool-specific requirement renderer.

At the system-use-case stage, read and apply
[`system-use-cases`](../system-use-cases/SKILL.md) after requirements, business use
cases, and the entity model are available. It owns the system behavior, provenance,
flow, alternative, and postcondition contract; `use-case-spec` remains authoritative
for project-specific use-case document format and validation. Carry source requirement,
entity, and business-rule IDs into each step. Do not use the contract to invent upstream
requirements, entity structure, or implementation architecture.

## Application architecture, including MVC

Derive application boundaries from requirements and system-use-case behavior;
do not impose MVC when the product's shape calls for another architecture. When
MVC fits, make the responsibilities explicit:

- **Model:** owns domain state, calculations, and business invariants; it does
  not depend on UI or transport frameworks.
- **View:** presents information and accepts input through the relevant UI or
  interface; it does not own business rules.
- **Controller:** translates an incoming user or system action into model
  operations and selects the resulting response; keep coordination out of the
  model and view.

Treat MVC as an application responsibility split, not as a persistence schema
or a requirement to create one class per role. Use the project's established
names and boundaries when they express the design more clearly. For a
consequential architecture choice, record the selected boundary, alternatives,
requirement and use-case trace, rationale, and trade-offs in the decision
record created at that design stage. Show the chosen components and their
dependencies in the functional architecture diagram; trace each system-use-
case operation to its responsible component. Keep the domain model independent
of presentation and transport even when the application does not use MVC.

Full flow with per-feature source trace (feeder gate, brownfield code-graph ladder,
stages 1-6, cross-cutting layers, citation law): `references/integrated-flow.md`.

## Specs MCP artifact and traceability flow

The Specs MCP server exposes persistence and traceability operations; its
CRUD/graph tools do not execute the typed checkpoint gate. Project records use
the explicit `project_*` tools, which bind to the workspace requirements DB:

1. Query existing project requirements and inspect workspace evidence before
   creating anything. Pass the absolute workspace root to every `project_*`
   operation.
2. Store requirements and artifact path metadata in
   `<workspace>/.specs/reqs/requirements.db`. Keep detailed specs, UML, use
   cases, and entity models in their governed project files.
3. Follow the dependency order in the `specs` skill. Create each dependent
   artifact only after its inputs exist. Project registry calls do not execute
   the typed checkpoint gate or render Markdown views.
4. Validate EARS text and run cross-analysis where its inputs exist. Query the
   workspace registry after writes and verify each indexed file exists. Do not
   use global CRUD or render tools for project data.

Use graph edges such as `derives_from`, `produces`, `validates`, `implements`,
and `tests` only when their direction matches the evidence. A graph node without
stored artifact content is an index, not a substitute for the artifact.

## Objective verification and staged testing

**Tests are evidence against the spec. They cannot prove the spec is right.** Review whether the declared downstream objective and its observed result match the operator's upstream intent; source code is not the review artifact.

Before implementation, define the verification contract:

`upstream intent → downstream objective → verifiable input → expected output → observed output → disposition`

| Field | Required content |
|---|---|
| Upstream intent | Requirement, business-use-case, and decision IDs; cite the source statement |
| Downstream objective | Observable user outcome or artifact the work must produce |
| Verifiable input | Concrete values, initial state, actor/event sequence, environment, and relevant input format |
| Expected output | Semantic result plus exact value or bound, visible response/state, and required artifact format/schema/path |
| Check and evidence | Test phase, executed acceptance check or deterministic artifact inspection, observed result, evidence path, and bug/disposition |

Record one shared matrix in the existing `.specs/validation/` report or a linked intent-verification artifact. Extend the incumbent report; do not create one report per case. For each system-use-case episode, include pre-state and event sequence as inputs and post-state, visible response, alternatives, and errors as expected outputs.

Define expected outcomes from upstream intent before implementation; run checks at the earliest layer that can observe them:

1. **Specification:** derive concrete acceptance vectors from requirements and system-use-case flows. The human checks that each vector expresses the intended objective and that its input and expected output are explicit. If intent cannot determine the expected output, record an open question before implementation.
2. **Implementation:** run unit and component checks against those contracts as each layer is built. These checks locate behavior defects close to their source; a passing agent-authored test suite alone does not validate the spec.
3. **Merged-feature test environment:** deploy the feature merge to the project's designated test environment and exercise integration paths, shared state, and feature interactions. Record the build/revision, inputs, observed outputs, and bugs. Fix reported bugs and rerun affected checks before publishing the feature to testers.
4. **User acceptance testing:** testers exercise representative user workflows and judge whether the feature meets the business objective. Capture feedback, update bugs, and retest fixes before release.

UAT is not a sequential set of unit tests. A workflow can sequence dependent operations, but unit tests isolate component behavior; cross-component sequences belong to integration or end-to-end checks. UAT's decision is whether the user-valued outcome is met in the deployed feature.

The human review packet is the intent trace, test inputs, expected output/formats, observed results, evidence, and bug disposition. Do not require source-code review for acceptance. If an important risk has no observable check, report it as uncovered instead of inferring a pass. On mismatch, repair the earliest broken artifact in the intent chain, then regenerate or recheck its dependents.

## Implementation handoff to agentic-kanban

After the selected `sw-design` stages and their artifact gates pass, hand implementation execution to the `agentic-kanban` MCP. The design artifacts remain the specification source; Kanban becomes the source of truth for implementation story state. Requirements #88-#93 govern the handoff and default MCP allowlist.

Create a separate Kanban-importable plan under the workspace `.tmp/` tree; do not reuse or overwrite speckit's `plan.md`, `tasks.md`, or a board-generated `plan.md`. Map each implementation task to one story. Each story must preserve its source REQ and decision IDs, design artifact paths, changed files, and a concrete verification check that cites the intent-to-objective matrix, fixed input, expected output/format, and evidence location. Encode dependencies with `## Layer <n> - parallel|sequential` headings; the importer derives dependencies from those layers. Use unique `T<n>` IDs and one stable feature title.

Import the plan once with `import_plan(project_root, session, plan_path, feature_title)`. Record the returned feature and story IDs with the evidence receipt. On resume, call `list_stories` with the recorded feature ID; if import reports a duplicate title, stop and resume the existing feature. A ready story is claimed through `claim_story`, which creates its branch and worktree after the main checkout passes the clean-tree guard. A different session reviews the packet and accepts or rejects it; the assignee addresses rejection feedback and resubmits. New requirements return to the affected design stage, then become additive follow-up stories on the existing feature.

The MCP supports story dependencies and review feedback, not a separate issue database. Represent implementation blockers as dependencies or follow-up stories, and do not treat an imported `[BLOCKED]` status as a hard lock: the current importer stores it as a todo story with a note that can still be claimed. Do not mark the board plan read-only in a project file manifest unless the imported plan is actually a durable, rendered project artifact.

## AIUP `.specs` layout and ordered handoff

Use the `specs` skill to retrieve specialist authoring guidance, create and validate each stage, and call the workspace-scoped Specs MCP registry.

| Order | Artifact | Path | Depends on |
|---:|---|---|---|
| 1 | Requirements, decisions & features | `.specs/reqs/requirements.db`, `requirements.md`, `decisions.md`, `interpretations.md`, `features.md`, `research/` | Intake and evidence |
| 2 | Business use cases | `.specs/use_cases/business_use_cases/` | Requirements |
| 3 | Entity model and file ontology | `.specs/model/entity_model/` and `.specs/model/file_ontology.md` (linked from `.specs/FILE_REGISTRY.md`) | Requirements and business use cases |
| 4 | System use cases | `.specs/use_cases/system_use_cases/` | Entity model and file ontology |
| 5 | Functional & architecture diagrams | `.specs/model/diagrams/functional/` and `.specs/model/diagrams/architecture/` | System use cases & entity model |
| 6 | Ecore model | `.specs/model/ecore/` | Validated entity model and UML |
| 7 | Generated classes | project generated-source package | Loadable Ecore model |
| 8 | Tasks, traceability & verification | `.specs/tasks/`, `.specs/traceability/`, `.specs/validation/`, `lessons_learned.md`, `future_directions.md` | Generated imports and operation map |

Business use cases state end-user outcomes. System use cases specify concrete subsystem interactions, alternatives, and errors. Use `entity-model` for the domain model, then `file-ontology` to derive the AST-style list of files, constants, classes and functions (inputs including `constants.py` and its named constants, processes, outputs) from the requirements plus that model. When a change at the system-use-case stage alters either, update the entity model first, then the file ontology, and record a dated change entry in each so the schema history is readable. Backfill affected requirements with implementation references. Use `system-use-cases` to attach the reviewed references to the relevant main-flow or alternative step. Functional diagrams follow the system-use-case flows. A clarification to a requirement reopens every dependent stage in this order.
The former parallel-stage layout and its retained DDSE notes are archived in
[`references/legacy-aiup-layout-2026-11-14.md`](references/legacy-aiup-layout-2026-11-14.md).

## Stage gates

- 1 to 2: requirements query back from the project DB, pass EARS validation, and have no blocking clarification markers.
- 2 to 3: each business use case traces to requirements and names an actor and user-valued outcome.
- 3 to 4: entity definitions trace to requirements and business use cases; keys and relationships are explicit, and project-owned operations have reviewed definitions that link their inputs, named constants where used, and output contracts in the file ontology.
- 4 to 5: system use cases attach those references to the relevant steps, trace operations to modeled entities where applicable, and pass the use-case validator.
- 5 to 6: each functional-diagram element traces to a requirement and system use case; source and render agree.
- 6 after: the `.ecore` file loads; pyecoregen generates without error; the package imports; each system use case maps to an operation or documented external step.

## Entity model to Ecore mapping

Check each type against the installed pyecore/pyecoregen version before relying on it.

| Entity model | Ecore |
|---|---|
| `Long` | `ELong` |
| `Integer` | `EInt` |
| `Decimal` | `EBigDecimal` |
| `String` | `EString` |
| `Boolean` | `EBoolean` |
| `Date`, `DateTime` | `EDate` |
| `Binary content:` description | `EByteArray` |
| `Values: a, b` | `EEnum` with those literals |
| `Primary Key` | `EAttribute` with `iD = True` |
| `Foreign Key (X.col)` | `EReference` to class X |
| Cardinality `\|\|--o{` | many-valued reference, lower bound 0 |
| Cardinality `\|\|--o\|` | single-valued reference, lower bound 0 |
| `Not Null` | lower bound 1 |
| `Optional` | lower bound 0 |
| `Min`, `Max`, `Unique`, `Format` | Ecore has no slot for these; record them as `EAnnotation` |

Decisions to record in the UML stage, not to guess here:
- Composite primary keys: several id attributes, or one containment key.
- Containment versus plain reference for owner-to-child foreign keys.

## Applicability Envelope

**Works well when:**
- Upstream intent can be traced to observable outcomes and concrete inputs.
- Expected values, tolerances, artifact formats, and output evidence can be stated before implementation.

**Fails or degrades when:**
- Intent is ambiguous, required inputs are unavailable, or outputs cannot be observed; record the unresolved condition and do not claim verification.
- A high-impact risk has no independent observable check; add a check or disclose the uncovered risk.

**Environment assumptions:**
- The workspace and relevant output artifacts are accessible, and the selected validators or acceptance checks can be run.

## Known limits

- Use cases describe behaviour. Ecore holds structure only, so use-case steps
  never become generated code. They can name operations; the operation bodies
  stay hand-written.
- pyecoregen generates classes from the `.ecore` file. It does not generate
  behaviour, validation logic or persistence.
- Reverse-engineered specifications are Draft until a human approves them.

## Commands (verified against installed versions, 2026-11-07 sample run)

- Validate use cases: `python <validate_use_case.py> --strict docs/use_cases/*/UC-*.md`
  (locate the script under the aiup use-case-spec skill; never resolve it from the project root).
- Build Sphinx pages: `python -m sphinx -b html docs/sphinx docs/_build`. Drop `-W` until
  sphinx-needs' deprecation warnings are gone — it fails the build on warnings that are not ours.
- needuml renders only with `sphinxcontrib-plantuml` installed (present since 2026-11-07);
  without it needuml parses and silently renders nothing. Fallback that always works:
  hand-write the .puml and render with `java -jar <plantuml.jar> file.puml`. Java and the
  jar are required either way.
- Load an Ecore model: `ResourceSet().get_resource(URI(path)).load()` — the documented
  `Resource.load()` form is broken in pyecore 0.15.2.
- Generate classes: `pyecoregen -e -o <outdir> <name>.ecore` (verified on 0.5.1; the
  documented command form fails). Re-check `pyecoregen --help` after any version bump.
- EAnnotations do NOT survive codegen: decision citations live in the `.ecore`; the carrier
  into generated code is the GENERATED header pass (script pending). Behavior — invariant
  enforcement — is never generated; it lands in a hand-written mixin.

## Hybrid architecture and functional diagram

One diagram shows both views: architecture (the database tables, in instantiation order)
and functional (the modules, grouped into lanes by stage). It is the design-phase
artifact that sits between the system use cases and the tasks.

- **Lanes:** one lane per stage; the database lane is first, in instantiation order.
- **Nodes:** one box per module or table. Each node names the requirement id it realises
  (REQ-xxx) and any open question it answers (OQ-xxx). A node with no id is listed as
  unspecified, not omitted.
- **Edges:** a directed edge runs from producer to consumer. The arrowhead sits at the
  consumer. Solid = pipeline flow or read; dashed = write to a table. The legend states both.
- **Routing:** no two edges share a segment. Edges that must cross are drawn with a hop,
  never merged. No edge passes through a box.
- **Verification:** render, open the image, and check that every edge has one arrowhead at
  its consumer and no shared segment. The render must come from the current source; drift
  between source and render is a defect.
- **Renderer:** the `diagram` skill owns layout and the verification gate. This section owns
  the content contract.

## Approval scope

- Before implementation, the operator checks that each downstream objective, test input, and expected output/format preserve the submitted upstream intent.
- Unit/component checks and merged-feature environment checks run before UAT; the operator reviews recorded results and bugs, not source code.
- Testers judge user outcomes during UAT. Fix reported bugs and rerun affected checks before release.
- Derived artifacts proceed without per-artifact approval when they preserve the reviewed intent trace and pass their format/content checks.
- Spec gates are advisory: they report unapproved phases but do not block edits.
- **Default is proceed.** Approval is implied unless the operator objects.
- **When a step needs the operator's word**, the agent does not open a file for review. It
  raises one summarized paragraph in requirement style, stating what it will do and why.
  Nothing more is needed. The operator answers "proceed" or objects.
- Source: `~/.harness/rules/approval-scope.md`.


