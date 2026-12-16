---
name: excalidraw-diagram
description: "Emit editable diagrams as standard .excalidraw JSON (element schema, binding, layout, validation) for a hand-off previewed in the app. For real report diagrams use docs-diagram; for quick text diagrams use plantuml-ascii."
tags: [3. Documents, vm, KEEP, imported]
---

# Excalidraw Diagram — standard .excalidraw JSON only

## How a call travels (the one route)

The route is law: `system/TOOL_CRIB.md` §0 (live: gate `channels/channel_law`).

- **Typed work** goes through the MCP gate: `tools_find` → `tools_help` → `tools_run` (id, e.g.
  `bin.pw-run`). Every script that lands in `bin/` or `tools/` is registered automatically.
- **Free-form shell** goes direct by job class: `ws_exec` for structured/bulk, `om-ssh` for
  root, interactive or huge stdin. The gate never proxies an arbitrary command.
- **Device work** goes through `device_queue` — the VM never dials the phone.

Emit one portable `.excalidraw` file: plain JSON, no Markdown wrapper, no
frontmatter, no animation metadata. The recipient opens and edits it.

## Where it runs here

- **Device (scratch only):** draft content / a throwaway generator; nothing
  rendered or installed here. **VM (`$HQ_ROOT`):** file of
  record lives here (or its target repo); write via `ws_exec --script`, validate
  on the VM. Preview = open the file in the app (`minis://workspace/...`).
- **No installs/clones on the device**, and no third-party web editor (below).

## Which diagram tool here — decide first

Pick the tool by who consumes the output, not by habit:

| Need | Tool here | Output |
|---|---|---|
| Real diagram inside a doc/report (PDF/SVG/PNG, printed or embedded) | VM skill `docs-diagram` | Typst + CeTZ, offline, `the docs-diagram skill (its render_diagram.py)`, SVG/PDF/PNG. Nothing installs on the device. |
| Quick text / sequence diagram readable in a terminal, PR or chat | VM skill `plantuml-ascii` | PlantUML `-utxt` ASCII art, installed on the VM only, run through the gate door. |
| Editable hand-off: recipient must open, move boxes and re-export | **This skill** | `.excalidraw` JSON file; preview by opening the file in the app (`minis://workspace/...` link). No external site. |

If the result must be embedded in a report, stop and use `docs-diagram`
instead — an `.excalidraw` file cannot be embedded as-is.

## Hard rules

- Never `brew`/`apt-get`/`wget` a renderer, and never clone or install anything
  to "test" the output. Validate the JSON on the VM (Validation below); that
  is the test.
- Never open a third-party web editor (or an animation site) and upload/drag
  the file there. The file is the deliverable; the recipient's own
  Excalidraw is their business.
- One mode only: standard `.excalidraw`. No Obsidian Markdown wrapper, no
  `customData.animate` fields, no trigger-word modes.

## Workflow

1. Name the concepts, hierarchy and relations. 2. Choose the type (below).
3. Lay out per the rules below, emit elements. 4. Validate on the VM, then
hand over path + how to open it. Claim only "valid JSON, schema checked" —
never "renders in an editor" unless someone actually opened it.

Types: flowchart (steps in order) · mind map (centre, radiating) · hierarchy
(levels top-down) · relationship (labelled connectors) · comparison (parallel
columns, same rows = same criteria) · timeline (one axis, in order) · matrix
(axes = dimensions) · freeform (free placement, no overlaps).

## File envelope (exact)

```json
{
  "type": "excalidraw",
  "version": 2,
  "source": "https://excalidraw.com",
  "elements": [ "..." ],
  "appState": { "gridSize": null, "viewBackgroundColor": "#ffffff" },
  "files": {}
}
```

File name: `<topic>.<diagram>.excalidraw` (ASCII-safe).

## Element schema (all elements)

Every element carries these fields. Do **not** add `frameId`, `index`,
`versionNonce` or `rawText` — they break strict importers. `boundElements`
is `null` (not `[]`) unless the element really has bindings, and `updated`
is `1` (not a timestamp).

```json
{
  "id": "unique-id",
  "type": "rectangle",
  "x": 100, "y": 100, "width": 200, "height": 50,
  "angle": 0,
  "strokeColor": "#1e1e1e",
  "backgroundColor": "transparent",
  "fillStyle": "solid",
  "strokeWidth": 2,
  "strokeStyle": "solid",
  "roughness": 1,
  "opacity": 100,
  "groupIds": [],
  "roundness": { "type": 3 },
  "seed": 123456789,
  "version": 1,
  "isDeleted": false,
  "boundElements": null,
  "updated": 1,
  "link": null,
  "locked": false
}
```

