---
name: zero-shot-build-prompt
description: >
  Build prompts that let a coding model one-shot a complete, working app with no
  questions, no examples and no history. Compiles a finished spec into a
  self-contained prompt: fixed numbers, named instances, exact interfaces,
  builder-runnable acceptance, and a final-reply contract. Domain-agnostic: CLI,
  API service, data pipeline, web app, mobile app. Use when handing a spec to a
  builder agent or model, writing a playbook subplan meant to be one-shot, or
  linting a build prompt before dispatch. Trigger on "write the build prompt",
  "one-shot prompt", "zero-shot prompt for", "compile the spec into a prompt",
  "prompt the builder". Do not use for authoring the spec itself (use `spec`),
  eliciting or cataloguing requirements (use `requirements`), models and
  architecture (use `sw-design`), or splitting work into tasks (use
  `task-breakdown`).
metadata:
  triggers:
    - "write the build prompt"
    - "one-shot prompt"
    - "zero-shot prompt for"
    - "compile the spec into a prompt"
    - "prompt the builder"
    - "lint this build prompt"
  status: active
  last_validated: 2026-12-06
  validation_method: >
    Derived from one case (references/worked-example-world-slices-xl.md); the
    operator reports that prompt led Sonnet to single-shot a fully working app.
    Not re-measured here. Rules are hypotheses until the comparison in
    "Validation (open)" runs.
  seams:
    upstream: [spec, requirements, sw-design]
    sibling: [task-breakdown, writing-for-agents]
    consumer: "playbook subplans (rules/playbook.md), builder agents"
---

# zero-shot-build-prompt

## Intent

A build prompt is the spec compiled for a reader that cannot ask questions. The
builder sees only this text: no chat history, no repo context it was not told
about, no sample output. Two moves do all the work:

- **Remove every guess that changes the outcome.** If two competent builders
  would ship observably different products from the same sentence, the sentence
  is underspecified.
- **Leave free every choice that does not.** Architecture, module split,
  algorithms and private names belong to the builder. Fixing them adds length and
  removes the builder's best judgement without making the result more checkable.

Zero-shot means self-contained (everything needed is in the prompt), example-free
(no embedded output to copy), and history-free (no "as discussed").

This skill is the last hop of the spec chain:
`requirements -> spec -> sw-design -> zero-shot-build-prompt -> builder`.

## Level-of-detail rule

| Fix exactly | Leave free |
|---|---|
| Numbers with units: sizes, counts, rates, budgets, durations, limits | Architecture and module split |
| Named instances, each with its minimum content | Algorithms and data structures |
| External interfaces: CLI flags, URL params, endpoints, exported functions, env vars, file names and formats | Private names, internal file layout |
| Allowed and forbidden dependencies, with exact version pins | Extra content beyond the stated floor |
| Pass/fail checks and the command or probe that runs each | Order of work, tooling the builder picks inside the allowlist |
| What the final reply must contain | Code style beyond stated conventions |

Two companion rules:

- **Techniques appear only as a menu tied to a failure mode.** "Use X, Y or Z so
  that <observable defect> does not occur" is allowed. A bare "use X" is a
  design decision smuggled into a requirement; the builder cannot tell whether X
  is the goal or a suggestion.
- **Every adjective gets a measurable proxy or a "judged" label.** "Fast" becomes
  "p95 under 200 ms at 50 requests/s". If no proxy exists, write
  `judged: <yes/no question the builder answers from an artifact>`, for example
  `judged: does every error message name the input that caused it?`

## Required section order

| # | Section | Carries |
|---|---|---|
| 1 | Role | Who the builder is, that it works alone, that it inspects and critiques its own output |
| 2 | Objective | What to build in 2-4 sentences; one "this is NOT X" line naming the nearest wrong product; one "Done means ..." sentence pointing at Deliverables and Acceptance |
| 3 | Context | Environment, tools known to exist, target hardware or runtime, working folder, write boundaries, ports |
| 4 | Requirements | Grouped by concern; one atom per stable id (`S1`, `API3`, `Q2`) |
| 5 | Deliverables | Exact file names, formats, and how each is produced |
| 6 | Acceptance | Table `Id / Test / Pass condition`, each row runnable by the builder |
| 7 | Output format | What the final reply contains, with measured values |
| 8 | Non-goals | What not to build, so scope does not creep |

## Writing the requirements

