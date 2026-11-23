---
name: diagram
description: Owns every diagram the project produces (architecture, functional, data tables, workflow lanes, UML class, use case, ER, BPMN, flow). Use for any request to draw, render, lay out, or review a diagram. Other diagram skills (sphinx, sphinx-dfp-sdd, use-case-diagram, entity-model, business-process, design-documentation, reverse-engineer) route here for layout, routing, style, and verification rules.
---

# Diagram

This skill is the single source for how diagrams are built and checked. Other skills supply the content (which entities, which handoffs, which use cases); this skill supplies the drawing rules and the verification gate.

## Choose the renderer by diagram kind

| Kind | Renderer | Source file |
|---|---|---|
| Architecture or functional flow with tables and workflow lanes | Graphviz, record shapes | `.gv` |
| Use case diagram, UML class diagram | PlantUML | `.puml` |
| ER diagram inside a Markdown spec | Mermaid `erDiagram` | fenced block in `.md` |
| Business process | BPMN 2.0 XML | `.bpmn` |
| Sphinx page embedding a diagram | `graphviz::` or `needflow::` of the same source | `.rst` |

ELK (elkjs) may compute a layout, but a layout is accepted only after the verification gate below passes on the rendered image. ELK alone does not enforce lane columns or table-column order.

## Architecture and functional layout contract

- **Left column: data stores.** Tables (entity model) in instantiation order, top-down. A table comes before every table it is written by or read from in a normal pipeline run.
- **Right area: workflow lanes.** At most three vertical lanes. Each lane is a top-down chain of stages. Lanes are separated by their starting conditions: a lane starts without waiting on the others.
- **Direction.** Flows run top-down inside a lane. Cross-lane handoffs run left-to-right.
- **Node text.** Record shape, title row bold, one key-attribute row beneath. Stages show their use-case id. External actors are dashed grey.
- **Feeder-above ordering.** A node that feeds another must sit above it in the same lane; the top-down chain is the physical consequence, not a stylistic preference.
- **Disabled or skipped stages.** A stage inactive in the current run configuration (e.g. a tuning-study node skipped this run) renders with a dashed node border and every edge touching it is dashed too, so inactive status reads at a glance. This is distinct from the `[inferred]` rule: inferred edges keep their solid/dashed style per edge kind and only gain a label suffix.

## Routing rules

- **Orthogonal only.** Every edge is a sequence of horizontal and vertical segments.
- **Minimum right-angle turns.** Each edge uses the fewest bends that reach its target. Report the maximum and mean bend count per edge.
- **Atomic grid.** Snap node positions and bend points to one grid unit, with a fixed width (e.g. 20 px per cell). Every edge occupies its own track in each channel, so no two lines share a cell.
- **No overlaps.** No two lines share a unit segment, and no line crosses a box or a label. Lines may cross each other; each crossing is drawn as a hop (below).
- **Hops and dots.** Where a horizontal line passes under a vertical one, the horizontal line gets a semicircle hop. Every corner gets a dot in the edge's colour, so the reader sees each turn.
- **Port rules.** Ports are fixed by edge kind (below), not chosen by the router.
- **Edge styles.**
  - Read (table into stage): solid, arrowhead at the stage.
  - Write (stage into table): **dashed**, arrowhead at the table.
  - Stage-to-stage handoff: solid, bold.
  - Inferred handoff: keep the style above and append `[inferred]` to the label. Do not use dashes for inferred edges.
  - Evidence colour: green = observed in code, gold = external system, grey = internal.

## General arrow rule (operator, 2026-11-07)

- **Right and down first.** Route each arrow right and down whenever it can. Move up or left only when the port rules force it.
- **Up is allowed only for arrows into an arch (table) node.** A write may climb to reach its table. Workflow-to-workflow flows never move up, except feedback in a recursive loop.
- **Left is allowed only for feedback.** An ordinary arrow never runs left.
- **Minimum right-angle turns.** Count the turns first, then the length. A route with two turns beats one with three, even when it is longer.
- **Arrowhead at the target, always.** A write's arrowhead sits on the arch node, not on the workflow node it leaves.
- **Crossings are allowed** and drawn as hops on the horizontal line. Overlaps are not allowed.
- **Unroutable edges are drawn red and dashed, never silently dropped.** A missing edge is a finding the operator needs to see.
- **Colour follows the arch node.** An arrow leaving an arch (table) node takes that node's colour, darkened so a pastel line stays visible. Its label uses the same darkened shade.

