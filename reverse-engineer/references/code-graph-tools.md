# Code-graph tool ladder for reverse-engineering to requirements

When code precedes spec (vibe-coded repo), walk back from code to use cases to
requirements with graph evidence, not grep guesses. Each tool contributes one
evidence class; recovered artifacts cite the class that produced them.

## Canonical routing (v2, 2026-11-07 — collapsed from the 6-rung list)

The v1 ladder listed overlapping tools as if all were needed. One canonical tool per
evidence class; the rest are fallbacks or duplicates, not rungs:

- **Structure + communities + entry points → graphify** (canonical; installed, MCP).
  It already does AST/call graph + community detection + god nodes; it subsumes what
  gitnexus and understand-anything advertise.
- **UML class diagram (entity candidates) → pyreverse** (canonical for Python; installed).
- **Dynamic behavior confirmation → pycallgraph2** (canonical; installed).
- **code2flow** — DEMOTED to fallback. Its call-flow role overlaps graphify; use only
  when graphify can't parse the language.
- **gitnexus** — reclassified as a DUPLICATE of graphify (both tree-sitter code graphs
  with MCP). Deferred; do not install as a "rung." Revisit only if git-history-specific
  commit-to-why queries are needed and graphify lacks them.
- **understand-anything** — reclassified as a DUPLICATE (LLM-enriched graph over
  graphify's static graph). Deferred; it adds semantic tours, not a new evidence class.
- **code2prompt-style index** — a convention (orientation digest), not a tool.

So the walk-back needs three installed tools (graphify, pyreverse, pycallgraph2) plus
the index convention; the other two named tools are duplicates held in reserve.

## The ladder (cheap first, expensive last)

| # | Class | Tool | Status here | What it gives the walk-back | Workflow step |
|---|---|---|---|---|---|
| 1 | Index digest | code2prompt-style single file | convention (operator's idea, wiki note) | constants + class/function headers + docstrings in one file, paired with the pyreverse class diagram — orientation index before traversing graphs | 1 |
| 2 | Static structure | **graphify** | installed (`~\.local\bin\graphify.exe` + MCP server) | AST/call-edge knowledge graph, community detection (= candidate modules), god nodes (= candidate entry points/actors), query/path/impact; cross-repo graphs; `--update` incremental | 1, 2, 3 |
| 3 | Static structure | **pyreverse** | installed (pylint) | Python UML class + package diagrams — entity candidates with attributes and relations | 2, 7 |
| 4 | Static flow | **code2flow** | installed | call-flow DOT graphs (Python/JS/Ruby) from entry points — main-scenario call chains become use-case step candidates | 4 |
| 5 | Dynamic behavior | **pycallgraph2** | installed | runtime call traces from real test runs — proves which inferred paths actually execute; separates live behavior from dead code | 8 |
| 6 | Historical intent | **gitnexus** | NOT installed (npm global; deferred, todo) | git history + tree-sitter knowledge graph with MCP tools (query/impact/detect_changes/rename) — commit-to-why archaeology, provenance for recovered requirements | 1, 8 |
| 7 | Semantic narrative | **understand-anything** | NOT installed (Claude Code plugin; deferred, todo) | LLM-enriched knowledge graph: domain views, guided tours, diff impact — the stakeholder-facing narrative layer | 9 |

## Citation rule

A recovered use case or entity is **Draft until it cites at least one static line
plus one dynamic-or-historical line**. Example citation: "UC-004 cites code2flow
chain `reservation.py:submit -> notify.py:send` + pycallgraph trace from
`test_notify.py` + 3 commits touching `notify/` with message 'add reminder'."
Uncited artifacts do not leave Draft status.

## Boundary with reverse-engineer-anything

This ladder is for SOURCE repos (readable code). Shipped artifacts without source
(binaries, Electron apps, firmware) go through the `reverse-engineer-anything`
skill instead; its evidence feeds the same citation rule.

## Windows notes

pyreverse, code2flow, and pycallgraph2 run from the py310 Scripts dir (on PATH).
DOT/JSON outputs need nothing else; PNG rendering needs graphviz `dot` (not
verified installed — check before promising images). graphify is also registered
as an MCP server: when `graphify-out/graph.json` exists in the target project,
query it through the MCP tools instead of rebuilding.
