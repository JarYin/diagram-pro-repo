---
name: diagram-pro
description: Command-style skill. Use only when the user types /diagram or explicitly asks for diagram-pro. Builds consistent, professional system diagrams (layered, cloud, sequence, C4, UML, sankey, network zones and more) using Mermaid with a fixed theme, optional flow/step animation. Never trigger automatically.
license: MIT
---

# /diagram — professional diagrams without hand-placed coordinates

Run only when the user invokes `/diagram` or names this skill. Do not use it for general questions.
Goal: save tokens and avoid messy output. Write short diagram code and let a layout engine place things.

## Command

```
/diagram <type> "<subject>" [--animate flow|step] [--format widget|html|mermaid]
/diagram list
```

- `list` prints the type table from `references/types.md` and stops. No diagram is built.
- No `<type>`: pick the single best type and say why in one line.
- `--format widget` (default in claude.ai chat when a widget tool exists), `html` (one self-contained file), `mermaid` (source only, for editing).
- Ask at most one clarifying question, and only if required information is missing.

## Steps

1. Pick the type (see `references/types.md` for code → tool routing).
2. List nodes, edges and groups as short phrases first. More than 12 nodes: split into an overview plus detail diagrams.
3. Write the diagram source (Mermaid by default) and append the theme `classDef` lines from `assets/theme.js`.
4. If `--animate` is set, add `assets/animate.js` (see below).
5. Run the checklist, deliver, then summarise in 1–2 lines. Do not describe what is visible in the picture.
   If you could not render or view the result yourself, say so instead of claiming it looks right.

## Tool routing (summary)

- **Mermaid (default):** seq, er, class, state, sankey, volume, layered, block, flow, cloud, zone, swim, tree, mesh, c4, deploy, activity.
- **D2 or similar (only if installed, never ask the user to install):** sketch.
- **Hand-written SVG (fallback, only 5 types):** iso, rack, event, threat, bpmn. Rules are in `references/types.md`.

## Theme

Dark theme tokens (one colour = one role; max 3 accent colours per image plus grey; add a one-line legend when colour carries meaning):

| Role | Colour |
|---|---|
| Background / group / border | `#0B1220` / `#131C31` / `#2A3A5C` |
| Text / muted text | `#E6EDF7` / `#8FA3C4` |
| Client | `#4C8DFF` |
| Service | `#A78BFA` |
| Data | `#2DD4BF` |
| Queue, DMZ, warning | `#FBBF24` |
| Security, error | `#F87171` |
| Neutral structure | `#5B6F93` |

`assets/theme.js` exports the Mermaid init config (`mermaidConfig`) and the `classDef` block (`classDefs`). Copy them as-is. Do not change `fontFamily` or `fontSize`: Mermaid uses them to measure text.

**Edge routing (important).** Do not set `curve: 'step'`: it makes arrowheads point sideways into nodes and kinks every edge. Instead load the ELK layout for orthogonal edges:
`const elk = await enableElk(mermaid); mermaid.initialize(elk ? elkConfig : mermaidConfig);` then call `squareCorners(host)` on the rendered SVG to turn ELK's rounded bends into sharp right angles. This covers flowchart, state, class and ER. If ELK cannot load, `mermaidConfig` falls back to straight `linear` edges. For `er`, keep the model a chain (A - B - C - D) so every line is straight; branches get one right-angle jog.
For `sketch` (`look: handDrawn`) edges are wobbly curves, so also call `straightenEdges(host)` after `squareCorners`. Do not put back-edges in a sketch: the loop tangles the layout.
For sankey on the dark theme, also add `sankeyCss`.
Use classes: `cl` client, `sv` service, `db` data, `dm` DMZ/queue, `fw` security, `gw` neutral. Style subgraphs with dashed borders in the role colour.

## Animation (`--animate`)

Works only for Mermaid flowchart-based types. For other types, say it is unsupported and deliver the still image.
`assets/animate.js` exports `animate(host, options)`:

- **flow**: dashed edges flow in the direction of traffic and a packet dot loops over every edge.
- **step**: build-up. Only the first node is visible; each "Next" reveals one edge, its target node and the cluster around it, and a dot travels along the new edge once. Controls: previous, next, auto, reset; caption under the diagram.
- `--animate` with no value: show both with a mode switch (default flow).
- Pass `options.desc = { "<node label>": "<short caption>" }` for step captions, written in the user's language, from the topic they gave.
- Honour `prefers-reduced-motion`: start paused.

In a chat widget or single HTML file you cannot import local files: read `assets/theme.js` and `assets/animate.js` and inline them in the page.

## Layout rules

- One main direction (LR or TB) for the whole diagram. Short node names (about 14 characters or fewer). Sentence case.
- Non-physical groups (zones, VPC, lanes) are `subgraph`s with dashed borders.
- Edge labels at most 2 words, and only when the meaning is not obvious.
- Wrap `mermaid.render` in try/catch and show the error text instead of an empty box.

## Checklist before delivering

1. Source passes Mermaid syntax; every role used has a `classDef`.
2. At most 3 accent colours, no clashing meanings, legend if colour means something.
3. Fallback SVG only: no lines through boxes or labels, text fits inside boxes, everything inside the viewBox.
4. Be honest about anything you could not verify (rendering, icons, 3D).

## Icons (optional)

Use one icon set for the whole image. Tabler Icons (outline, MIT) for generic icons, Simple Icons for technology logos, official vendor sets for cloud icons. Check each licence and trademark terms before use. Do not download assets inside a chat session.
