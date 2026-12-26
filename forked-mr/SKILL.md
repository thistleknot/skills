---
name: forked-mr
description: >
  Upstream or backport a minimal feature slice from a sibling or downstream
  fork onto upstream master via a second git remote: verify license and
  CONTRIBUTING.md terms, scope the slice cleanly with commit separation and
  Co-authored-by attribution, split incidental build/lint fixes into their own
  PR, verify locally and push to your own fork, open a Draft PR upstream first,
  and coordinate courteously with the original fork author.
status: active
last_validated: 2026-12-25
supersedes: []
validation_method: session
---

# Forked MR — Upstreaming a Feature Slice from a Sibling Fork

## Context

When another developer's fork implements a capability you want to consume and
offer upstream, you usually do **not** want to fork their fork (GitHub rejects
a second fork inside the same fork network anyway) or merge their entire
diverged branch. Instead, pull their repo as a second git remote, port only the
minimal feature slice onto a clean `<upstream>/master` worktree, push it to your
own fork (so your local aggregate can consume it immediately), open a **Draft
PR** upstream with full attribution, and notify the original author before
marking it Ready.

## Contract / Workflow

1. **Check Fork Network, License, and `CONTRIBUTING.md` First**
   - Verify whether both forks share the same upstream root repo on GitHub; if
     so, add the sibling fork as a second git remote instead of creating another
     fork:
     ```bash
     git remote add <donor> https://github.com/<owner>/<repo>.git
     git fetch <donor>
     ```
   - Read the donor fork's `LICENSE` and `CONTRIBUTING.md` before porting code.
     Record any explicit credit wording, attribution links, or upstreaming
     guidance they ask for.

2. **Branch Cleanly from `<upstream>/master` and Scope the Minimal Slice**
   - Create an isolated worktree branched directly from `<upstream>/master`
     (never from your personal aggregate or integration branch).
   - Anchor the slice to its **functional-diagram delta** (entity model and
     file topology vs. `<upstream>/master`) and **system use case delta**
     (before -> after user-visible capability).
   - Strip unrelated subsystems, autotests, UI overhauls, or toolchain shifts
     that sit outside that single feature delta. Compose cleanly with newer
     upstream features rather than reverting upstream commits.

3. **Separate Commits and Preserve Full Attribution**
   - **Commit 1 (ported core):** Include a `Co-authored-by: <Name> <email>`
     trailer for the original author plus the exact credit line/URL requested in
     their `CONTRIBUTING.md` (and retain original project/upstream credits).
   - **Commit 2+ (your additions):** Keep any extensions you added (e.g., path
     lookup hooks, scenario integration) in separate commit(s) so reviewers can
     distinguish ported code from new code.
   - **Split unrelated fixes out:** If compilation hits a pre-existing upstream
     build, compiler, or lint bug, move that fix into its own tiny branch and
     PR rather than bundling it into the feature PR.

4. **Verify Locally and Push to Your Own Fork**
   - Run the repository's required build and regression checks (e.g., full
     Debug/Release pair-build with zero errors, default-off safety check when
     applicable, and confirming changed-file scope stays strictly inside
     expected directories).
   - Push the clean topic branch to your own fork (`git push <your-fork> <branch>`).
     You can now merge or consume that exact branch in your own aggregate/dev
     build while upstream review proceeds.

5. **Open a Draft PR Upstream First, Then Coordinate with the Author**
   - Open the PR against `<upstream>/master` as a **Draft** first, showing you
     did the rebase, conflict resolution, and build verification without
     merging behind anyone's back.
   - In the PR description, include:
     - plain `Before / After / Delta` outcome language,
     - exact credit link + attribution to the donor fork and upstream project,
     - concise build/test verification receipts, and
     - explicit note of any split-out follow-up PRs.
   - Send a short, friendly note to the original author (ping `@<author>` on the
     Draft PR or leave a polite note on their repo) stating what slice you
     ported, that full `Co-authored-by` credit is preserved, and asking whether
     they are comfortable with you driving it through review or prefer to take
     over / co-maintain it.
   - Move from **Draft** to **OPEN / Ready** only after author acknowledgment
     (or when repository policy explicitly permits independent upstreaming).

## Dead Ends

- **Trying to fork a sibling fork on GitHub:** GitHub refuses to let one
  account hold two forks in the same fork network. Use a second `git remote` on
  your existing fork clone instead.
- **Merging your own aggregate branch or importing from your private fork:**
  Drags unrelated local hooks, WIP commits, and divergence into the upstream PR
  and forces reviewers to untangle your stack from the donor's feature.
- **Bundling pre-existing upstream build fixes into the feature PR:** Expands
  diff scope and slows review of the feature itself; split the fix into a
  separate minimal PR.
- **Marking the PR Ready before contacting the author:** Even when the license
  permits reuse, opening as Draft and pinging first respects contributor
  ownership and invites feedback on edge cases you did not port.

## Applicability Envelope

**Works well when:**
- A sibling or downstream fork has a cohesive, licensable feature slice that
  has diverged from upstream `master`.
- You want both a clean upstream PR and an immediate branch your own aggregate
  build can consume.

**Fails or degrades when:**
- The donor fork uses an incompatible license, lacks permission to redistribute
  specific assets, or explicitly forbids upstreaming without prior approval.
- The feature is deeply entangled with a breaking architecture rewrite (e.g.,
  mandatory 64-bit/build-system migration) that cannot be isolated cleanly.

**Environment assumptions:**
- Git CLI access to both `<upstream>` and `<donor>` remotes, plus `<your-fork>`.
- Local build/verification toolchain capable of validating the ported slice
  against `<upstream>/master`.

## See Also

[[stacked-mr]]  [[issue-tracker]]  [[git-workflow]]