| Rule | What it looks like | Failure it prevents |
|---|---|---|
| One atom per id | `R4. Rate limit is 100 requests/min per key.` not a paragraph with four limits | Untraceable acceptance; silently dropped clauses |
| Enumerate named instances, not categories | A table with one row per instance: identity, signature element, secondary or hidden element | "Support several X" yields the two easiest X |
| Minimum-content floor, then "and many of your own" | Per instance: the items that must exist, plus explicit licence to add | Builder stops at the floor, or builder thinks the list is exhaustive |
| Behaviour per operating regime | One line per regime (size, load, distance, state, role) and a rule that transitions between regimes show no jump or seam | Works at the demo size, breaks at the edges |
| Liveness and idle behaviour | What the product does with no input, at startup, while waiting | Dead or blank first impression; hung startup |
| Quality bar as a negative list | Name the known drift shapes: "no placeholder text, no stubbed handlers, no TODO, no hard-coded sample data" | Builder's default shortcut ships as the product |
| Design test hooks into the product | Deterministic entry points: seedable run, `--dry-run`, health endpoint, exported probe function, ready signal, render or evaluate at a given input | Acceptance that only a human watching can run |
| Sequenced behaviour in a table | Step or time slot / content / constraint | Order lost in prose |
| Each authoritative number stated once | Other sections refer to the id, not a restated value | Two values drift apart; builder picks one |

## Verification the prompt must carry

- **Builder-runnable acceptance.** Every Acceptance row names the command, probe
  or inspection that decides it. "Works correctly" is not a test.
- **Self-critique questions answerable yes/no from artifacts.** "Open the output
  file at three sizes; is any field truncated?" beats "make sure it looks good".
- **Judged items labelled judged.** Taste-bound rows say `judged:` and give the
  question, so the builder knows a reviewer, not a script, decides.
- **Fix-and-recheck clause.** "Fix every failure and re-run the failed test
  before you report."
- **Determinism where it matters.** Same input and seed, same output; one row
  proves it by running twice and diffing.
- **Final reply echoes measured values, not claims.** Paths, counts, sizes,
  timings and test results as printed by the tools, not "all tests pass".

## Lint checklist

Run before dispatch. Each row is pass or fail.

| Id | Check | Fail means |
|---|---|---|
| Z1 | No hidden context: no reference to prior chat, unnamed files, or "as before" | Builder guesses the missing context |
| Z2 | Every number has a unit and is stated once | Ambiguous or conflicting values |
| Z3 | Every adjective has a measurable proxy or a `judged:` question | Unverifiable quality claims |
| Z4 | Every named instance has a row with its minimum content | Instances collapse to the easiest few |
| Z5 | Every requirement id is cited by at least one Acceptance row | Requirement can fail silently |
| Z6 | Every Acceptance row is runnable by the builder alone | Done cannot be self-verified |
| Z7 | Every interface the verifier calls is specified (name, arguments, return, format) | Builder ships a different interface than the check expects |
| Z8 | Dependencies: explicit allowlist with pins; everything else forbidden | Unpinned or banned packages appear |
| Z9 | Deliverables have exact names, formats and locations | Files land with the wrong name or shape |
| Z10 | A negative list of known drift shapes exists | Default shortcuts ship |
| Z11 | No technique is named without the failure mode it prevents | Design dictated without reason |
| Z12 | A builder could start without asking a single clarifying question | Prompt is not zero-shot |
| Z13 | Final-reply contract lists the measured values to echo | Reply is claims, not evidence |
| Z14 | No embedded sample output; placeholders use `{{PLACEHOLDER}}` syntax only | Builder copies the sample; placeholders leak into product |

**Hard-fail set:** Z1, Z4, Z5, Z6, Z7, Z12. Any one failing blocks dispatch. The
rest are fixed before dispatch when cheap and noted when not.

## Compile from the spec chain

| Spec artifact | Becomes in the prompt |
|---|---|
| Requirement catalog entries | Requirement atoms, keeping their ids |
| Entity model and use cases | Instance table plus minimum-content rows |
| Non-functional requirements | Numeric budgets with units (latency, memory, startup time, throughput) |
| Architecture decisions | One-line constraints, decision id trailing in parentheses |
| Acceptance criteria | Acceptance rows, one per criterion |
| Open questions | Resolved before compiling; an open question fails Z12 |

The prompt file opens with a provenance line per
`~/.claude/rules/spec-attribution.md`:
`<!-- Spec: <path> <REQ ids> · Task: <task id> -->`, or
`<!-- NO GOVERNING SPEC. Basis: <operator instruction, date> -->`.

## Skeleton

Copy, fill every `{{...}}`, delete nothing but unused rows.