- `type`: `rectangle | ellipse | diamond | text | arrow | line`.
- `strokeStyle`: `solid` (default) | `dashed` (optional/async) | `dotted`.
  `roundness` `{ "type": 3 }` = full (default). `fillStyle`: use `solid`.
  Vary `seed` per element so strokes differ.

### Text elements (extra fields)

```json
{
  "text": "Display text",
  "fontSize": 20,
  "fontFamily": 5,
  "textAlign": "center",
  "verticalAlign": "middle",
  "containerId": null,
  "originalText": "Display text",
  "autoResize": true,
  "lineHeight": 1.25
}
```

`fontFamily: 5` is Excalifont (the hand-drawn face); 1 Virgil, 2 Helvetica,
3 Cascadia, 4 Assistant also exist — use 5 unless the file must match a
house style.

### Text inside a shape (binding, preferred for boxed labels)

A standalone text element does not move with its box. For a labelled box,
bind instead of floating text near it:

```json
{ "id": "box-1", "type": "rectangle", "boundElements": [{ "id": "box-1-text", "type": "text" }] }
{ "id": "box-1-text", "type": "text", "containerId": "box-1", "text": "Label" }
```

## Arrow binding

Connect arrows to shapes by binding, not by eyeballing coordinates — bound
arrows follow the box when the recipient drags it:

```json
{
  "type": "arrow",
  "x": 300, "y": 140, "width": 100, "height": 0,
  "points": [[0, 0], [100, 0]],
  "startArrowhead": null,
  "endArrowhead": "arrow",
  "startBinding": { "elementId": "source-shape-id", "focus": 0, "gap": 5 },
  "endBinding":   { "elementId": "target-shape-id", "focus": 0, "gap": 5 }
}
```

`points` are relative to the arrow's own `x`/`y`. Keep the arrow's width/
height consistent with the end point. Labels on arrows: short standalone
`text` elements (long labels overflow short arrows — shorten the label or
lengthen the arrow).

## Layout rules

- Canvas: keep everything within roughly **0–1200 × 0–800**, with **50–80px
  padding** inside the edges. Origin is top-left (0,0).
- Minimum labelled shape: **120×60px**. Gap between neighbours: at least
  **20–30px** — check before placing each element.
- Title centred over the whole diagram width (compute from the diagram's
  left/right extent), not pinned to x=0.
- One visual language per file: fill colour = category (palette below),
  stroke = structure. Do not encode meaning in colour alone.

## Text measurement & sizes

Standalone text is positioned by its **left edge**, not its centre. Estimate
width, then centre by hand:

```
estimatedWidth = len(text) * fontSize * 0.5     (CJK characters: factor 1.0)
x = centerX - estimatedWidth / 2
```

Font-size floors (below these the diagram is unreadable at normal zoom):
title 20–28px (min 20), subtitle 18–20px, body/labels 16–18px (min 16),
secondary notes 14px only. **Never below 14px.** `lineHeight: 1.25` on all
text. No emoji in diagram text — mark emphasis with colour or shape.

## Colour palette

Text (`strokeColor`): title `#1e40af`, subtitle/connectors `#3b82f6`, body
`#374151`, emphasis `#f59e0b`. On white, text must be no lighter than
`#757575`; on a light fill use a dark variant (e.g. `#15803d` on light green,
not `#22c55e`). Avoid `#b0b0b0`/`#999` text on white.

Shape fills (`backgroundColor`, `fillStyle: "solid"`): `#a5d8ff` input/main,
`#b2f2bb` success/output, `#ffd8a8` warning/pending/external, `#d0bfff`
processing/middleware, `#ffc9c9` error/critical, `#fff3bf` note/decision,
`#c3fae8` storage/data.

Large background zones for layered diagrams: `#dbe4ff` (frontend),
`#e5dbff` (logic), `#d3f9d8` (data/tools) with `opacity: 30`.

## Validation check (run on the VM before hand-over)

1. `python3 -m json.tool <file>.excalidraw > /dev/null` — parses, no trailing
   commas, quotes escaped.
2. Every `id` unique; every `boundElements[].id` and every
   `containerId`/`startBinding.elementId`/`endBinding.elementId` references
   an element that exists; text bound to a container has that container's id.
3. Required fields present on every element (schema above); no `frameId`,
   `index`, `versionNonce`, `rawText`; `boundElements` never `[]` where
   `null` is meant; `updated` is `1`.
4. Geometry: all elements inside the padded canvas, no pair of shapes
   overlapping (≥20px gaps), no fontSize < 14, canvas extremes cover the
   title-centring maths.
5. Report honestly: byte size, element count, and "JSON/schema validated on
   the VM" — not "opened in Excalidraw" unless someone actually opened it.

## Hand-over message

State: file path, type chosen + why (one line), element count, validation
result, how to open it (`minis://workspace/...` once synced). Offer edits.
