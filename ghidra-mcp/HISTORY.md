# HISTORY — ghidra-mcp

## 2026-12-24 — Initial consolidation from aha ledger
**Changed:** Created skill with two contract clauses (annotations = session
metadata, never original bytes; cancelling an active request terminates the
ephemeral database and discards annotations).
**Reason:** AHA-20261225-002 (rollout correction/constraint, surprise 0.700,
span_sha1:28161315e5). No existing skill owned Ghidra MCP session semantics
(grep across .skills/.rules found only REA engine-prerequisite mentions).
**Evidence:** session observation in opencode rollout
aecb11c9-4258-465d-846e-ca68f091a164#traj=14023. Tier-4 session crystallization.
**Supersedes:** nothing.
