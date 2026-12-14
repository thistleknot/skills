---
name: issue-tracker
description: Immediately push verified worktree branches, mark standalone PRs ready (OPEN), and update the upstream issue tracker (#471) as soon as a branch is confirmed locally — never batch or defer resolved PRs to a later wave.
---

# Issue Tracker Sync (Per-PR Immediate Promotion)

## Subagent -> Orchestrator Completion Emit

Each worktree subagent/worker **emits a structured completion status** to the orchestrator as soon as its pair-build and local verification pass:

```text
PR: #<number> (<branch> @ <short-sha>)
Worktree: <path>
Depends-On: master | #<predecessor>
Pair-Build: Debug-SDL <sha256> (<timestamp>), Final-SDL <sha256> (<timestamp>)
Verification: <command / SLIC probe / observed pass result>
Disposition: READY_FOR_OPEN | READY_STAY_DRAFT
```

## Orchestrator Immediate Actions on Emit

When the orchestrator receives a completion emit (do not batch or wait for a later wave):

1. **Push the verified branch** to the PR's remote (`git push --force-with-lease <remote> <branch>`).
   - Never push unverified or failing branches.
   - Verify the remote head matches the local verified SHA.
2. **Mark standalone PRs ready (`OPEN`):**
   - Run `gh pr ready <number> --repo civctp2/civctp2` for standalone PRs (`master`-based).
   - For **stacked PRs/MRs** (see `C:\Users\user\.skills\stacked-mr\SKILL.md`): keep dependent PRs in **Draft** until their predecessor merges, push the rebased branch (`--force-with-lease`) as soon as it passes local verification, recheck/rebase dependents whenever a predecessor moves, and note the stack dependency and verified SHA in the PR/tracker.
3. **Update the upstream issue tracker (`#471`):**
   - Update the `## PR Status Table` row for the PR: new `Status` (`**OPEN**` or `**DRAFT**`), updated `Branch @ Head` short SHA, and concise verification note.
   - Append or update the PR's evidence section with the exact verified SHA, pair-build `Debug-SDL`/`Final-SDL` SHA-256s, and observed test output.
4. **Update local plan-todo ledgers** (`.tmp/critique-todo.md`, `.tmp/critique.md`, and `.tmp/plan.md`) in the same turn so remaining work and remote state never drift.