## Port rules (operator, 2026-11-08 - supersedes the 11-06 mapping)

- **Pairs belong to arch nodes.** Every table owns exactly TWO lines: its solid READ line and its dashed WRITE line. Do not invent further lines per consumer; other stages connect by joining that pair's path at junctions, or are served by their own dedicated pair only if data semantics require it.
- **READ = solid, comes in from the LEFT.** The read arrow arrives travelling rightward and points INTO its target's left edge: for workflow-node endpoints this means the data is entering the node; for a table endpoint it means rows are being loaded into it. Entering the canvas-left of the diagram first wherever geometry allows.
- **WRITE = dashed, goes out from the RIGHT.** The write arrow exits a producer's RIGHT edge ("coming out from the right"), runs rightward through open channels, then turns down/around to arrive at its destination (usually a table). Write labels render in *italics*.
- **Left/right ports are reserved for arch connections only.** Workflow-to-workflow edges never touch left/right sides: emitters always leave from BOTTOM; receivers always accept at TOP.
- **Minimum right turns.** An orthogonal route uses the fewest corner dots possible that still obey port rules; prefer going around a blocking node with two extra turns over threading diagonally through it.
- **Transparent grid (atomic spacing).** All routing lives on an invisible uniform grid where every straight run keeps fixed equidistant spacing between neighbouring parallel lines (default 6 px stagger within a bundle, 20 px between distinct bundles) - no two parallel lines may share a channel cell, so distances stay atomically even.
- **Inbound ordering at a shared receiver.** When several read lines converge on one workflow node's left side, stack their entry ports top-to-bottom in the SAME order as the sending tables appear in the left column (t1 before t2 before t3...).
- **Never thread through a box.** A path must detour around any intervening node rectangle - go around with added corners rather than crossing a filled rect.

## Labelling pairs

- Each table's PAIR of lines gets, written just ABOVE the pair (between/above both members), the name of the WORKFLOW NODE they serve: e.g. `StoryContext` above the runs-table pair. That same text repeats once more where the pair enters (left side) or leaves (right side) each stage node.
- Write-side labels render in *italics* (`font-style="italic"`); read-side labels stay upright bold.
- The arch/table NAME itself is additionally placed just above the incoming lines near each workflow node it serves (the label sitting right above where solid lines enter that node).
- **Train trunk (operator, 2026-11-08).** A table that many stages write and read (DOMAIN_ITEM, TRAINING_RUN, CHECKPOINT in RL V2) gets ONE arrow in and ONE arrow out on its right side, not one line per stage. Each stage's edge is a stub that merges onto the trunk at a junction dot (write stubs dashed, no arrowhead; read stubs solid, arrowhead at the consumer). The trunk arrowhead alone touches the table. Same-trunk edges may share segments and cells; crossings with other lines are still hops.
- **Reads above writes (operator, 2026-11-08).** On a table's right side the solid read arrow sits above the dashed write arrow, for trunks and plain slots alike.
- **Labels at the entry (operator, 2026-11-08).** Each arrow's source name sits just before the node the arrow enters, anchored so the text grows away from that node (end-anchor entering a left border, start-anchor entering a right or top border; two flows into one stage top stagger vertically). A write stub keeps its label on its longest run; the trunk arrow carries an italic comma list of its stage names beside the junction.
- **Inspect the PNG with a browser engine.** ImageMagick's SVG text rendering washes out white-halo labels (`paint-order` unsupported); screenshot the SVG with headless Edge/Chrome at canvas size for the verification pass.
- **Colored pair trunk (operator, 2026-11-08, supersedes the neutral trunk where a hand-laid generator draws it).** The table's one inbound and one outbound line are a PAIR, each drawn end-to-end in the table's own colour: inbound solid, outbound dashed. Never collapse the shared trunk into one neutral/solid line with coloured stubs - the reader must be able to trace one table's pair by colour alone. Parallel trunks are staggered a few px per table (exit y, vertical x, horizontal y, rise x) so same-trunk lines stay distinct.
- **Branch after a channel, collapse at the destination.** A table's outbound line leaves the table, drops into its own channel x, runs in an empty horizontal band, fans onto the shared fan-x, then collapses into a single destination port. Branching happens in the channel x-range, never at the table edge and never as a multi-line fan into one port.
- Every arrow enters a workflow node through its right side, so the source name can sit above the arrow.
- **Labels.** Each arrow is labelled with its source node's name, in a darker shade of that node's fill, placed on the arrow's longest straight segment.
- **Minimum turns.** Route to the fewest right-angle turns; crossing another line is allowed.

