/* Live Calc: renders ```calc blocks with the Python functions in 13-Scripts/ (calc_server.py).
   One Python process per Obsidian session; it reloads 13-Scripts/*.py when they change. */
const { Plugin, MarkdownRenderer, Notice } = require("obsidian");
const { spawn } = require("child_process");
const path = require("path");

const CFG = {
  python: "python",                       // interpreter on PATH (needs astropy and the dvmdl checkout)
  server: path.join("13-Scripts", "calc_server.py"),
  timeoutMs: 60000,
};

module.exports = class LiveCalc extends Plugin {
  onload() {
    this.pending = new Map();
    this.seq = 0;
    this.buf = "";
    this.registerMarkdownCodeBlockProcessor("calc", async (src, el, ctx) => {
      el.addClass("live-calc");
      const wait = el.createDiv({ cls: "live-calc-wait", text: "calculating…" });
      let md;
      try { md = await this.run(src); }
      catch (e) { md = "> [!error] Live Calc\n> " + String(e.message || e); }
      wait.remove();
      await MarkdownRenderer.render(this.app, md, el, ctx.sourcePath, this);
    });
    this.addCommand({
      id: "restart",
      name: "Restart calculator (Python)",
      callback: () => { this.stop(); this.rerender(); new Notice("Live Calc restarted"); },
    });
    this.addCommand({ id: "rerender", name: "Recalculate open notes", callback: () => this.rerender() });
  }

  onunload() { this.stop(); }

  rerender() {
    this.app.workspace.getLeavesOfType("markdown").forEach((l) => {
      const v = l.view;
      if (v.previewMode) v.previewMode.rerender(true);
      if (v.editor && v.editor.cm) v.editor.cm.dispatch({});     // live preview: re-run block widgets
    });
  }

  start() {
    const base = this.app.vault.adapter.getBasePath();
    const p = spawn(CFG.python, ["-u", path.join(base, CFG.server)], { cwd: base, windowsHide: true });
    p.stdout.setEncoding("utf8");
    p.stdout.on("data", (d) => {
      this.buf += d;
      let i;
      while ((i = this.buf.indexOf("\n")) >= 0) {
        const line = this.buf.slice(0, i); this.buf = this.buf.slice(i + 1);
        try {
          const r = JSON.parse(line);
          const job = this.pending.get(r.id);
          if (job) { clearTimeout(job.timer); this.pending.delete(r.id); job.resolve(r.md); }
        } catch (e) { /* not a reply */ }
      }
    });
    p.stderr.on("data", (d) => console.warn("[live-calc]", String(d)));
    const fail = (why) => {
      for (const job of this.pending.values()) { clearTimeout(job.timer); job.reject(new Error(why)); }
      this.pending.clear();
      if (this.proc === p) this.proc = null;
    };
    p.on("error", (e) => fail(`cannot start ${CFG.python}: ${e.message}`));
    p.on("exit", (code) => fail(`calculator stopped (exit ${code}); see the developer console`));
    this.proc = p;
    this.buf = "";
  }

  stop() {
    if (this.proc) { const p = this.proc; this.proc = null; p.kill(); }
  }

  run(src) {
    if (!this.proc) this.start();
    const id = ++this.seq;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => { this.pending.delete(id); reject(new Error("timed out")); }, CFG.timeoutMs);
      this.pending.set(id, { resolve, reject, timer });
      this.proc.stdin.write(JSON.stringify({ id, src }) + "\n");
    });
  }
};
