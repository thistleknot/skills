# Full design deliverables

The default output is a linked artifact chain. Current disposition and navigation
belong at the top of `.specs/README.md`. Maintain `.specs/deliverables.json` with
`schema_version: 1` and an `artifacts` array. Each artifact has `id`, `kind`,
project-relative `path`, `sha256`, and `upstream` (IDs of earlier artifacts).
IDs and paths are unique. Required kinds and their content:

| Kind | Content |
|---|---|
| requirements | Observable requirements, acceptance, NFRs, constraints |
| user_stories | Role, goal, benefit, acceptance and requirement links |
| business_use_cases | Actor-valued outcome, alternatives, minimum guarantees |
| entity_model | Attributes, precision, validation, identity, relationships |
| system_use_cases | Actor-system steps, errors, operation ownership |
| uml_source | Editable use-case, class, sequence, state/functional views as applicable |
| uml_render | Renderer output from indexed source, visually inspected |
| decisions | Consequential choices and evidence |
| ecore | Loadable structure and type/cardinality decisions |
| generated_classes | Actual generator output and provenance |
| tasks | Stories linked to requirements, files, verification |
| traceability | Requirement → story → use case step → file ontology references for inputs (including named constants), processes, and outputs → test. Link the file ontology in the project registry. |
| validation | Intent-to-objective matrix (phase, source IDs, objective, inputs, expected output and format, observed output, evidence, bug/disposition), executed commands, outcomes, unresolved limitations |

A requirements catalog containing stories uses one entry of kind `requirements`
with `covers: ["user_stories"]`; do not duplicate it. Other kinds need actual
files. A registry is only an index. If project MCP tools are absent, use files
and report registry synchronization unavailable; never write the global DB.

Derive requirements/stories → business use cases → entity model + file ontology → system use
cases → UML → Ecore → generated structure → implementation/tasks and validation.
Record decisions at their owning stage. Resolve conflicts before advancing.

Label brownfield recovery with its real date and evidence; do not pretend
recovered design preceded implementation. Cite static plus executed/historical
evidence. Human acceptance is distinct from agent validation.

Generated structure does not implement behavior or immutable DTO semantics.
State which generated classes the app consumes and where handwritten logic
lives. Regeneration must not overwrite behavior or leave an unused parallel
implementation. Repair the owning design before changing behavior.

Run the manifest verifier, specialist validators, Ecore loader, actual generator
and generated import checks, then affected behavior and GUI/executable checks.
The manifest verifier checks inventory/integrity, not semantic completeness;
the validation evidence must substantiate the latter.
