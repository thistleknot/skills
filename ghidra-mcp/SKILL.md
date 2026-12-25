---
name: ghidra-mcp
description: >
  Session semantics and failure modes for Ghidra MCP: annotations live in an
  ephemeral session database and are never written to the original executable,
  and cancelling an in-flight Ghidra request terminates that database and
  discards session annotations. Invoke before annotating a binary through
  Ghidra MCP or before cancelling a running Ghidra request.
status: active
last_validated: 2026-12-24
supersedes: []
validation_method: session
---

# Ghidra MCP — Session Semantics

## Contract

- **Annotations are metadata, never binary edits.** Annotation operations
  (comments, renames, flags, listings metadata) edit the session database's
  metadata. The original executable bytes are never written; the input binary
  is read-only to Ghidra. Do not treat Ghidra annotation as patching.
- **Cancelling an active request is destructive to annotations.** Cancelling
  an in-flight Ghidra request terminates the ephemeral session database and
  discards session annotations. Before cancelling, export/save any annotations
  you must keep; after a cancel, expect to re-annotate from scratch.

## Applicability Envelope

**Works well when:**
- A Ghidra MCP server manages analysis through an ephemeral per-session
  database (the default for the servers used in this harness).

**Fails or degrades when:**
- The server is configured for a persistent project database — the cancel
  clause may not apply; verify the server's database mode before relying on
  either contract clause.

**Environment assumptions:**
- Ghidra MCP tools are registered with the agent; Ghidra is installed
  locally (REA setup never installs Ghidra — see cross-link below).

## See Also

[[reverse-engineer-anything]] — REA product; its Ghidra mentions are engine
prerequisites for native analysis. Direct Ghidra MCP session semantics live
here. (One-way link: reverse-engineer-anything/SKILL.md is vendor-generated
with metadata version/tool_count, so it is not edited from this skill.)