```markdown
<!-- Spec: {{SPEC_PATH}} {{REQ_IDS}} · Task: {{TASK_ID}} -->

# ROLE
You are a {{SENIOR_ROLE}}. You work alone and autonomously, inspect your own
output, and critique it before you declare anything done.

# OBJECTIVE
Build {{PRODUCT_ONE_SENTENCE}}. {{WHO_USES_IT_AND_HOW}}.
This is NOT {{NEAREST_WRONG_PRODUCT}}.
Done means every deliverable exists, every acceptance test passes, and you have
reported the evidence.

# CONTEXT
- Runtime and tools available: {{RUNTIME}}, {{TOOLS}}.
- Target environment: {{HARDWARE_OR_PLATFORM}}.
- Working folder: `{{FOLDER}}`. Write only inside it.

# REQUIREMENTS
## {{GROUP_LETTER}}. {{GROUP_NAME}}
- {{ID}}. {{ONE_ATOM_WITH_NUMBER_AND_UNIT}}

## {{INSTANCE_GROUP}}. Named instances (minimum content each, plus many of your own)
| Id | Identity | Signature element | Secondary or hidden element |
|---|---|---|---|
| {{ID}} | {{NAME}} | {{MUST_HAVE}} | {{MUST_ALSO_HAVE}} |

## Q. Quality bar
- Q1. No {{DRIFT_SHAPE_1}}, no {{DRIFT_SHAPE_2}}, no {{DRIFT_SHAPE_3}}.

## H. Test hooks
- H1. {{DETERMINISTIC_ENTRY_POINT_SIGNATURE_AND_BEHAVIOUR}}

# DELIVERABLES
1. `{{FILE_NAME}}`: {{FORMAT}}. Allowed dependencies: {{PINNED_LIST}}; nothing else.

# ACCEPTANCE (verify each; paste the evidence)
| Id | Test | Pass condition |
|---|---|---|
| T1 | `{{COMMAND}}` | {{OBSERVABLE_RESULT}} ({{REQ_IDS}}) |
| T2 | judged: {{YES_NO_QUESTION}} | yes ({{REQ_IDS}}) |
Fix every failure and re-run the failed test before you report.

# OUTPUT FORMAT (final reply only)
- Absolute paths to each deliverable.
- {{MEASURED_VALUES_TO_ECHO}}.
- A 3-5 line summary.

# NON-GOALS
{{WHAT_NOT_TO_BUILD}}.
```

## Illustration: instance table for a non-visual product

A CLI that converts bank exports to one ledger format. Categories ("support
common banks") become rows:

| Id | Input format | Signature element | Hidden element |
|---|---|---|---|
| B1 | CSV, semicolon-delimited, comma decimals | Amounts like `1.234,56` parse to `1234.56` | Header row repeats every 500 lines; skipped |
| B2 | OFX 2.x XML | `<STMTTRN>` blocks map one-to-one to ledger rows | Pending transactions excluded, counted in summary |
| B3 | CSV, ISO-8859-1 | Non-ASCII payee names survive round-trip | Byte-order mark tolerated |

Paired hook and test: `ledger convert --dry-run --seed 0 <file>` prints row
count and checksum without writing; T3 runs it twice per fixture and passes when
both checksums match.

## Anti-patterns

- Prose paragraphs that bundle several requirements under no id.
- "Support various X" in place of a named instance table.
- Adjectives with no proxy: robust, clean, fast, beautiful, production-ready.
- Acceptance that only a human can run, with no `judged:` label.
- Interfaces the checker calls but the requirements never define.
- Restating a number in two sections, then editing only one.
- Pasting sample output "for reference"; the builder copies it.
- Prescribing internals (class names, file layout) that no check observes.
- Leaving an open question in the prompt and expecting a sensible default.
- "Let me know if anything is unclear": the builder cannot reply.

## Validation (open)

Status: derived from one case. The worked example below is the only evidence;
the operator states it led Sonnet to single-shot a fully working app. That
outcome was not re-measured for this skill, and one case cannot separate which
rules mattered from which were incidental.

Next work item: write a prompt for an unrelated non-visual product (CLI or API
service) using the skeleton, run it zero-shot on the cheapest capable model, and
compare its acceptance-table pass rate against a prose version of the same spec
run under identical conditions. Until then, cite these rules as "derived from
one case".

## Worked example

Calibration of density only. Do not copy its domain content into other prompts.

- `references/worked-example-world-slices-xl.md`: the case remodelled into the
  section order above, with ids.
- `references/worked-example-world-slices-xl.original.md`: the source prompt,
  verbatim (https://github.com/RezAIT00/agent-demos/blob/main/prompts/world-slices-xl/prompt.md).
