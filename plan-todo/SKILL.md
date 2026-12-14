---
name: plan-todo
description: Research and critique a problem, write a sequenced plan with evidence, hand implementation stories to agentic-kanban, and execute them with board-tracked worktrees and review. Use when the user asks for a plan-and-execute workflow with ongoing burndown.
metadata:
  short-description: Research, plan, execute, and track work
---

# Plan and Todo

Turn a problem into an evidence-based plan, then carry it through to completion. Keep the reasoning, approved sequence, issue receipts, and live task state visible in the workspace's `.tmp` folder.

## Use this workflow when

- The user asks to research or critique a problem, propose a fix, and do the work.
- The work spans multiple steps or responses and needs a visible burndown.

For a simple one-step request, act directly unless the user asks for these tracking files. Use [task-breakdown](../task-breakdown/SKILL.md) when the task is already designed and only needs implementation tasks.

## Required reasoning sequence

Keep these steps visible in the work; do not collapse them into a generic plan:

1. **Research the problem.** Inspect the user's artifacts and the surrounding domain. For data problems, examine both datasets and their relationship before proposing a fix. Retrieve evidence that can distinguish competing explanations.
2. **Explain the problem.** Describe what is happening, for whom, and why it matters. Separate observed facts from inferred causes and state the user's intended outcome.
3. **Critique the approach, explanations, and assumptions.** Identify weak premises, missing evidence, tradeoffs, and evidence that would falsify each live explanation.
4. **Analyze the options.** Compare genuinely different approaches. Use the TRIZ utility belt to reshape the problem and Bono's Six Thinking Hats to inspect facts, concerns, risks, benefits, alternatives, and process. Include an option that challenges the obvious answer when one is plausible.
   - **Sample the latent distribution.** List 3–5 distinct candidate responses, each with an estimated probability, sorted most to least likely. Label each probability as a subjective estimate unless a source supports it.
   - **Synthesize.** Combine the surviving candidates into one holistic recommendation. Name which candidate each element comes from, and which candidates were rejected and why.
5. **Suggest a solution.** Choose an approach that addresses every surviving premise and satisfies the user's goal. Explain why it follows from the evidence and why rejected options do not.

Do not turn a weak premise into a requirement. If research changes the problem statement, repeat the affected reasoning steps and update the plan before proceeding.

## System-use-case grounding for action plans

Before writing or critiquing `.tmp/critique-todo.md`, retrieve and apply the
[`system-use-cases`](../system-use-cases/SKILL.md) contract. When the intended
work changes system behavior or sequences system actions, derive the plan from
an approved system use case rather than from an unlinked task summary. Each
todo item carries the `SUC-XXX` ID plus its exact flow step, alternative, rule,
or postcondition, source location, expected observable result, and predecessor
IDs. Flag missing or draft intent as a blocking gap; do not fill it with an
assumption. For work that does not change or sequence system behavior, state
why a system use case does not apply and retain the cited source for the task.

Treat the approved use-case revision as the shared intent snapshot. Assign
unique todo IDs and explicit dependencies before parallel work starts; keep one
writer for shared plan/burndown state and reconcile updates by todo ID. Workers
report evidence against their assigned IDs instead of racing to rewrite shared
status. A change to a source use case invalidates only the dependent todo items;
pause those items, revise the plan with provenance, and leave independent work
available. Do not import or claim a plan whose required source steps, outcomes,
or ordering are unresolved.

## Track the work

Use the current workspace's `.tmp` directory and preserve existing material:

- `plan.md` — the high-level objective, dependency order, acceptance conditions, and chosen approach, plus the sampled candidate set and its synthesis. Create it when absent. After execution starts, treat the approved sequence as read-only; if evidence requires a change, record the reason in `critique.md` and revise the plan before continuing.
- `critique.md` — append dated evidence receipts: issue, observation/source, effect on the hypothesis or plan, and disposition. Record each rejected candidate with its kill condition. Preserve earlier entries.
- `critique-todo.md` — actionable items derived from the plan and receipts. Each item moves through `OPEN` → `DOING` → `DONE`; update the existing item instead of creating duplicates.

