---
name: aha-prompts
description: >
  Semantic backpropagation for prompting: capture "aha" prompt spans that
  materially shift understanding or expose hidden constraints into
  ~/.harness/aha_prompts.md, and consolidate pending entries nightly into
  durable targets (.skills, .rules, .harness/AGENTS.md, hooks, adapter.py).
---

# Aha Prompts (Semantic Backpropagation for Prompting)

When an instruction, correction, or observation during chat visibly moves the needle on understanding, preserve the exact `'aha'` span and what was learned rather than letting it vanish in session history.

## 1. When to Capture an `'Aha'` Entry

Log an entry to `C:\Users\user\.harness\aha_prompts.md` when **any** of these occur:
1. **Framing / intent shift:** The user clarifies *why* a task is framed a certain way, changing the design or evaluation target.
2. **Hidden constraint / failure-mode discovery:** A tool, proxy, API, or OS behavior fails for a non-obvious reason (e.g., `REQUESTS_CA_BUNDLE` replacing `certifi`, reasoning models consuming `max_tokens` before emitting `content`).
3. **Reusable prompt / workflow pattern:** A concise phrasing or decomposition unlocks noticeably better output.

## 2. Entry Format (`C:\Users\user\.harness\aha_prompts.md`)

```markdown
### AHA-YYYYMMDD-NNN | status: pending | source: <hook|agent> | target_hint: <skill|rule|hook|agents_md|adapter|unknown>
- **Aha span:** "<exact quote or minimal span that shifted understanding>"
- **Prior frame -> New frame:** <what was assumed before> -> <what is true now>
- **Lesson / Law:** <generalizable rule in 1-2 sentences>
- **Context:** <repo or file path> | `span_sha1:<hash>`
```

## 3. Nightly Consolidation (`qwen4` via `opencode`, Semantic Backpropagation + Staged Graduation)

> **Master sleep-recollection orchestrator:** See [semantic-backpropagation](../semantic-backpropagation/SKILL.md) for the full wake-farming → nightly sleep recollection → gated refactoring/pruning → consensus protocol and cross-reference map across sibling skills (`skill-wiki`, `consolidation`, `crystallization`, `harness-rsi`, `recursive-harness-self-improvement`, `web-council`, `memory-bank`, `simplify`).

`C:\Users\user\.harness\scripts\nightly_aha_consolidate.py` runs nightly (via Windows Scheduled Task `HarnessNightlyAhaConsolidate`):
1. Harvests unreviewed rollouts (`aha_reviewed = 0 -> 1`) via `rl_harness_proxy` and computes **sleep pressure** (`pending_pressure^1.5 + time_pressure`); exits `0` immediately if `0` pending entries.
2. Invokes `opencode run --standalone --auto -m rl-proxy/qwen4-9b` in `C:\Users\user\.harness` guided by `semantic-backpropagation/SKILL.md` and its cross-referenced sleep-time skills to compile each `pending` entry into its proper home:
   - **Workflow / procedure** → `~/.skills/<name>/SKILL.md` (cross-linked, updating existing skills in place)
   - **Cross-harness invariant / default** → `~/.rules/*.md` (then `python adapter.py --target all --apply`)
   - **Deterministic check / guard** → `~/.harness/hooks/*.py` + `harness.json`
   - **Projection / sync rule** → `~/.harness/adapter.py` or `AGENTS.md`
   - **One-off / noise** → mark `status: rejected` (with 1-line reason)
   - **High-risk refactor/prune (`MERGE`, `SUPERSEDE`, `EVICT_TO_HOOK`, `PRUNE`)** → fail-closed: require 2/2 consensus + deterministic gates, or queue as `status: needs_review -> <target_path>` rather than silently deleting rules.
3. Tracks **staged graduation** (`stage: 0` pending → `stage: 1` in `.rules`/`.skills` → `stage: 3` evicted from always-on prompt once enforced by a verified deterministic hook/adapter) and runs deterministic gates (`validate_skills.py`, `pytest`, and `python C:\Users\user\.harness\adapter.py --target all --apply` if `.rules` or `.harness` config changed).
