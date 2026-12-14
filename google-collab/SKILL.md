---
name: google-collab
description: Provision, authenticate, and run GPU/TPU workloads on Google Colab via Colab notebooks, Secrets (userdata), Google Drive symlinks, google-colab-cli, the official Colab REST API (colaboratory.googleapis.com), or Colab MCP. Use when offloading dataset prep or large training runs (>=16M / A100 / H100) to Google Colab without keeping git repos inside Google Drive.
---

# Google Colab Workflow (`google-collab`)

## 1. Clean Repo + Google Drive Symlink Pattern
Never store a `.git` repository inside Google Drive (sync conflicts and slow metadata I/O).
1. Mount Drive at `/content/drive` and create persistent data/checkpoint folders under `/content/drive/MyDrive/<project>_data/{cache,runs}`.
2. Clone or pull the git repo into ephemeral local VM storage (`/content/<repo>`).
3. Symlink heavy data/cache/run directories into Drive (`ln -s` / `Path.symlink_to`), e.g. `/content/RL_V2/data/cpt/kde_cache -> /content/drive/MyDrive/RL_V2_data/kde_cache`.
4. Save checkpoints periodically (e.g., `cpt_stable_hf` at 75% or rolling steps) onto Drive so 12h/24h runtime resets resume cleanly.

## 2. Authentication Inside Notebooks (Colab Secrets)
Store keys in the Colab left-sidebar **Secrets** panel (key icon) and toggle notebook access on:
```python
import os
from google.colab import userdata

hf_token = userdata.get("HF_TOKEN")
gh_token = userdata.get("GH_TOKEN")
```
For interactive fallback in user-uploaded notebooks, fall back to `getpass(...)` when `userdata.get(...)` is unavailable.

## 3. Programmatic Runtimes, CLI & MCP
- **Colab CLI (`googlecolab/google-colab-cli`):**
  - Install: `uv tool install git+https://github.com/googlecolab/google-colab-cli`
  - Commands: `colab new`, `colab sessions`, `colab run`, `colab exec`, `colab ssh`, `colab upload`, `colab download`.
- **Official Colab REST API (`https://colaboratory.googleapis.com`):**
  - `POST /v1beta/runtimes` (create), `GET`/`LIST`/`DELETE /v1beta/runtimes`, `GET /v1beta/runtimespecs` (check available T4/L4/A100/H100 tiers).
- **Colab MCP (`https://colaboratory.googleapis.com/mcp` / `googlecolab/colab-mcp`):**
  - Exposes `create_runtime`, `list_runtimes`, `create_session`, and remote execution to CLI agents.
- **Colab Enterprise (`notebooks.googleapis.com`):**
  - Vertex AI scheduled notebook executions, IAM, and reusable runtime templates.
