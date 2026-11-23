# Superseded AIUP layout and ordering

Superseded 2026-11-14. The operator requested a project-local requirements
registry and dedicated model/use-case folders populated in dependency order.
That evidence rejected the former parallel business-use-case/entity-model
stage and the single `.specs/design/` folder. The current contract is in the
`sw-design` skill and the `specs` orchestration skill.

## Retained DDSE rules

- Business use cases describe stakeholder goals and user-valued outcomes;
  system use cases describe machine-level interactions.
- System use cases follow the entity model because they assign member methods
  to modeled entities.
- Functional diagrams follow system use cases because their flows come from
  those interactions.
- When new intent or a bug changes system behavior, clarify the upstream
  requirement and regenerate dependent artifacts in order; do not patch code
  while leaving the specification stale.
- In brownfield work, derive business goals from user-facing surfaces and
  derive entity structure and system interactions from source evidence.

## Superseded path and order

The former layout placed all design artifacts under `.specs/design/` and
allowed business use cases and the entity model to run in parallel with
requirements. The current layout separates:

```text
.specs/reqs/requirements.db
.specs/use_cases/business_use_cases/
.specs/model/entity_model/
.specs/use_cases/system_use_cases/
.specs/model/diagrams/
.specs/tasks/
```

The current dependency order is requirements, business use cases, entity
model, system use cases, functional diagrams, then implementation tasks.