## Verification gate (required before reporting a diagram as done)

1. Render to PNG at the canvas size, then open the PNG and inspect it. A render that was not viewed does not count.
2. Check the image against the layout contract and routing rules. Report each failure by its location (node or edge id), not as a general impression.
3. Record the bend count per edge and whether any line crosses a box or label.
4. Check the table column order against the entity model's instantiation order.
5. If any check fails, fix the source and re-render. Do not ship a diagram with a known overlap.

## Proven renderer (use this before writing a new one)

`scripts/render_functional_lanes.py` in the RL V2 repo implements the layout contract and routing rules above. Reuse it for any architecture or functional diagram. Parameters that passed on the RL V2 lanes diagram (34 edges, 0 overlaps, 0 line-through-box, 0 labels on boxes):

- 20 px grid; nodes and ports snap to it.
- A* over orthogonal moves. Bend cost 50; a step onto a cell another edge holds costs 2000; a unit segment already used by another edge is a hard block (an edge that cannot avoid it fails and is reported).
- Ports spread along a node side (0, +1, -1, +2, -2 cells) so edges leaving one side do not share a cell.
- Read = solid, arrowhead at the stage. Write = dashed, arrowhead at the table. Stage-to-stage handoff = solid, bold. Inferred edges get `[inferred]` appended to the label.
- Table fills are per table (pastel, one colour per entity); stage fills share one blue; external actors are dashed gold.
- Titles sit in a header band above the nodes.

Gate commands: `--validate` (source well-formed, table order equals the entity order), `--check` (overlap, through-box, label-on-box, bend statistics), then render to PNG and inspect it. Crossings are reported, not gated; read them on the image. The dashed-write and arrowhead checks must be measured from the routes, not assumed.

Second proven renderer (operator, 2026-11-08, story project): a hand-laid-out SVG generator - fixed lane frame rects, table boxes with attribute rows, nodes with reads/writes lines, explicit waypoint paths with junction dots and white-haloed labels (`stroke="#ffffff" stroke-width="3" paint-order="stroke"`). Live at `.tmp/lanes-svg-generator.md` in the story project. Use when the A* renderer is unavailable; the same verification gate applies.

## Toolchain on this box (operator, 2026-11-08)

- `dot.exe` is NOT installed; Graphviz and pycallgraph's GraphvizOutput are unusable. pycallgraph2 also fails on torch-importing modules (AttributeError on `_VariableFunctionsClass.__file__`) - use static import scans + `__pycache__` records instead.
- PlantUML + ELK works: the installed `plantuml.jar` (1.2026.9) bundles ELK compiled for Java 17, but only JRE 11 is present, so use `plantuml-1.2024.6.jar` (ELK runs on JRE 11) until a JDK 17 lands: `java -jar plantuml-1.2024.6.jar -Playout=elk -tpng`.
- Class-body syntax (`class "X" as X { text -- text }`) is the only multi-compartment form that parses; `card`/`component` bodies with free text do not.
- Mermaid lanes: `flowchart LR` with per-subgraph `direction TB` gives architecture-column + lane layout that no single-direction engine supports.
- SVG -> PNG: ImageMagick's MSVG renderer is unreliable (drops dashes, distorts paths). Use Edge headless: `msedge --headless --disable-gpu --window-size=W,H --screenshot=out.png file:///path.svg`.

## Storage

- Source files live beside the spec they illustrate, in `docs/<area>/`, and are committed.
- The PNG lives beside its source, with the same base name.
- Scratch renders go to `.tmp/`.

## Routing for other skills

Any skill that needs a diagram loads this skill first, then applies its own content rules. The content skill decides what the diagram shows; this skill decides how it is drawn and checked.
