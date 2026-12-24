---
name: stacked-mr
description: Create, review, or update a series of dependent pull or merge requests; make each request's incremental user-visible feature delta explicit.
---

# Stacked MR

Use this skill when multiple pull or merge requests build on a shared branch or on one another, or when changing the scope of an existing request in that stack.

## Workflow

1. Identify the target branch receiving the MR (`dev`, `test`, or the stack's base), each request's head and base, and the predecessor it depends on. Inspect the actual diffs and current request descriptions before editing.
2. Anchor the MR (and the aggregate state of its commits as a feature) against the target branch using **functional diagram changes** and **system use case delta** before judging downstream code:
   - **Functional diagram delta:** Record the delta in **entity model** and **file topology** between the aggregate state of the commits (as a feature) and the target branch receiving the MR (`dev` or `test`).
   - **System use case delta:** Evaluate the system use case delta between the prior state and the current state (inferring a system use case from the prior state if none is explicitly documented). Compare the code delta against whether it achieves **just that** delta, rather than evaluating downstream code in isolation.
   - **Scope discipline:** Keep changes focused on a single diff set anchored within that entity/topology and use-case space for the intended feature objective; do not iterate on downstream artifacts merely to satisfy an imaging or test objective outside that delta.
3. For every request, state its **before** and **after** in feature terms:
   - **Before:** what a user or downstream developer can do at this request's base.
   - **After:** what becomes possible or changes when this request is applied.
   - **Delta:** the one user-visible or developer-visible capability this request adds.
4. Describe only the incremental delta of that request. If it is based on a predecessor, name the predecessor's capability as part of the before state; do not describe the whole stack as if this request delivered it all.
5. Keep implementation details, test evidence, and limitations in separate sections from the feature delta. Link each claim to changed behavior and its validation.
6. When behavior or scope changes, update the existing request that owns it and its stack description; avoid opening a duplicate request. Recheck dependent requests' bases and descriptions after changing a predecessor.
7. Before publishing, compare the request's stated before/after and system use case delta with its diff. Remove claims or edits that the diff does not deliver (or that exceed the intended feature delta) and add any user-visible changes the diff does deliver.
8. As soon as a request in the stack passes local build and verification, follow `C:\Users\user\.skills\issue-tracker\SKILL.md` immediately: push the verified branch (`--force-with-lease`), mark it `OPEN` if its base is already merged (or keep it `Draft` if stacked on an unmerged predecessor), and update the issue tracker with its verified SHA and status rather than waiting for the rest of the stack.

## Feature-delta format

```text
Before: [observable behavior at the request's base]
After:  [observable behavior with this request applied]
Delta:  [single capability this request contributes to the stack]
Functional diagram delta: [entity model and file topology changes vs. target branch (dev/test)]
System use case delta:    [prior -> current system use case delta (inferred from prior state if missing)]
Depends on: [predecessor request, or target branch]
```

Use plain outcome language, such as "A player can start Auto-Explore for the selected army with the remappable command." Avoid presenting a list of touched files or internal functions as the feature itself.
