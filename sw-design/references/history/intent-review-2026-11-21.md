# Superseded review framing — 2026-11-21

The earlier entry described a generic intent-to-objective verification packet but did not distinguish specification-time test design, implementation checks, merged-feature environment testing, and UAT. The operator's later clarification established that sequence and stated UAT evaluates user outcomes rather than serving as a chain of unit tests. The current contract is in `../../SKILL.md` under “Objective verification and staged testing.”

## Prior history entry

## 2026-11-21 — Review outcomes against upstream intent
**Changed:** Added an intent-to-objective verification contract using concrete inputs, expected output values/formats, observed outputs, and evidence; made source-code review unnecessary for routine human approval.
**Reason:** The operator wants to validate whether downstream objectives satisfy upstream intent without reviewing code.
**Evidence:** User-directed session requirement (Tier 4); Explainx.ai report of Robert C. Martin's practice is cited only as inspiration, not comparative proof.
**Supersedes:** The former instruction to review derived artifacts later by question; reviews now use a structured outcome/evidence packet.
