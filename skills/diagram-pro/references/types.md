# Diagram types

Each type has a short code. Default tool is Mermaid with the ELK layout (orthogonal edges, see SKILL.md). Keep to one main direction, at most 12 nodes. Swimlane and ER work best as straight chains: avoid steps that go back to an earlier lane.

## Group A: architecture

| Code | Tool and layout |
|---|---|
| `layered` | `flowchart TB`, one `subgraph` per tier (client, gateway, logic, data, infra). Short arrows between tiers. |
| `block` | `flowchart LR`, a dashed `subgraph` for the VPC, columns: ingress, services, async or third-party. |
| `cloud` | `flowchart LR`, nested `subgraph`s Region > VPC > Subnet (public and private in different roles). Internet outside the border. `architecture-beta` if icons are wanted. |
| `flow` | `flowchart LR`: sources, ingestion, queue, processing, storage, serving. Queue is a pill, `([Queue])`. |
| `seq` | `sequenceDiagram`. At most 6 participants and 12 messages. Number the messages. |
| `c4` | `flowchart` with a dashed system boundary, person on top, external systems grey. One C4 level per image. `C4Container` only if requested. |
| `mesh` | `flowchart` with a namespace/cluster `subgraph`; hexagon nodes `{{ }}`; at most 14 nodes. |
| `sketch` | Whiteboard feel. D2 `--sketch` if installed; else Mermaid with `look: handDrawn`. At most 8 nodes. |
| `iso` | Hand-written SVG, see below. |

## Group B: UML

| Code | Tool and layout |
|---|---|
| `class` | `classDiagram`. Relationships with multiplicity (`1 -- *`). |
| `er` | `erDiagram` (crow's foot). Mark PK and FK. |
| `deploy` | `flowchart LR` with one `subgraph` per node (server) and components inside. Protocol labels on edges. |
| `state` | `stateDiagram-v2`. Start and end markers, events on transitions. No crossing lines. |
| `activity` | `flowchart TD`: round start and end, diamond decisions, bars for fork and join (use narrow rectangles). |

## Group C: domain and process

| Code | Tool and layout |
|---|---|
| `swim` | `flowchart LR`, one `subgraph` per lane; steps flow left to right; cross lanes only with an arrow. |
| `bpmn` | Hand-written SVG, see below. |
| `event` | Hand-written SVG, see below. |

## Group D: quantity and hierarchy

| Code | Tool and layout |
|---|---|
| `sankey` | `sankey-beta`; widths proportional to the values; totals in equals totals out. On the dark theme add `sankeyCss` from `theme.js` next to the SVG, otherwise the links render black. |
| `tree` | `flowchart TD`, siblings on the same level, equal width. |
| `volume` | `sankey-beta` with a rate (for example GB/s) on every link. |

## Group E: security and network

| Code | Tool and layout |
|---|---|
| `zone` | `flowchart LR`, a dashed `subgraph` per zone (Internet, DMZ, internal). Firewalls are hexagons `{{ }}` in the `fw` class, placed between zones. IDS/IPS at the end of the path. |
| `threat` | Hand-written SVG, see below. |
| `rack` | Hand-written SVG, see below. |

## Hand-written SVG fallback (iso, rack, event, threat, bpmn)

Common rules: `viewBox` 400 wide, 8 px grid, orthogonal lines that stop at box edges, nothing crosses a box or a label, text must fit inside its box (width = max(name chars x 8, description chars x 7) + 32), write the coordinates of every node before drawing.

- **iso**: three stacked isometric slabs (frontend, services, data), each a 2:1 diamond with two thin side faces, drawn bottom first. Two cubes on each slab. Labels on the right, at most 8 callouts.
- **rack**: one cabinet frame, each U slot 24 px high, U numbers on the left, devices fill their slots (2U = 44 px), callouts on the right with dashed leader lines.
- **event**: sticky notes on a horizontal time line. Colours by kind: command blue, aggregate purple, event amber, read model green, external grey. Each note shows its kind in small text and its name below.
- **threat**: nested dashed red trust boundaries (Internet > DMZ > VPC > internal). Red circle badges with a single STRIDE letter on data flows that cross a boundary, plus a legend.
- **bpmn**: start = thin circle, task = rounded rectangle, gateway = diamond with X or +, end = thick circle. Standard flows only.
