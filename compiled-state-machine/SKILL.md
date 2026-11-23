---
name: compiled-state-machine
description: Run a nested agent loop as a state machine. A cheap outer PM model (Haiku) supervises an inner coder (Codex), reads its diffs and test output, and escalates to an Oracle (Sonnet, extended thinking) when it stalls. The human is the last escalation. Use when delegating implementation to a coding agent unattended, when an inner agent loops, or when designing a PM/coder/oracle split with file-based handoffs.
---

# Compiled state machine: PM, coder, oracle

## Why it works (the mechanism, not the metaphor)
- Two models from different families fail differently. One checks the other's output against the spec, so a stuck coder is caught by a critic that does not share its blind spots.
- The coder works in a fresh context per attempt. Its state lives in files, not in the chat history. This stops the rot from accumulated failed attempts.
- Escalation is one-way. Work flows down as a bounded directive. Stuck states flow up as evidence.

Treat it as a state machine: models are operators, files are registers, and each transition is a fixed action with a fixed exit condition.

## Operator-set role rules (2026-11-11, binding)
- The PM (Claude) does spec, requirements, design and task definition only. The PM never builds, edits code, or launches the game.
- The Oracle directs. It writes guidance and escalation decisions, not code, builds, or data edits.
- Codex does the work: builds, edits, runs verifies. It gets task definitions from the PM.
- A Haiku orchestrator guides Codex between attempts (reads HANDOFF.md, runs the verify, sends the next single action). The orchestrator does not write code either.
- Escalation order: Codex -> Haiku orchestrator -> PM -> Oracle (guidance) -> human (standing stops only).

## Roles and defaults
| Role | Default model | Owns | Never does |
|---|---|---|---|
| PM (outer loop) | Haiku 5.5 | SPEC.md, HANDOFF.md, the accept/reject decision | Writes code bodies |
| Coder (inner loop) | Codex, GPT Luna, medium (low for small edits) | The git diff | Changes SPEC.md or the acceptance test |
| Oracle | Sonnet 5.5, extended thinking | Rewrites SPEC.md, resolves the ambiguity | Writes code bodies |
| Human | Operator | Standing stops only | Routine correction |

Model names are the operator's current defaults. Change them in one place (this table) when they change.

## Artifacts (the only handoff channel)
- **SPEC.md**: invariant acceptance criteria, public interfaces, out-of-scope list, verify command. Owned by the PM or Oracle. The coder reads it and does not edit it.
- **HANDOFF.md**: rewritten by the PM after every failed attempt. Holds: the failing verify command, its exit code, the one discriminating output line, the hypothesis to test next. Overwrite it. Do not append transcripts.
- **git diff**: the coder's proof of work. Immutable once submitted. The PM reads the diff, not the coder's summary.
- **Attempt log**: one line per attempt: attempt number, verify exit code, error signature (hash of the first failing line), diff line count.

## Loop
1. PM reads SPEC.md and HANDOFF.md. Nothing else from the coder's chat.
2. PM dispatches the coder with: SPEC.md path, HANDOFF.md path, the single next action. Nothing else.
3. Coder works in a branch, runs the verify command, and submits a diff.
4. PM runs the verify command itself. Its exit code decides, not the coder's text.
5. PM checks the delta: files touched outside SPEC.md scope, changed tests, deleted assertions, new dependencies, public interface changes. Any hit is a reject.
6. Accept: merge the branch, log, stop.
7. Reject: PM rewrites HANDOFF.md and returns to step 2.

## Escalation gates (exact conditions)
- **Stuck means Oracle (operator, 2026-11-12, binding).** When the PM is stuck, the PM escalates to the Oracle; it does not keep re-dispatching the coder. Stuck = any condition below, a verify that fails after a reset, or a fix that does not change the error signature. The Oracle's written spec is the only way back to the coder.
- **Loop detection:** the same error signature in 3 consecutive attempts means the coder is stuck on one hypothesis. PM forces a reset: revert the branch and state a different approach in HANDOFF.md.
- **Oracle:** 2 resets with no change in signature, or any question about public interfaces, dependencies, schemas, or an ambiguous spec. Oracle reads SPEC.md, the attempt log, and the last diff. Oracle rewrites SPEC.md with the resolved constraint and hands back. The PM resumes the loop. The Oracle may do this at most twice per task; on the second, it says so.
- **Human:** Oracle cannot resolve it, or the task needs a credential, a destructive action outside scope, or a contradiction with no derivable default. This is the only stop that needs the operator.
- **Hard stop:** 5 attempts total on one task with no acceptance. Stop, log the state, report. Do not start a sixth.

## PM discipline (what keeps Haiku from being talked into bad code)
- Skepticism: assume the coder took the path of least resistance. Check for deleted tests, weakened asserts, mocks replacing real calls, and try/except blocks that swallow errors.
- Ground truth only: exit codes, test output, diff stats. The coder's "fixed" claim is not evidence.
- Scope gate: a change outside SPEC.md scope is rejected even if it works.
- Brevity: HANDOFF.md stays under 40 lines.

## Provenance and spec-first dispatch (2026-11-12, operator)

- Every artifact the PM hands down names its source: the decision Dn or REQ id it traces to, and the ledger or todo id that produced it. No governing REQ means the artifact says so and names the operator's instruction as the basis.
- The PM updates requirements (Decisions section), then the ledger, then the todo, and only then writes the worker brief. The brief is derived from the ledger entry. A worker never decides scope.
- Nothing is coded until its spec, task, and provenance line exist. A PM who starts workers before the spec is updated has skipped the PM step.

## Oracle discipline
- Edits SPEC.md, not code bodies.
- Every SPEC.md change is logged with the reason and the attempt log lines that forced it.
- A rewrite that loosens an acceptance criterion needs the human's word. Tightening does not.

## Recording
Every run appends to the project's decision log: task, attempts, reset count, Oracle calls, final state (accepted, hard-stopped, or human). Mark the decider on each entry: `human` or `AI` (PM, Oracle, or coder).

## Known failure modes
- **Sycophantic acceptance:** PM accepts a claim without running the verify command. Fix: step 4 is mandatory.
- **Context bloat:** PM carries raw logs. Fix: HANDOFF.md only, overwritten each cycle.
- **Spec creep:** coder asks about an edge case and PM invents the answer. Fix: unresolved questions go to the Oracle, not into a PM guess.
- **Repeated syntax errors:** same signature across attempts. Fix: loop detection at 3, not at 5.

## Verification of this skill itself
Run one task of known difficulty through the loop. Record attempts, resets, and the final state. The skill is valid when a task with a passing verify command is accepted within the limits above, and a task with an impossible spec hard-stops and reports, rather than looping.
