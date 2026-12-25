---
name: release-triage
description: >
  Audit untagged commit history via git log and commit-to-commit diffs to establish
  semantic release boundaries, retroactively tag historical releases, update
  CHANGELOG.md, README.md version banners/asset counts, and in-game scenario
  version strings, repackage distribution archives, and publish GitHub releases.
  Use when README or in-game version strings lag behind commit history or when
  asked to triage release boundaries and cut/update a release.
---

# Release Triage & Synchronization

Keep repository tags, `CHANGELOG.md`, `README.md`, in-game version strings, packaged distribution archives, and GitHub Releases synchronized with actual shipped commits.

## Steps

1. **Inventory Current Release State (`[observed]`):**
   - Inspect existing tags (`git tag -l --sort=-v:refname`), GitHub releases (`gh release list`), and commit history since the latest tag (`git log --oneline <last-tag>..HEAD`).
   - Grep for stale version strings across `README.md`, `CHANGELOG.md`, `QUICKSTART.md`, and in-game metadata (e.g., `packlist.txt`, `scen0000/scenario.txt`, `scen_str.txt`).
2. **Discover Semantic Release Boundaries via Diffs:**
   - Group commits since `<last-tag>` into coherent player-visible milestones by inspecting commit messages and key diffs (`git diff --stat <shaA>..<shaB>`).
   - Assign SemVer bumps:
     - **Patch (`x.y.Z`):** bug fixes, SLIC lint fixes, art halo/pixel repairs.
     - **Minor (`x.Y.0`):** new gameplay loops, art/tileset waves, vessel/unit expansions, new docs/guides.
     - **Major (`X.0.0`):** save-breaking or foundational mechanics overhauls (e.g., new win conditions, major SLIC architecture shifts).
   - Tag each historical boundary commit (`git tag <vX.Y.Z> <sha>`) without rewriting history.
3. **Update `CHANGELOG.md` (Keep a Changelog format):**
   - Prepend concise, player-facing sections for every newly identified boundary from newest to oldest above the previous recorded release.
   - Group changes by observable player impact (Added, Changed, Fixed, Art/UI) — skip byte-level regeneration noise.
4. **Update `README.md` & In-Game Version Surfaces:**
   - Update the top version banner, Key Features bullets, and any live asset/dimension count tables (re-running generators like `tools/dimension_sheets.py` first so numbers are `[observed]`, never estimated).
   - Update in-game version strings (e.g., `packlist.txt` line 2 description and `scen0000/scenario.txt` line 2 description), preserving exact file line counts, pure ASCII, original line endings (`packlist.txt` CRLF), and NEVER altering `scen0000/scenario.txt` line 1 (CTP2 stores line 1 as the exact scenario lookup key inside saved games).
5. **Verify, Package & Publish:**
   - Run project static gates (e.g., `tools/ctpedit.py sync-check`, `excel-sync`) and rebuild distribution artifacts (`mom.zip`).
   - Commit the release sync, push branch + tags (`git push origin <branch> --tags`), and create/update the latest GitHub Release (`gh release create <vX.Y.Z> <archive> --title "..." --notes "..."`).
   - Verify the live GitHub README and release page reflect the new version and assets.
