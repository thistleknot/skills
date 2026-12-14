---
name: stacked-mr
description: Create, review, or update a series of dependent pull or merge requests; make each request's incremental user-visible feature delta explicit.
---

# Stacked MR

Use this skill when multiple pull or merge requests build on a shared branch or on one another, or when changing the scope of an existing request in that stack.

## Workflow

1. Identify the target branch, each request's head and base, and the predecessor it depends on. Inspect the actual diffs and current request descriptions before editing.
2. For every request, state its **before** and **after** in feature terms:
   - **Before:** what a user or downstream developer can do at this request's base.
   - **After:** what becomes possible or changes when this request is applied.
   - **Delta:** the one user-visible or developer-visible capability this request adds.
3. Describe only the incremental delta of that request. If it is based on a predecessor, name the predecessor's capability as part of the before state; do not describe the whole stack as if this request delivered it all.
4. Keep implementation details, test evidence, and limitations in separate sections from the feature delta. Link each claim to changed behavior and its validation.
5. When behavior or scope changes, update the existing request that owns it and its stack description; avoid opening a duplicate request. Recheck dependent requests' bases and descriptions after changing a predecessor.
6. Before publishing, compare the request's stated before/after with its diff. Remove claims that the diff does not deliver and add any user-visible changes the diff does deliver.
7. As soon as a request in the stack passes local build and verification, follow `C:\Users\user\.skills\issue-tracker\SKILL.md` immediately: push the verified branch (`--force-with-lease`), mark it `OPEN` if its base is already merged (or keep it `Draft` if stacked on an unmerged predecessor), and update the issue tracker with its verified SHA and status rather than waiting for the rest of the stack.

## Feature-delta format

```text
Before: [observable behavior at the request's base]
After:  [observable behavior with this request applied]
Delta:  [single capability this request contributes to the stack]
Depends on: [predecessor request, or target branch]
```

Use plain outcome language, such as "A player can start Auto-Explore for the selected army with the remappable command." Avoid presenting a list of touched files or internal functions as the feature itself.
