---
name: chrome-cleanup
description: >
  Inventories open Google Chrome tabs on Windows from live SNSS session files, separates them into
  concepts and proposed categories, and—after the user maps categories to target files—deduplicates
  and prepends them into `~\Documents\wiki\` notes. Use when the user asks to "inventory Chrome tabs",
  "clean up Chrome tabs", "triage open tabs into notes", "archive browser tabs to wiki", or has
  hundreds of open tabs to organize.
---

# Chrome Tab Cleanup & Wiki Triage

Turn a large pile of open Chrome tabs into organized, deduplicated entries in `~\Documents\wiki\` without closing or corrupting the live browser session.

## Workflow

### 1. Snapshot & Parse Chrome Session Files (Read-Only)

1. Locate Chrome profiles under `%LOCALAPPDATA%\Google\Chrome\User Data\` (`Default`, `Profile *`) and list `Sessions\` sorted by `LastWriteTime` descending.
2. Chrome locks the newest `Session_*` / `Tabs_*` file while running. Copy the newest non-zero `Session_*` file to a scratch directory using `FileShare.ReadWrite | FileShare.Delete` in PowerShell, falling back to the most recent snapshot that opens cleanly (usually seconds/minutes old):
   ```powershell
   $fs = [System.IO.File]::Open($src, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite -bor [System.IO.FileShare]::Delete)
   $out = [System.IO.File]::Create($dst)
   $fs.CopyTo($out); $out.Close(); $fs.Close()
   ```
3. Parse the copied `SNSS` (v3) binary in Python:
   - Header: `b"SNSS"` (4 bytes) + `version` (`uint32` LE, 4 bytes).
   - Records: `size` (`uint16` LE), `cmd_id` (`uint8`), `payload` (`size - 1` bytes). Stop at `size == 0`.
   - Verified Chromium `session_service_commands` IDs:
     - `0`: `kCommandSetTabWindow` (`<ii` -> `win_id, tab_id`)
     - `2`: `kCommandSetTabIndexInWindow` (`<ii` -> `tab_id, index`)
     - `6`: `kCommandUpdateTabNavigation` (4-byte pickle header, `<ii` `tab_id, nav_idx`, 4-byte-aligned UTF-8 `url`, 4-byte-aligned UTF-16LE `title`)
     - `7`: `kCommandSetSelectedNavigationIndex` (`<ii` -> `tab_id, nav_idx`)
     - `12`: `kCommandSetTabPinnedState` (`<i?` -> `tab_id, pinned`)
     - `16`: `kCommandTabClosed` (`<i` -> `tab_id`)
     - `17`: `kCommandWindowClosed` (`<i` -> `win_id`)
     - `25`: `kCommandSetTabGroup` (`tab_id`, `has_group`, 16-byte group token)
     - `26` / `27`: `kCommandSetTabGroupMetadata2` (4-byte pickle header, 16-byte token, UTF-16LE group title)
   - Exclude any `tab_id` in `closed_tabs` or `win_id` in `closed_windows`; select `nav_idx` from `tab_selected` (or `max(navs)`).

### 2. Separate Concepts & Propose Categories (Wait for Mapping)

Before writing to any wiki file:
1. Dump a numbered list (`index`, `domain`, `title`, `url`) to scratch for inspection.
2. Identify and separate:
   - **Core conceptual clusters** (e.g., Agent Harnesses & Orchestration, Agent Memory & Context Graphs, LLM Training/RL/Fine-Tuning, Evaluation & Math/Physics, Models & Providers, Dev Tools, ComfyUI/Audio, Game Modding, AI News/Culture).
   - **Ephemeral / Cleanup candidates**: exact duplicate URLs, `chrome://` pages, logged-in personal accounts/mail/billing/auth redirects, `127.0.0.1` / `localhost` / LAN service UIs, raw image blobs (`lh3.googleusercontent.com`, `media.licdn.com`), empty Colab/scratchpads, generic homepages, and one-off local `file:///` tabs.
3. Present the **numbered categories** and counts to the user and ask which `~\Documents\wiki\...` files they map to.

### 3. Resolve Target Wiki Paths & Conventions

When the user provides relative paths (often relative to `~\Documents\wiki\data science\llm\llm.txt` or `~\Documents\wiki\`):
1. Verify actual directory and file names under `~\Documents\wiki\` before writing (e.g., `comfyui\comfyui resources.md`, `games\games_sources.txt`, `data science\AI\ai resources`, `dev\python.txt`, `dev\colab.txt`, `physics\physics.txt`, `science\science.txt`).
2. Read the top of each existing target file to preserve its exact format:
   ```text
   Title or Topic
   	https://example.com/...

   ```
   Newest entries are **prepended to the top** of the file.

### 4. Deduplicate, Dry-Run & Apply

1. **Ignore personal/ephemeral noise**: `chrome://`, `mail.google.com`, auth/billing/API-key-less account pages (unless explicitly requested, e.g. NIM API Keys -> `dev\colab.txt`), `127.0.0.1` / `localhost` / LAN UIs, raw image blobs, local `file:///` paths, empty Colabs.
2. **Clean noisy tracking params** where appropriate (e.g. strip `?bm-verify=...` on `preprints.org`).
3. **Deduplicate twice**:
   - Across open tabs (`seen_urls` set).
   - Against URLs already present in the target wiki file (`if url in existing_file_text: skip`).
4. **Dry-run first**: print counts of skipped reasons (`duplicate-tab`, `already-in-<target>`, `personal-auth-or-local-port`, etc.) and routed items per target file.
5. **Apply & spot-check**: prepend each formatted block to its target file (creating missing parent folders/files when the user requested a new category like `physics` or `science`), then read the top lines of modified/created files to verify formatting.
6. Report the per-file counts and skipped breakdown so the user can close the archived/duplicate tabs in Chrome.
