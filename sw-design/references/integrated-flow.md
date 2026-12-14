# Integrated design flow — current

CURRENT — 2026-11-15. The full deliverables contract is
[completion-contract.md](completion-contract.md). It supersedes the conflicting
2026-11-07 ordering and entity-model placement, preserved in
[history/integrated-flow-2026-11-07.md](history/integrated-flow-2026-11-07.md).
The demonstrated failure was an app declared complete with no entity model,
use cases, UML, Ecore, or generated structure despite a full sw-design request.

## Order and ownership

1. Classify the request and inspect current evidence; retain the user's selected scope.
2. Write requirements and user stories with stable IDs and testable acceptance.
3. Derive business goals, then plan the entity model and file ontology together. Use the ontology's input, process, and output references to annotate system interactions and errors, then backfill requirement implementation references.
4. Derive UML sources and rendered views; inspect the rendered outputs.
5. Map structure to Ecore and record type, identity and cardinality decisions.
6. Run pyecoregen; stamp source hash and decision IDs; import the generated package.
7. Verify that each planned reference resolves to the intended schema, constant, generated definition, or handwritten behavior.
8. Implement the approved contracts; validate real application outputs and rebuild derived deliverables.
9. Complete traceability and the physical artifact manifest; run the verifier.

High owns all design stages before coding. Medium sequences work and gates.
Low implements those contracts. A lower role discovering missing design returns
the problem to the design owner. Do not label direct work as a model-profile run.

## Brownfield recovery

Read the code before deriving missing artifacts. Use the smallest sufficient
static index, then graphify/pyreverse/call flow if relationships span enough
files to justify them. Pair static evidence with executed or historical
evidence. Mark recovery as Draft and date it; do not invent prior approvals.

## Decisions and traceability

Keep ADR/CDR/EDR/IDR/MDD records where the decision originates, with requirements,
constraints, rationale, rejected options where evidence exists, and verification.
Index project artifacts in the selected project's `.specs` tree. Global Specs
records are historical input only. Missing project MCP tools do not authorize
global writes or a fabricated synchronization claim.

## Generation and completion

Ecore models structure. Generator operation stubs are not implemented behavior.
Keep generated classes separate from handwritten behavior and test the runtime
integration. Never publish unused generated output as proof the app is derived.
Regeneration must reproduce byte-identical generated sources after the documented
provenance pass. Rebuild packages after input changes and validate the built app.
The older article's deferred tool installs, CI ideas, and source taxonomy are
historical context, not prerequisites or completed work for the current project.
