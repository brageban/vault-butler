# Active Node Glow

Desktop-only. Draws a soft glow on the graph node of the open note, and 2-3 ripples from it when the open note changes. Works in the core Graph view, the local graph, and Extended Graph (same renderer). Does not edit `graph.json`.

## Tune
Edit the `CFG` block at the top of `main.js`, then reload (Ctrl+R).

| Setting | Effect |
|---|---|
| `colour` | `null` = purple of the active node (theme `--graph-node-focused`); or e.g. `"#ffcc00"` |
| `glowRadiusMult`, `glowAlpha` | Glow size (× dot radius) and peak opacity |
| `rippleCount`, `rippleDelayMs` | Rings per switch, gap between them |
| `rippleDurationMs` | Speed: lower is faster |
| `hoverLabels`, `labelFadeMs`, `labelFontPx`, `labelWords`, `labelAlpha`, `labelMaxChars` | Neighbour titles on hover: fade time, size, first N words, opacity, max length |
| `rippleMaxMult`, `rippleLineWidth` | Final ring size (× dot radius), line width in px |

## How it works
A transparent `<canvas>` is placed over the graph. Each frame it reads the node from `view.renderer.nodes` (the entry whose `id` is the note path) and its screen position from `node.circle.getGlobalPosition()`, so it follows pan, zoom and force movement.

## If Obsidian changes its internal graph API
Internals used: `view.renderer.interactiveEl`, `renderer.nodes[].id / .circle / .color.rgb`, `renderer.getHighlightNode()`, `node.forward / .reverse / .text`, `circle.getGlobalPosition()` and `getBounds()`. If any is missing or renamed, errors are caught and the plugin silently draws nothing; the graph is unaffected. Likely partial failures:
- No `node.color.rgb`: falls back to `fallbackColour` (purple).
- `circle` missing or moved: no glow or ripples.
- `interactiveEl` renamed: no overlay is created.
