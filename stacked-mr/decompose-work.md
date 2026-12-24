# Reviewable Work Decomposition

## Purpose

Translate a large body of planned or completed work into self-contained review
units that a team can understand, test, merge, and deliver independently where
the contracts permit.

This is a review-decomposition problem, not merely a function-call ordering
problem. Runtime execution order, implementation order, merge order, and
deployment order may differ.

## Design-time dependency typing

Type dependencies while the design is being updated, not later as an MR-only
exercise. As requirements, entities, and system-use-case preconditions and
handoffs become explicit, update the incumbent design dependency register.
For each edge, record its stable IDs, prerequisite and consumer, consumed
contract or state, rationale, provenance, compatibility range, evidence class,
and discriminating acceptance check.

Keep runtime sequence, implementation prerequisite, merge prerequisite, and
deployment or activation constraint as distinct edge types. Revisit affected
edges when design changes make a contract or handoff clearer. The reviewed
design register is the input to delivery decomposition; it does not by itself
prove that implementation or MR topology matches the design.

## Define the review units

For each candidate unit, identify:

- the capability or contract it provides;
- the requirement, feature, or defect it owns;
- the files, symbols, configuration, state, and tests it changes;
- the predecessor state it consumes;
- the downstream consumer that must remain usable;
- the smallest acceptance check that proves the unit is self-contained.

A unit is reviewable when its purpose, boundary, prerequisite state, behavior,
and evidence can be explained without requiring the reviewer to reconstruct
unrelated work.

Keep implementation, tests, configuration, documentation, and diagrams with
the unit that owns their behavior. Keep a shared component together when
splitting it would require an unverified intermediate state. Create a smaller
common prerequisite when multiple consumers genuinely require the same
contract.

Anchor the aggregate feature commits against the receiving target branch (`dev`
or `test`) via the **functional diagram delta** (entity model and file topology)
and the **system use case delta** (prior state to current state, inferred from
prior state if missing). Verify that the code delta achieves just that use-case
delta so work stays in a single focused diff set rather than churning on
downstream artifacts to satisfy an imaging or test objective.

## Classify dependencies

Use only dependencies supported by evidence:

- **Independent sibling:** both units work from the same predecessor and do
  not consume each other's changed contract.
- **Stacked prerequisite:** the later unit consumes an interface, configuration,
  persisted state, behavior, or required version introduced by the earlier one.
- **Common prerequisite:** several units depend on one independently reviewable
  contract; land that minimum contract first, then keep the consumers separate.
- **Convergence:** one unit requires multiple independently developed parents;
  assemble and test the combined state before promoting the child.
- **Compatibility bridge:** old and new representations or consumers coexist
  while the transition is completed.

Shared filenames, historical commit order, and clean Git merges are signals to
inspect, not proof of a dependency.

## Build the dependency evidence

Record atomic premises for every proposed edge:

- `[observed]` unit -> reads/writes -> interface, field, table, configuration,
  or persisted state;
- `[observed]` predecessor -> provides -> consumed contract;
- `[observed]` test -> proves -> compatibility or downstream usability;
- `[inferred]` unit -> requires -> predecessor, pending the discriminating
  check;
- `[unknown]` compatibility or ownership claim whose evidence is missing.

For each unit, record its expected input state, output contract, compatibility
range, and required tests. Test the earliest unresolved prerequisite before
trusting downstream results.

## Order and preserve work

1. Pin the baseline and final intended state.
2. Map capabilities and ownership before choosing MR count.
3. Separate independent siblings from real prerequisites.
4. Preserve executable assertions with the behavior they test.
5. Construct each unit on its actual predecessor state.
6. Validate every transition and downstream handoff.
7. Assemble convergence points from the exact parent units.
8. Retire compatibility code only after all consumers have migrated and the
   aggregate proves the new path.

When the dependency graph is acyclic, a topological order gives a
prerequisite-respecting delivery sequence. A cycle requires a compatibility
bridge, a coordinated change, or a re-drawn boundary; do not hide the cycle by
inventing a linear stack.

## Compatibility transitions

Use expand-migrate-contract when a state or interface must change across
review units:

- **Expand:** introduce the new representation or adapter while retaining the
  old contract;
- **Migrate:** move consumers and data, proving both sides of the handoff;
- **Contract:** remove the old representation only after no required consumer
  depends on it.

Schema and persisted-state changes are one instance of this broader transition
pattern. The same reasoning applies to APIs, configuration, file formats,
queues, event payloads, and function contracts.

## Unit disposition

| Unit | Owns | Requires | Consumes | Compatibility evidence | Disposition |
|---|---|---|---|---|---|
| Unit name | Capability or contract | Proven predecessor or `none` | Inputs and state | Test or open assumption | Ready / blocked / independent |

Do not declare a unit ready because its code is merged. It is ready when its
predecessor, owned behavior, downstream contract, and scoped evidence are
explicit and passing.

## Ownership boundaries

This reference defines decomposition and dependency reasoning. The calling
skill owns its operational surface:

- `split-branch-into-mr-stack` owns branch cutting, hunk mapping, restacking,
  and MR construction;
- `stacked-mr-issue-tracker` owns issue status, pins, review trees, and
  aggregate evidence;
- `sw-design` owns requirements, entities, system use cases, and design
  authority;
- `plan-todo` and the shared workflow own execution burndowns and delivery
  timing.

## CURRENT: intermediate capability preservation

Every intermediate MR state MUST preserve its named core capability. Use fixtures
and test-only translations pinned to the predecessor or successor state to test
each transition without weakening behavior assertions. Fixtures make represented
states testable; they do not provide runtime compatibility. When old and new
consumers must both continue working, require a real implementation bridge and
test both paths. Remove transitional fixtures only when the corresponding state
is no longer supported.

## Parallel Change (Expand and Contract)

**Parallel Change**, also called **Expand and Contract**, is a refactoring
pattern popularized by Martin Fowler for introducing backward-incompatible
changes without breaking dependents. It separates the transition into
compatibility-preserving steps:

- **Expand:** add the new contract while retaining the old contract and keep
  existing consumers working;
- **Migrate:** move consumers, data, and tests to the new contract while both
  representations remain supported;
- **Contract:** remove the old contract only after all required consumers have
  migrated and the preserved capability is verified.

For stacked MRs, each intermediate tip is an expand, migrate, or contract
state that must preserve the named core capability. Fixtures and test-only
translations verify each represented state; they do not create runtime
compatibility. A real adapter, dual-read/dual-write path, or equivalent bridge
is required when old and new consumers must coexist.

This pattern reduces compatibility risk; it does not guarantee conflict-free
Git merges. Merge conflicts still depend on the actual changed files and hunks.
See Martin Fowler, [Parallel Change](https://martinfowler.com/bliki/ParallelChange.html).