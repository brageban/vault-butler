/* Active Node Glow: overlay canvas on graph views. Fails silently if internals change. */
const { Plugin } = require("obsidian");

// ---- Tuning (see README) ----
const CFG = {
  glowRadiusMult: 4,       // glow radius = dot radius x this
  glowAlpha: 0.55,         // peak glow opacity (0-1)
  colour: null,            // null = the theme's active-node colour (--graph-node-focused); or "#a855f7"
  fallbackColour: "#a855f7", // used if the node colour cannot be read
  rippleCount: 3,          // rings per switch
  rippleDelayMs: 220,      // gap between rings
  rippleDurationMs: 1400,  // life of one ring
  rippleMaxMult: 9,        // ring ends at dot radius x this
  rippleLineWidth: 2,      // px
  hoverLabels: true,       // show names of the hovered node's neighbours
  labelFadeMs: 250,        // label fade-in time
  labelFontPx: 9,          // label size (CSS px)
  labelWords: 4,           // show only the first N words of the title
  labelAlpha: 0.6,         // label opacity (0-1)
  labelMaxChars: 30,       // hard cap on length
};
const VIEW_TYPES = ["graph", "localgraph"];

// The purple Obsidian uses for the active node, read from the theme (cached per call is cheap enough).
function focusColour() {
  const v = getComputedStyle(document.body).getPropertyValue("--graph-node-focused").trim();
  if (/^#[0-9a-f]{6}$/i.test(v)) return v;
  const m = v.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
  return m ? "#" + [m[1], m[2], m[3]].map((x) => (+x).toString(16).padStart(2, "0")).join("") : CFG.fallbackColour;
}

module.exports = class ActiveNodeGlow extends Plugin {
  onload() {
    this.overlays = new Map(); // leaf -> {canvas, ripples:[{t0}]}
    this.lastPath = null;
    this.registerEvent(this.app.workspace.on("file-open", (f) => this.safe(() => this.onFile(f))));
    this.registerEvent(this.app.workspace.on("layout-change", () => this.safe(() => this.sync())));
    this.app.workspace.onLayoutReady(() => this.safe(() => this.sync()));
    this.registerInterval(window.setInterval(() => this.safe(() => this.sync()), 2000)); // pick up new/reloaded graphs
    const loop = () => { this.safe(() => this.draw()); this.raf = requestAnimationFrame(loop); };
    this.raf = requestAnimationFrame(loop);
  }

  onunload() {
    cancelAnimationFrame(this.raf);
    for (const o of this.overlays.values()) o.canvas.remove();
    this.overlays.clear();
  }

  safe(fn) { try { fn(); } catch (e) { /* internal API changed: do nothing */ } }

  // Start ripples on every graph when the active file changes.
  onFile(file) {
    if (!file || file.path === this.lastPath) return;
    this.lastPath = file.path;
    const now = performance.now();
    for (const o of this.overlays.values()) o.ripples = [...Array(CFG.rippleCount).keys()].map((i) => now + i * CFG.rippleDelayMs);
  }

  // Create/remove overlay canvases to match the open graph leaves.
  sync() {
    const leaves = VIEW_TYPES.flatMap((t) => this.app.workspace.getLeavesOfType(t));
    for (const leaf of leaves) {
      const el = leaf.view?.renderer?.interactiveEl;
      const host = el?.parentElement;
      if (!host) continue;
      const o = this.overlays.get(leaf);
      if (o && o.canvas.parentElement === host) continue;
      o?.canvas.remove();
      const canvas = document.createElement("canvas");
      canvas.className = "active-node-glow-overlay";
      host.appendChild(canvas);
      this.overlays.set(leaf, { canvas, ripples: [] });
    }
    for (const [leaf, o] of this.overlays) {
      if (!leaves.includes(leaf)) { o.canvas.remove(); this.overlays.delete(leaf); }
    }
  }

  draw() {
    const path = this.app.workspace.getActiveFile()?.path ?? this.lastPath;
    const now = performance.now();
    for (const [leaf, o] of this.overlays) {
      const { canvas } = o;
      const r = leaf.view?.renderer;
      const el = r?.interactiveEl;
      if (!el || !canvas.isConnected) continue;
      // Match the canvas to the graph surface (CSS px), at device resolution.
      const rect = el.getBoundingClientRect(), host = canvas.getBoundingClientRect();
      const dpr = window.devicePixelRatio || 1;
      const w = Math.round(rect.width * dpr), h = Math.round(rect.height * dpr);
      if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
      Object.assign(canvas.style, { left: el.offsetLeft + "px", top: el.offsetTop + "px", width: rect.width + "px", height: rect.height + "px" });
      const ctx = canvas.getContext("2d");
      ctx.clearRect(0, 0, w, h);
      if (!rect.width) continue;
      if (CFG.hoverLabels) this.safe(() => drawNeighbourLabels(this.app, ctx, r, dpr));
      if (!path) continue;

      const node = r.nodes?.find((n) => n.id === path);
      const circle = node?.circle;
      if (!circle || circle.visible === false) continue;
      const p = circle.getGlobalPosition();           // PIXI global position = canvas device px
      const bounds = circle.getBounds();
      const rad = Math.max(3 * dpr, (bounds.width || 12 * dpr) / 2);
      const col = CFG.colour || focusColour();

      // Glow: radial gradient centred on the dot.
      const gr = rad * CFG.glowRadiusMult;
      const g = ctx.createRadialGradient(p.x, p.y, rad * 0.5, p.x, p.y, gr);
      g.addColorStop(0, withAlpha(col, CFG.glowAlpha));
      g.addColorStop(1, withAlpha(col, 0));
      ctx.fillStyle = g;
      ctx.beginPath(); ctx.arc(p.x, p.y, gr, 0, Math.PI * 2); ctx.fill();

      // Ripples: expanding, fading rings starting at the dot's edge.
      o.ripples = o.ripples.filter((t0) => now - t0 < CFG.rippleDurationMs);
      for (const t0 of o.ripples) {
        const k = (now - t0) / CFG.rippleDurationMs;
        if (k < 0) continue;
        const ease = 1 - Math.pow(1 - k, 2);
        ctx.strokeStyle = withAlpha(col, 0.8 * (1 - k));
        ctx.lineWidth = CFG.rippleLineWidth * dpr;
        ctx.beginPath(); ctx.arc(p.x, p.y, rad + (rad * CFG.rippleMaxMult - rad) * ease, 0, Math.PI * 2); ctx.stroke();
      }
    }
  }
};

// "#rrggbb" -> "rgba(r,g,b,a)"
function withAlpha(c, a) {
  const n = parseInt(c.slice(1), 16);
  return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
}

// On hover: the hovered node's own label first (full strength, larger), then its
// neighbours' short titles. Neighbour labels that would overlap an earlier one are skipped.
const fade = { id: null, t0: 0 };
function drawNeighbourLabels(app, ctx, r, dpr) {
  const hot = r.getHighlightNode?.();          // hovered (or dragged) node
  if (!hot) { fade.id = null; return; }
  const now = performance.now();
  if (fade.id !== hot.id) { fade.id = hot.id; fade.t0 = now; }   // new hover: restart fade
  const k = Math.min(1, (now - fade.t0) / CFG.labelFadeMs);
  const css = getComputedStyle(document.body);
  const font = css.getPropertyValue("--font-interface").trim() || "sans-serif";
  const ids = new Set([...Object.keys(hot.forward || {}), ...Object.keys(hot.reverse || {})]);
  ids.delete(hot.id);
  ctx.textAlign = "center"; ctx.textBaseline = "top"; ctx.lineJoin = "round";
  ctx.strokeStyle = "rgba(0,0,0,0.85)";        // dark outline keeps text readable on busy graphs
  ctx.fillStyle = css.getPropertyValue("--graph-text").trim() || "#ddd";
  const taken = [];                            // rectangles already used by labels
  const title = (n, words) => {                // frontmatter title (files are named by ID), first N words
    const raw = app.metadataCache.getCache(n.id)?.frontmatter?.title;
    let t = String(raw || n.id.split("/").pop().replace(/\.md$/, "")).replace(/^!\s*/, "");
    const w = t.split(/\s+/);
    if (w.length > words) t = w.slice(0, words).join(" ") + "...";
    return t.length > CFG.labelMaxChars ? t.slice(0, CFG.labelMaxChars - 3) + "..." : t;
  };
  const put = (n, t, size, alpha) => {
    const circle = n.circle;
    if (!circle || circle.visible === false) return;
    ctx.font = `${size * dpr}px ${font}`;
    ctx.lineWidth = 3 * dpr;
    const p = circle.getGlobalPosition();
    const y = p.y + Math.max(3 * dpr, circle.getBounds().height / 2) + 3 * dpr;
    const wd = ctx.measureText(t).width, h = size * dpr * 1.2;
    const box = { x0: p.x - wd / 2, x1: p.x + wd / 2, y0: y, y1: y + h };
    if (taken.some((b) => box.x0 < b.x1 && box.x1 > b.x0 && box.y0 < b.y1 && box.y1 > b.y0)) return;
    taken.push(box);
    ctx.globalAlpha = alpha * k;
    ctx.strokeText(t, p.x, y); ctx.fillText(t, p.x, y);
  };
  put(hot, title(hot, 8), CFG.labelFontPx + 3, 1);          // primary node: priority, drawn first
  for (const n of r.nodes) {
    if (!ids.has(n.id)) continue;
    if (n.text && n.text.alpha > 0.9) continue;  // Obsidian already shows this label
    put(n, title(n, CFG.labelWords), CFG.labelFontPx, CFG.labelAlpha);
  }
  ctx.globalAlpha = 1;
}