If a file already exists, read it before editing. Keep unrelated work intact. Do not claim completion from a written plan or a diagnosis alone; execute the authorized items and verify their acceptance conditions.

## Agentic-kanban handoff

Use the `agentic-kanban` MCP for multi-step implementation work when it is available. The handoff is a one-time import from the workspace `.tmp/plan.md`; it does not replace the research and evidence files.

1. Write implementation work in the board's plan format: `## Layer <n> - parallel|sequential`, followed by unique `- [OPEN] T<n> <title>` story rows. Each story has `_Files:_` and one concrete `_Verify:_` check. Put requirement IDs, decision IDs, and design artifact paths in the story body so provenance survives import. Layers encode dependencies: each layer depends on the preceding layer, and tasks in a sequential layer depend on the prior task in that layer.
2. Import the plan once with `import_plan(project_root, session, plan_path, feature_title)`. Use a stable, unique feature title. Record the returned `feature_id` in the evidence receipt. The importer rejects a duplicate feature title; do not retry a duplicate import. On resume, use the recorded `feature_id` with `list_stories`.
3. After import, the Kanban board owns implementation story status, dependencies, review feedback, and worktree lifecycle. Confirm the main checkout is clean before claiming; the server refuses worktree creation from a dirty checkout. Use `claim_story` only for ready stories and work in the returned worktree. A different session reviews the packet and uses `reject_story` or `accept_story`; the assignee fixes rejected work and resubmits it with `submit_story`.
4. Keep `critique.md` for evidence and decisions. Keep `critique-todo.md` for planning and handoff actions only; after import, do not mirror implementation story status there. Report implementation burndown from `list_stories`.
5. If new evidence changes the design, return to the affected specification stage and add a follow-up board story. Do not re-import or overwrite a board-owned plan. Record why the plan changed in `critique.md`.

The available MCP manages stories and review findings, not standalone issue records. Review findings can be resolved through rejection, changes, resubmission, and acceptance. A separate blocker should be represented as a dependency or a follow-up story; do not claim generic issue CRUD. In particular, an imported `[BLOCKED]` row is stored as a todo story with a note and may still be claimable, so do not use that tag to enforce a live execution block.

If `agentic-kanban` is unavailable, retain the existing `.tmp` workflow and state that the board handoff did not occur.

## Report progress

At every response during multi-wave execution, report both the current wave and the overall task burndown in `done/remaining/total` form. Use one compact line, for example: `Wave 3/7 — wave d/r/t: 1/0/1; overall d/r/t: 4/3/7.` The arithmetic must satisfy `done + remaining = total` at both scopes. Count a task as done only after its verification passes; count open, doing, paused, and blocked tasks as remaining. Keep counts synchronized with `critique-todo.md` and the plan; if the wave or total changes, update the tracking artifacts before reporting the new denominator.

At each response during execution, also give the current blocker if any and the next action. Close the work only when the planned acceptance conditions are verified or a real external blocker is documented.

## Plan waves

When the burndown has more than one item, group them into waves before executing:

1. **Group by file ownership.** Items whose edits touch disjoint files form one parallel wave. Items that share a source file run in a sequential wave, one at a time.
2. **Separate writing from mutating.** Writing new tests is parallel-safe when the files are disjoint. Mutation checks edit the shared source tree and run sequentially, restoring after each mutant.
3. **Put decision gates in their own wave.** An item that needs an operator decision starts a gate wave. Nothing in the gate wave starts until the decision is recorded as made in the todo.
4. **State the pass count before starting.** plan.md records how many waves remain and the expected pass per wave, so progress is measured against a fixed count.
5. **A wave is DONE only when every item has its verify check run on the real tree and its evidence appended to critique.md.** Report the wave's burndown (done, open, blocked) at the end of each wave.
