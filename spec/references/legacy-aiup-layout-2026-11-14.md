Superseded 2026-11-14: the single design folder and parallel business-use-case/entity-model ordering were replaced by the workspace-scoped ordered layout. The trigger was the requirement to keep the project registry at .specs/reqs/requirements.db and separate model and use-case artifacts.

## AI Unified Process: the .specs layout (2026-11-08)

When a project uses the AIUP `.specs` folder (mimicking `.kiro`), the four layers of
this skill map onto three subfolders. The mapping is fixed:

| .specs subfolder | Holds | spec-skill layer |
|---|---|---|
| `.specs/reqs/` | requirement specs (flat observable behavior, EARS, glossary) | Requirements |
| `.specs/design/` | business use cases, entity model, system use cases, functional diagram | Structural |
| `.specs/tasks/` | ecoregen tasks, generated-class work items, task state | Rendered/Catalog |

### Intra-design ordering (hard dependency chain, not parallel)

The design subfolder is NOT a flat parallel bag. Its stages depend on each other:

1. **Business use cases + entity model (DDSE)** — CAN run in parallel with requirements
   (.specs/reqs). Input: the user provides mockups and describes their workflow,
   intended utility, and objective. The entity model is the star/dimensional model:
   classes and their member VARIABLES. Business use cases at this stage stay at
   OVERVIEW level: which actors interact with the system and which system
   capabilities exist, and what STAKEHOLDERS' INTENDED OUTCOME is — NO workflow
   details yet (workflow details live in the system use cases, which come later
   in the chain).
2. **System use cases (DDSE)** — require the entity model to exist first, because each
   system use case assigns CLASS MEMBER METHODS to the entity-model classes. Each
   system UC carries: concrete interaction steps (the process), alternatives
   (else), and error cases (try/except). These are THE MAIN EXECUTABLE SPEC that
   drives CODE, TESTS, and VALIDATION. Ecoregen contracts derive from the
   function/class headers the system use cases name, married with sphinx-needs rst.
   A system use case describes ONE interaction between an external actor and the
   system that leads to a meaningful result — i.e. it describes SYSTEM BEHAVIOUR.
3. **Functional diagram** — requires the system use cases to exist first, because
   UML diagrams are informed by the use cases (which methods on which classes).

Dependency law: `entity model -> system use cases -> functional diagram`.
A functional diagram drawn before its system use cases exist is a defect to
report, not a shortcut.

### Aha loop inside the chain (DDSE)

DDSE: stakeholder intent and system behaviour involve DECISIONS, as a prompt that
clarified/updated REQUIREMENTS based on some input (bug, edge case, intent) that
updates/directs SYSTEM BEHAVIOUR.

Stakeholder intent (business-UC level) and system behaviour (system-UC level)
both involve DECISIONS. When a bug, edge case, or new intent surfaces during
work, the DDSE aha loop governs the flow: the finding becomes a decision record
whose proper expression is a CLARIFICATION OF UPSTREAM REQUIREMENTS — not a
local code patch. The requirement change then re-runs the chain it sits above:
requirements -> business-UC overview -> entity model -> system use cases ->
functional diagram. A decision that patches code while leaving the requirement
stale leaves the requirement lying; that is a defect. Settled decisions live in
`lessons_learned.md` (running record) and `dispositions.md` (context, options,
chosen, rationale, downstream artifacts re-run).

### What counts as a use case (definition, both business and system)

A use case describes **one interaction between an external actor and the system
that leads to a meaningful result**. Both UC kinds carry this definition; they
differ only in which actor and which result:

- Business use case: the actor is the END USER (player, operator); the result is
  a user-meaningful outcome (win a combat, manage a city, research a tech).
- System use case: the actor is another subsystem or calling code; the result is
  a machine-meaningful outcome (a state change, a returned handle, a written
  record) that the concrete interaction steps spell out in
  process / alternative (else) / error (try-except) form.

### Reverse-engineering rule (brownfield)

In a brownfield system, business use cases can be WALKED BACK from the UI:
every screen, dialog, or menu already contains the raw material — an external
actor, a system boundary, and a meaningful result. One screen or dialog maps to
one (or a few) business use cases (combat screen -> combat UCs, city screen ->
city-management UCs). In-game screenshots are legitimate spec evidence. The
system use cases and entity model, by contrast, come from the CODE — trace the
real call flow with code-graph tooling (graphify/pycallgraph) so the member
methods assigned in system UCs are faithful to what ships, not guessed.

### plan-todo mapping

The AIUP layout mirrors the plan-todo skill's three files:

- plan.md (requirements) ~= .specs/reqs/
- critique.md (design critique and entity decisions) ~= .specs/design/
- critique-todo.md (tracked, sequenced tasks) ~= .specs/tasks/

When both exist, they are the same information in two substrates: keep one
canonical (the .specs tree inside the repo, versioned with the code) and let the
.tmp files be the session view. Never fork a body across both.


