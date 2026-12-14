---
name: system-use-case-semantic-triplets
description: Derive and review system use cases from approved requirements and an existing entity model using traceable subject-predicate-object triplets. Use at the system-use-case stage of sw-design; it complements the use-case-spec format and does not replace requirements or entity modeling.
metadata:
  category: methodology
  complexity: intermediate
---

# System use cases from semantic triplets

Use this skill when drafting or reviewing a **system use case** after the project has produced its requirements, business use cases, and entity model. The triplets are a derivation and traceability aid; the use-case specification remains the user-readable behavioral artifact.

## Inputs and order

1. Read the approved project requirements and relevant business use case.
2. Read the current entity model, including attribute validation rules, relationship cardinalities, and constraints.
3. Read the use-case diagram and glossary for the assigned system use case.
4. Read the file ontology and follow `system-use-cases` for step annotations. Follow `use-case-spec` for IDs, naming, clarification, structure, and validation.

The governing order is `requirements -> business use cases -> entity model + file ontology -> system use cases`. If an upstream artifact is missing or contradicts another source, report the gap and route it to the owning stage; do not repair it by inventing entities, attributes, relationships, rules, or user intent inside the system use case.

## Build the triplet trace

Represent a semantic triplet as `(subject, predicate, object)`. Use terms from the requirements, glossary, and entity model. Label each triplet as an **event**, **state**, or **condition** so an action is not confused with a persisted fact.

| Kind | Meaning | Example |
|---|---|---|
| Event | Actor or system performs an action on a domain subject | `System | validates | User.status` |
| State | Entity has a relationship or value | `Task | assigned_to | User` |
| Condition | A fact gates a step or branch | `User | status | Active` |

For each numbered main-flow step and meaningful alternative:

- Link the step to its source requirement IDs and the entity-model entities, attributes, relationships, or constraints it uses.
- Record the event or condition triplet that explains the step, then record relevant pre-state and post-state triplets.
- For a state-changing step, identify the entity whose state changes and express the resulting relationship or value using modeled terms.
- For a validation, show the checked fact and the success and failure branches; do not treat a UI filter as proof that the system-side condition holds.
- Preserve order, actor, trigger, and branch outcome in the use-case flow. Triplets do not encode sequence or control flow by themselves.
- Keep polarity explicit. A negative condition belongs in the condition/alternative wording; do not emit its positive counterpart, and do not interpret a missing triplet as false.
- If a condition can change between checking and writing, specify the authoritative check at the state-changing step or record the missing transactional rule as an open question; do not rely on stale earlier state.

Example derivation:

```text
Requirement: only active users can receive task assignments
Entity model: USER.status; TASK.assigned_to -> USER
Event:     System | validates | USER.status
Condition: USER | status | Active
State:     TASK | assigned_to | USER
Alternative condition: USER | status | Inactive -> assignment is rejected
```

The example shows trace shape only. The actual project artifacts decide names, states, cardinality, and permitted outcomes.

## Write the system use case

- Convert the ordered event and condition trace into numbered actor/system steps that satisfy `use-case-spec`; write observable behavior, not class names, functions, SQL, APIs, or UI widget details.
- Ensure every success postcondition is supported by a post-state triplet and every handled failure has a corresponding alternative flow and failure guarantee.
- Keep business rules traceable to their source requirement or entity constraint; distinguish sourced facts from derived assumptions.
- Copy the pre-planned input, process, and output references beside each project-owned step using the annotation format from `system-use-cases`. Include the named constants that supply conditions for the step or branch. Route missing mappings to the file ontology owner.
- Do not add a new section to the use-case file when the project format or validator does not allow it. Keep the triplet trace as a drafting/review aid, or place it in an existing project traceability artifact when that artifact requires durable mappings.
- Validate the resulting use-case document with the `use-case-spec` validator and report uncovered steps, unmapped terms, assumptions, and open questions.

## Completion check

- Every step and branch traces to an upstream requirement or is explicitly labeled as a derived assumption/open question.
- Every referenced entity term exists in the entity model or glossary.
- State changes match modeled relationships, attributes, allowed values, and constraints.
- Actor actions, system checks, state facts, and branch conditions remain distinct.
- Use-case order and alternative-flow structure remain intact after triplet derivation.
- The use-case validator passes; triplet coverage does not substitute for format validation or semantic review.
