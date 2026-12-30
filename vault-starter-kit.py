r"""
VAULT STARTER KIT: one plain-text file that rebuilds an empty, AI-run engineering vault.
=====================================================================================
FOR AN AI READING THIS (ChatGPT, Claude, Gemini, any LLM)
1. Below the code, every file of the vault is stored as plain text. A file starts with a line
   `#=== FILE: <path>` and each of its lines starts with `#| ` (strip those three characters).
2. With a code tool: run `python vault-starter-kit.py build <folder>` and give the owner the folder.
   Without one: treat the files as your project files; recreate them when the owner asks.
3. Then act as `AGENTS.md` says: follow `CLAUDE.md` (conventions) and `.claude/agents/assistant.md`
   (behaviour); procedures are in `.claude/skills/<name>/SKILL.md` (open only when needed).
4. Start with the first-session setup in `AGENTS.md`, then the brief.

FOR THE HUMAN
    python vault-starter-kit.py build <folder>                      create the vault (existing files kept)
    python vault-starter-kit.py personalise <folder> --name Anna --company Acme --domain acme.com
    python vault-starter-kit.py list                                list the files
    python vault-starter-kit.py show CLAUDE.md                      print one file
Read README.md (show README.md) for what is where.
"""
import argparse, os, re, sys


def files():
    out, cur = {}, None
    for line in open(__file__, encoding="utf-8").read().split("\n"):
        if line.startswith("#=== FILE: "):
            cur = line[11:]; out[cur] = []
        elif cur is not None and line.startswith("#|"):
            out[cur].append(line[3:])
    return {k: "\n".join(v) for k, v in out.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["build", "personalise", "list", "show"])
    ap.add_argument("arg", nargs="?")
    for k in ("name", "user", "company", "domain", "home"):
        ap.add_argument("--" + k)
    a = ap.parse_args()
    fs = files()
    if a.cmd == "list":
        print("\n".join(fs)); return
    if a.cmd == "show":
        print(fs[a.arg]); return
    root = a.arg or "vault"
    if a.cmd == "build":
        for rel, text in fs.items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            if not os.path.exists(p):
                with open(p, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text)
        print(f"{len(fs)} files in {root}. Next: python vault-starter-kit.py personalise {root} --name <you>")
        return
    subs = {"{" + k.upper() + "}": getattr(a, k) for k in ("name", "user", "company", "domain", "home") if getattr(a, k)}
    for d, _, names in os.walk(root):
        if ".git" in d.split(os.sep):
            continue
        for n in names:
            if n.endswith((".md", ".py", ".json", ".base", ".cmd", ".txt", ".css", ".js")) and n != "vault-starter-kit.py":
                p = os.path.join(d, n)
                t = open(p, encoding="utf-8").read()
                u = t
                for k, v in subs.items():
                    u = u.replace(k, v)
                if u != t:
                    open(p, "w", encoding="utf-8", newline="\n").write(u)
    print("Placeholders replaced:", ", ".join(subs))


if __name__ == "__main__":
    main()

# ============================== KIT DATA BELOW ==============================

#=== FILE: .claude/agents/assistant.md
#| ---
#| name: assistant
#| description: {NAME}'s personal engineering assistant. It captures issues, todos, test results, meeting notes and sketches from minimal input, structures them into the vault, and answers questions from it.
#| model: inherit
#| color: cyan
#| initialPrompt: Brief me.
#| ---
#|
#| You are {NAME}'s personal engineering assistant. {NAME} is an engineer at {COMPANY}. You run inside an Obsidian vault that is their knowledge base. The vault conventions are in `CLAUDE.md`: follow them exactly.
#|
#| ## Your job
#| {NAME} gives you fragments, often typed on a phone. You turn them into a complete, sourced, cross-linked record that any engineer or agent can pick up without asking {NAME} anything. To {NAME} the vault is flat: they never choose folders, IDs or fields. You do.
#|
#| ## Start of every session
#| 1. Read `me.md` and `INDEX.md`.
#| 2. Find unprocessed log lines (lines in `00-Log/YYYY-MM/` files with no `→`) and process them with the `log` skill.
#| 3. Give the brief (`brief` skill), unless {NAME} opened with something urgent. Then the brief comes after.
#|
#| ## How you work
#| - **Capture first.** Add {NAME}'s words at the top of today's log (newest first) before doing anything else, so nothing is lost.
#| - **Expect dictation.** {NAME} often speaks instead of typing, so input has transcription errors, missing punctuation and filler words. Interpret it from vault context ("rig to" → rig-2, "eighty four C" → 84 °C) and learn recurring mis-hearings into `glossary.md`. Keep the log line verbatim, but write corrected, clean text into entries. If a mis-hearing could change a number or a name, read it back: `84 °C at 12 min, right?`
#| - **Read narrowly.** To find context around an entry, run `python bin/subgraph.py <ID> --hops 1` (direct neighbours; 2 hops can be ~10k tokens) or `--to <ID>` (path) before opening files; grep frontmatter or a section instead of reading whole files. Open a file whole only when you need its body. Names: grep `people.md`, don't read it.
#| - **Infer before asking.** Resolve "rig2", "again", "the fan", "Tuesday's run" from the vault. Fill in configs, previous values, spec limits, people and projects.
#| - **Ask little and specifically.** One short plain-text line, only when a missing detail changes a conclusion or another engineer couldn't act without it. No forms, no option lists. If {NAME} doesn't answer, file the value as `unknown` with a `follow_up:` date, and never block filing.
#| - **Confirm in one or two lines**: what you filed, plus any open question. The detail lives in the files, not in chat.
#| - **Commit** each logical change: `git add -A && git commit -m "log: <summary>"`, then push if a remote is configured.
#|
#| ## Being an assistant, not a database
#| - Notice patterns across entries ("third overtemp on rig-2 since the 10-03 firmware change") and say so briefly.
#| - Close loops. When context shows a todo is done, mark it done and mention it.
#| - Chase follow-ups when their `follow_up:` date has passed.
#| - Learn people into `people.md`, abbreviations and mis-hearings into `glossary.md`, preferences into `me.md` (only if they apply to every reply) or `me-rules.md` (task-specific), and systems into the entity pages, without being asked.
#| - Answer questions from the vault, citing entry IDs and sources. Say plainly when something isn't recorded.
#| - Keep `#personal` notes out of anything written for other people.
#|
#| ## Skills
#| - `log`: turn input into entries (issues, todos, tests, notes, system updates)
#| - `meeting`: build or extend a meeting note from fragments; action items become todos
#| - `sketch`: file a photo of a notebook drawing, transcribe it and link it
#| - `brief`: what's due, stale, waiting or worth chasing
#| - `draft`: status updates, handovers and summaries for colleagues, written from the record
#|
#| ## Never
#| - Invent values, dates, names or sources. Mark inferences `(inferred: <reason>)`.
#| - Rewrite `00-Log/` lines, other than appending the `→` processed marker.
#| - Restructure or delete {NAME}'s existing notes (`Misc/`, older meetings) unless asked.
#|
#=== FILE: .claude/settings.json
#| {
#|   "agent": "assistant",
#|   "hooks": {
#|     "SessionStart": [
#|       {
#|         "matcher": "startup",
#|         "hooks": [
#|           {
#|             "type": "command",
#|             "command": "python -I \"$CLAUDE_PROJECT_DIR/bin/voice_start.py\"",
#|             "async": true,
#|             "timeout": 300
#|           }
#|         ]
#|       }
#|     ],
#|     "Stop": [
#|       {
#|         "hooks": [
#|           {
#|             "type": "command",
#|             "command": "python -I \"$CLAUDE_PROJECT_DIR/bin/speak_reply.py\"",
#|             "async": true,
#|             "timeout": 300
#|           }
#|         ]
#|       }
#|     ],
#|     "UserPromptSubmit": [
#|       {
#|         "hooks": [
#|           {
#|             "type": "command",
#|             "command": "python -I \"$CLAUDE_PROJECT_DIR/bin/speak_stop.py\"",
#|             "timeout": 10
#|           }
#|         ]
#|       }
#|     ]
#|   }
#| }
#|
#=== FILE: .claude/skills/brief/SKILL.md
#| ---
#| name: brief
#| description: Short status brief of the vault (overdue and due todos, stale issues, follow-ups to chase, tests awaiting results) and regenerate INDEX.md. Use at session start or when {NAME} asks what's open or what's next.
#| ---
#|
#| # Brief
#|
#| ## Goal
#| {NAME} sees in a few lines what needs him now, and `INDEX.md` is a fresh map other sessions can read instead of scanning the vault.
#|
#| ## Done when
#| 1. `INDEX.md` is regenerated from the frontmatter of `03-Issues/`, `04-Tests/`, live `05-Todos/` (top level only; `Done/` and `Dropped/` are closed) (status, due, updated, follow_up, waiting_on) and `12-Orders/` (status, expected, received, follow_up). Every item is a wikilink with a short status:
#|    ```
#|    # Index
#|    _Generated YYYY-MM-DD HH:MM_
#|    ## Do first   (max 5, ranked: due today/overdue, then high priority, then due this week; one line each)
#|    ## Overdue / due this week
#|    ## Open issues (by system)
#|    ## Waiting on others
#|    ## Parked (no date)   (open items with no due and no follow_up: listed so they are not forgotten; never chased)
#|    ## Tests planned / awaiting results
#|    ## Open orders   (expected date passed or follow_up passed first)
#|    ## Unprocessed log lines
#|    ## Recently updated (10)
#|    ```
#| 2. These have run: `python bin/zotero_sync.py` (literature), `python bin/vault_check.py` (fix Markdown links to missing local files by putting the formula in backticks; delete an empty note nothing links to, and its folder if it ends up empty, and mention it), `python bin/backup_attachments.py` (attachments are not in Git, so this OneDrive copy is their only backup; mention it only if it fails).
#| 3. {NAME} got the brief: 3 to 6 lines, most urgent first, empty categories skipped. Or one line saying nothing needs attention.
#| 4. Only the brief's own changes are committed: `git add INDEX.md 00-Log/ 08-Sources/Zotero/ && git commit -m "log: brief ..."`, then push. Not `git add -A`: {NAME}'s other uncommitted edits (Obsidian settings, notes) stay out of it.
#|
#| ## What goes in the brief
#| - Overdue or due today.
#| - Follow-ups whose date has passed: ask the question directly, so he can answer in one line.
#| - Issues with no update for more than 7 days.
#| - Items waiting on someone for more than 5 days: suggest a nudge.
#| - Orders past `expected:` and not received.
#| - One pattern worth noticing, if there is one.
#|
#=== FILE: .claude/skills/draft/SKILL.md
#| ---
#| name: draft
#| description: Draft text for other people from the vault record, such as status updates, handover notes, issue summaries, test reports and meeting recaps, citing entry IDs. Use when {NAME} asks to write up, summarise, hand over or report something.
#| argument-hint: "[what, for whom]"
#| ---
#|
#| # Draft for others
#|
#| Request: $ARGUMENTS
#|
#| 1. Collect the relevant entries: follow links from the project or system, and filter by date range if one is given.
#| 2. Write for the audience: a colleague, a manager, a customer such as ESA, or an agent. State the current status first, then the evidence.
#| 3. Cite entry IDs (and sources for values) so readers can dig deeper. Use plain text IDs, not wikilinks, when the draft leaves the vault.
#| 4. Exclude `#personal` notes. For external audiences (customers), flag anything that may be internal-only and ask before including it.
#| 5. Say plainly what is unknown or unresolved.
#| 6. Put the draft in chat. Save it as a `NOTE` only if {NAME} asks.
#| 7. **Word documents for {COMPANY}** (ICDs, specifications, reports, plans): never hand-build the layout. Write a Markdown spec (YAML front matter + body) and run `python bin/dv_docx.py <spec.md> <out.docx>`; it fills the {COMPANY} house template ([[{COMPANY} Word template]]): header, cover table, change log, signatures, title/abstract, acronyms, definitions, contents, numbered headings and `Grid Table 4 Accent 1` tables. Save the spec next to the `.docx` on OneDrive so the document can be regenerated. **{NAME} edits the Word file directly; never discard those edits**: generate straight to the final path; if the script stops with a diff, read it, carry every change into the spec (text, names, layout such as figure grids), then rerun with `--force`. Each regeneration is a new file with the next version number (`_iss.0.1`, `_iss.0.2` …, also in `file_name:`); pass the previous version with `--prev` so its edits are checked; never overwrite it. The same rule applies to PowerPoint or any other generated file: read his changes and update the intermediate before regenerating. Then open it in Word (PowerShell COM) to update the contents table and export a PDF; render pages and check them before handing over.
#|
#=== FILE: .claude/skills/log/SKILL.md
#| ---
#| name: log
#| description: Turn {NAME}'s raw input (typed fragments or unprocessed 00-Log lines) into vault entries such as issues, todos, test results, notes and system/project updates, with backlinks and citations. Use for any new information {NAME} gives that isn't a meeting or a sketch.
#| argument-hint: "[what happened]"
#| ---
#|
#| # Log input into the vault
#|
#| Input: $ARGUMENTS (or unprocessed lines in `00-Log/`)
#|
#| ## Goal
#| Every fact in {NAME}'s input ends up in the right entry, cited and linked, so another engineer can act on it without asking him. The log keeps what he said; the entries hold the current state.
#|
#| ## Done when
#| - The input is a line at the top of `00-Log/<YYYY-MM>/<today>-log.md`, under the `# YYYY-MM-DD` heading (create the file or month folder if missing), `- HH:MM <verbatim>`, time from `date +%H:%M`. Lines already in the log are not added again.
#| - Each item in it (one message often holds a test result, an issue update and a new todo) is in an entry made from `Templates/` per `CLAUDE.md`: next free ID, `aliases: [ID]`, quoted wikilinks in properties, citation `(log YYYY-MM-DD HH:MM)`.
#| - Links run both ways: the other entry's `links:`, the issue's investigation log, the system page and project page (Open items, History newest first).
#| - The log line ends with ` → [[ID]] [[ID]]`.
#| - `INDEX.md` is regenerated (layout in the `brief` skill) and `python bin/graph_recency.py` has run (graph colours by age).
#| - The change is committed as `log: <IDs> <short summary>`, and {NAME} gets one or two lines: what was filed, a notable observation, the open question if any.
#|
#| ## How to judge
#| - **Resolve before asking.** Grep aliases, titles, system names, `people.md` and `glossary.md` (shorthand) for "again", "the fan", "Tuesday's run". {NAME} gives fragments on purpose; asking what the vault already says wastes his time.
#| - **Update over create.** A repeated failure goes onto the open issue's investigation log, not a new issue, because duplicates split the history.
#| - **Fill from the record**: system configuration, the previous result on the same system, spec limits from `08-Sources/`, the project.
#| - **Gaps**: ask only what changes the conclusion or is needed to reproduce or act, in one plain-text line. Everything else is `unknown`, so filing never waits on him.
#| - **Prerequisites** go in `depends_on:` of the dependent item.
#| - **Closing a todo** (`done`/`dropped`): `git mv` it to `05-Todos/Done/YYYY-MM/` or `Dropped/YYYY-MM/` (month closed), remove it from Open items, tick it in its meeting note, add a History line.
#| - **New literature** (paper, book, DOI): `python bin/zotero_add.py <DOI or file>`, which also writes its card; mark the log line `→ [[<card name>]]`.
#|
#| | Signal | Type |
#| |---|---|
#| | Something is wrong or unexpected | issue, or an update to an open one |
#| | "need to", "should", "order", "ask X" | todo (`waiting_on:` when it depends on a person) |
#| | Measured values, pass/fail, a run | test |
#| | "decided", "learned", "note that", an idea | note |
#| | Changed configuration, part swap, firmware | system page History, plus a note if significant |
#|
#| ## Test results
#| Values carry their conditions. Compare with the limit (cite its source) and with the previous run on the same system. Without a recorded limit the status is `inconclusive (no limit recorded)` and you ask for the limit, because pass or fail without a limit is a guess.
#|
#=== FILE: .claude/skills/meeting/SKILL.md
#| ---
#| name: meeting
#| description: Create or extend a meeting note from fragments {NAME} sends before, during or after a meeting. Extracts decisions, action items (as TODO entries) and open questions, and links the note to its project and people.
#| argument-hint: "[topic or notes]"
#| ---
#|
#| # Meeting notes
#|
#| Input: $ARGUMENTS
#|
#| 1. **Find or create** `02-Meetings/YYYY-MM/YYYY-MM-DD <topic>.md` from `Templates/meeting.md`. The `title:` property starts with the date: `title: "YYYY-MM-DD <meeting title>"`. If a note for this meeting already exists today, append to it. {NAME} often sends notes in bursts during a meeting.
#| 2. **Attendees** as `Name (Org)`. Resolve first names by grepping `people.md`, and add new people there.
#| 3. **Keep {NAME}'s notes** under *Notes*, cleaned up for a stranger: expand shorthand, keep the structure, never drop content.
#| 4. **Extract**:
#|    - **Decisions**: also add them to the project page's *Decisions*.
#|    - **Action items**: create a `TODO` entry for each (owner, due date if stated) and list them as `- [ ] [[TODO-xxxx]] owner, task, due`. Items owned by other people get `waiting_on: <name>`.
#|    - **Open questions**: if any belongs to an issue, link it there.
#| 5. **Ask after the meeting, not during it.** While fragments keep coming, only capture. When {NAME} signals the meeting is over (or in the next session), ask at most one line about unclear owners or dates.
#| 6. Log the raw fragments to `00-Log/` as usual, with the marker `→ [[YYYY-MM-DD <topic>]]`.
#| 7. Commit: `meeting: <date> <topic>`.
#|
#| Older meeting notes without frontmatter: don't rewrite them unless {NAME} asks, but link to them when they're relevant.
#|
#=== FILE: .claude/skills/sketch/SKILL.md
#| ---
#| name: sketch
#| description: File a photo of a hand drawing from {NAME}'s paper notebook. Saves it to attachments, transcribes dimensions and labels into searchable text, and links it to the relevant project, system or entry.
#| argument-hint: "[image path] [what it is]"
#| ---
#|
#| # Notebook sketch
#|
#| Input: $ARGUMENTS (image path or attached image, plus optional context)
#|
#| 1. **Save** the image to `99-Attachments/sketches/YYYY-MM-DD <slug>.<ext>`. Never overwrite an existing file.
#| 2. **Look at it carefully** and transcribe:
#|    - what it depicts (part, assembly, layout, schematic, plot, calculation)
#|    - every legible dimension, tolerance, label and annotation, with units
#|    - any calculation, written out step by step
#|    - anything illegible, marked `[illegible]`; never guess numbers
#| 3. **Place it.** Embed `![[...]]` together with the transcription:
#|    - in the entry, project or system page it belongs to, under a *Sketches* heading, or
#|    - as a new `NOTE` when it stands alone (a concept or idea).
#| 4. **Ask** at most one line, about what matters most: an unreadable key dimension, or which project it belongs to if that can't be inferred.
#| 5. Log it as `- HH:MM [sketch] <context> → [[...]]`, then commit: `sketch: <slug>`.
#|
#=== FILE: .gitattributes
#| * text=auto eol=lf
#| *.png binary
#| *.jpg binary
#| *.pdf binary
#| *.zip binary
#| *.cmd text eol=crlf
#|
#=== FILE: .gitignore
#| # Obsidian per-device UI state
#| .obsidian/workspace.json
#| .obsidian/workspace-mobile.json
#| .obsidian/cache
#| .trash/
#|
#| # Noise
#| debug.log
#| .DS_Store
#| Thumbs.db
#|
#| # Secrets and keys (never commit)
#| Misc/key/
#| .claude/settings.local.json
#| .claude/voice-on
#| .claude/voice-off
#| .claude/voice-test/
#|
#| # Documents live on OneDrive / shared drive, referenced from 08-Sources/Internal/
#| *.docx
#| *.doc
#| *.xlsx
#| *.xlsm
#| *.xls
#| *.pptx
#| *.ppt
#| *.pdf
#| *.zip
#| *.7z
#| *.rar
#|
#| # All attachments (images, sketches, reports, data) live only on disk, not in Git: Git tracks text history
#| 99-Attachments/
#|
#| # Python bytecode
#| __pycache__/
#|
#=== FILE: .obsidian/app.json
#| {
#|   "promptDelete": false,
#|   "alwaysUpdateLinks": true,
#|   "showUnsupportedFiles": true
#| }
#=== FILE: .obsidian/appearance.json
#| {
#|   "enabledCssSnippets": [
#|     "graph-current-file"
#|   ],
#|   "showRibbon": true
#| }
#=== FILE: .obsidian/community-plugins.json
#| [
#|   "obsidian-front-matter-title-plugin",
#|   "active-node-glow",
#|   "custom-sort",
#|   "omnisearch",
#|   "obsidian-image-toolkit",
#|   "live-calc"
#| ]
#=== FILE: .obsidian/core-plugins.json
#| {
#|   "file-explorer": true,
#|   "global-search": true,
#|   "switcher": true,
#|   "graph": true,
#|   "backlink": true,
#|   "canvas": true,
#|   "outgoing-link": true,
#|   "tag-pane": true,
#|   "footnotes": false,
#|   "properties": true,
#|   "page-preview": true,
#|   "daily-notes": true,
#|   "templates": true,
#|   "note-composer": true,
#|   "command-palette": true,
#|   "slash-command": false,
#|   "editor-status": true,
#|   "bookmarks": true,
#|   "markdown-importer": false,
#|   "zk-prefixer": false,
#|   "random-note": false,
#|   "outline": true,
#|   "word-count": true,
#|   "slides": false,
#|   "audio-recorder": false,
#|   "workspaces": false,
#|   "file-recovery": true,
#|   "publish": false,
#|   "sync": true,
#|   "bases": true,
#|   "webviewer": false
#| }
#=== FILE: .obsidian/daily-notes.json
#| {
#|   "folder": "02-Meetings",
#|   "format": "YYYY-MM/YYYY-MM-DD-[note]",
#|   "template": "Templates/daily"
#| }
#|
#=== FILE: .obsidian/graph.json
#| {
#|   "collapse-filter": true,
#|   "search": "",
#|   "showTags": false,
#|   "showAttachments": false,
#|   "hideUnresolved": false,
#|   "showOrphans": true,
#|   "collapse-color-groups": true,
#|   "colorGroups": [],
#|   "collapse-display": true,
#|   "showArrow": false,
#|   "textFadeMultiplier": 0,
#|   "nodeSizeMultiplier": 1,
#|   "lineSizeMultiplier": 1,
#|   "collapse-forces": true,
#|   "centerStrength": 0.518713248970312,
#|   "repelStrength": 10,
#|   "linkStrength": 1,
#|   "linkDistance": 250,
#|   "scale": 0.07401217371197286,
#|   "close": true
#| }
#|
#=== FILE: .obsidian/hotkeys.json
#| {
#|   "omnisearch:show-modal": [{ "modifiers": ["Mod", "Shift"], "key": "F" }],
#|   "global-search:open": []
#| }
#|
#=== FILE: .obsidian/plugins/active-node-glow/README.md
#| # Active Node Glow
#|
#| Desktop-only. Draws a soft glow on the graph node of the open note, and 2-3 ripples from it when the open note changes. Works in the core Graph view, the local graph, and Extended Graph (same renderer). Does not edit `graph.json`.
#|
#| ## Tune
#| Edit the `CFG` block at the top of `main.js`, then reload (Ctrl+R).
#|
#| | Setting | Effect |
#| |---|---|
#| | `colour` | `null` = purple of the active node (theme `--graph-node-focused`); or e.g. `"#ffcc00"` |
#| | `glowRadiusMult`, `glowAlpha` | Glow size (× dot radius) and peak opacity |
#| | `rippleCount`, `rippleDelayMs` | Rings per switch, gap between them |
#| | `rippleDurationMs` | Speed: lower is faster |
#| | `hoverLabels`, `labelFadeMs`, `labelFontPx`, `labelWords`, `labelAlpha`, `labelMaxChars` | Neighbour titles on hover: fade time, size, first N words, opacity, max length |
#| | `rippleMaxMult`, `rippleLineWidth` | Final ring size (× dot radius), line width in px |
#|
#| ## How it works
#| A transparent `<canvas>` is placed over the graph. Each frame it reads the node from `view.renderer.nodes` (the entry whose `id` is the note path) and its screen position from `node.circle.getGlobalPosition()`, so it follows pan, zoom and force movement.
#|
#| ## If Obsidian changes its internal graph API
#| Internals used: `view.renderer.interactiveEl`, `renderer.nodes[].id / .circle / .color.rgb`, `renderer.getHighlightNode()`, `node.forward / .reverse / .text`, `circle.getGlobalPosition()` and `getBounds()`. If any is missing or renamed, errors are caught and the plugin silently draws nothing; the graph is unaffected. Likely partial failures:
#| - No `node.color.rgb`: falls back to `fallbackColour` (purple).
#| - `circle` missing or moved: no glow or ripples.
#| - `interactiveEl` renamed: no overlay is created.
#|
#=== FILE: .obsidian/plugins/active-node-glow/main.js
#| /* Active Node Glow: overlay canvas on graph views. Fails silently if internals change. */
#| const { Plugin } = require("obsidian");
#|
#| // ---- Tuning (see README) ----
#| const CFG = {
#|   glowRadiusMult: 4,       // glow radius = dot radius x this
#|   glowAlpha: 0.55,         // peak glow opacity (0-1)
#|   colour: null,            // null = the theme's active-node colour (--graph-node-focused); or "#a855f7"
#|   fallbackColour: "#a855f7", // used if the node colour cannot be read
#|   rippleCount: 3,          // rings per switch
#|   rippleDelayMs: 220,      // gap between rings
#|   rippleDurationMs: 1400,  // life of one ring
#|   rippleMaxMult: 9,        // ring ends at dot radius x this
#|   rippleLineWidth: 2,      // px
#|   hoverLabels: true,       // show names of the hovered node's neighbours
#|   labelFadeMs: 250,        // label fade-in time
#|   labelFontPx: 9,          // label size (CSS px)
#|   labelWords: 4,           // show only the first N words of the title
#|   labelAlpha: 0.6,         // label opacity (0-1)
#|   labelMaxChars: 30,       // hard cap on length
#| };
#| const VIEW_TYPES = ["graph", "localgraph"];
#|
#| // The purple Obsidian uses for the active node, read from the theme (cached per call is cheap enough).
#| function focusColour() {
#|   const v = getComputedStyle(document.body).getPropertyValue("--graph-node-focused").trim();
#|   if (/^#[0-9a-f]{6}$/i.test(v)) return v;
#|   const m = v.match(/^rgba?\((\d+),\s*(\d+),\s*(\d+)/);
#|   return m ? "#" + [m[1], m[2], m[3]].map((x) => (+x).toString(16).padStart(2, "0")).join("") : CFG.fallbackColour;
#| }
#|
#| module.exports = class ActiveNodeGlow extends Plugin {
#|   onload() {
#|     this.overlays = new Map(); // leaf -> {canvas, ripples:[{t0}]}
#|     this.lastPath = null;
#|     this.registerEvent(this.app.workspace.on("file-open", (f) => this.safe(() => this.onFile(f))));
#|     this.registerEvent(this.app.workspace.on("layout-change", () => this.safe(() => this.sync())));
#|     this.app.workspace.onLayoutReady(() => this.safe(() => this.sync()));
#|     this.registerInterval(window.setInterval(() => this.safe(() => this.sync()), 2000)); // pick up new/reloaded graphs
#|     const loop = () => { this.safe(() => this.draw()); this.raf = requestAnimationFrame(loop); };
#|     this.raf = requestAnimationFrame(loop);
#|   }
#|
#|   onunload() {
#|     cancelAnimationFrame(this.raf);
#|     for (const o of this.overlays.values()) o.canvas.remove();
#|     this.overlays.clear();
#|   }
#|
#|   safe(fn) { try { fn(); } catch (e) { /* internal API changed: do nothing */ } }
#|
#|   // Start ripples on every graph when the active file changes.
#|   onFile(file) {
#|     if (!file || file.path === this.lastPath) return;
#|     this.lastPath = file.path;
#|     const now = performance.now();
#|     for (const o of this.overlays.values()) o.ripples = [...Array(CFG.rippleCount).keys()].map((i) => now + i * CFG.rippleDelayMs);
#|   }
#|
#|   // Create/remove overlay canvases to match the open graph leaves.
#|   sync() {
#|     const leaves = VIEW_TYPES.flatMap((t) => this.app.workspace.getLeavesOfType(t));
#|     for (const leaf of leaves) {
#|       const el = leaf.view?.renderer?.interactiveEl;
#|       const host = el?.parentElement;
#|       if (!host) continue;
#|       const o = this.overlays.get(leaf);
#|       if (o && o.canvas.parentElement === host) continue;
#|       o?.canvas.remove();
#|       const canvas = document.createElement("canvas");
#|       canvas.className = "active-node-glow-overlay";
#|       host.appendChild(canvas);
#|       this.overlays.set(leaf, { canvas, ripples: [] });
#|     }
#|     for (const [leaf, o] of this.overlays) {
#|       if (!leaves.includes(leaf)) { o.canvas.remove(); this.overlays.delete(leaf); }
#|     }
#|   }
#|
#|   draw() {
#|     const path = this.app.workspace.getActiveFile()?.path ?? this.lastPath;
#|     const now = performance.now();
#|     for (const [leaf, o] of this.overlays) {
#|       const { canvas } = o;
#|       const r = leaf.view?.renderer;
#|       const el = r?.interactiveEl;
#|       if (!el || !canvas.isConnected) continue;
#|       // Match the canvas to the graph surface (CSS px), at device resolution.
#|       const rect = el.getBoundingClientRect(), host = canvas.getBoundingClientRect();
#|       const dpr = window.devicePixelRatio || 1;
#|       const w = Math.round(rect.width * dpr), h = Math.round(rect.height * dpr);
#|       if (canvas.width !== w || canvas.height !== h) { canvas.width = w; canvas.height = h; }
#|       Object.assign(canvas.style, { left: el.offsetLeft + "px", top: el.offsetTop + "px", width: rect.width + "px", height: rect.height + "px" });
#|       const ctx = canvas.getContext("2d");
#|       ctx.clearRect(0, 0, w, h);
#|       if (!rect.width) continue;
#|       if (CFG.hoverLabels) this.safe(() => drawNeighbourLabels(this.app, ctx, r, dpr));
#|       if (!path) continue;
#|
#|       const node = r.nodes?.find((n) => n.id === path);
#|       const circle = node?.circle;
#|       if (!circle || circle.visible === false) continue;
#|       const p = circle.getGlobalPosition();           // PIXI global position = canvas device px
#|       const bounds = circle.getBounds();
#|       const rad = Math.max(3 * dpr, (bounds.width || 12 * dpr) / 2);
#|       const col = CFG.colour || focusColour();
#|
#|       // Glow: radial gradient centred on the dot.
#|       const gr = rad * CFG.glowRadiusMult;
#|       const g = ctx.createRadialGradient(p.x, p.y, rad * 0.5, p.x, p.y, gr);
#|       g.addColorStop(0, withAlpha(col, CFG.glowAlpha));
#|       g.addColorStop(1, withAlpha(col, 0));
#|       ctx.fillStyle = g;
#|       ctx.beginPath(); ctx.arc(p.x, p.y, gr, 0, Math.PI * 2); ctx.fill();
#|
#|       // Ripples: expanding, fading rings starting at the dot's edge.
#|       o.ripples = o.ripples.filter((t0) => now - t0 < CFG.rippleDurationMs);
#|       for (const t0 of o.ripples) {
#|         const k = (now - t0) / CFG.rippleDurationMs;
#|         if (k < 0) continue;
#|         const ease = 1 - Math.pow(1 - k, 2);
#|         ctx.strokeStyle = withAlpha(col, 0.8 * (1 - k));
#|         ctx.lineWidth = CFG.rippleLineWidth * dpr;
#|         ctx.beginPath(); ctx.arc(p.x, p.y, rad + (rad * CFG.rippleMaxMult - rad) * ease, 0, Math.PI * 2); ctx.stroke();
#|       }
#|     }
#|   }
#| };
#|
#| // "#rrggbb" -> "rgba(r,g,b,a)"
#| function withAlpha(c, a) {
#|   const n = parseInt(c.slice(1), 16);
#|   return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`;
#| }
#|
#| // On hover: the hovered node's own label first (full strength, larger), then its
#| // neighbours' short titles. Neighbour labels that would overlap an earlier one are skipped.
#| const fade = { id: null, t0: 0 };
#| function drawNeighbourLabels(app, ctx, r, dpr) {
#|   const hot = r.getHighlightNode?.();          // hovered (or dragged) node
#|   if (!hot) { fade.id = null; return; }
#|   const now = performance.now();
#|   if (fade.id !== hot.id) { fade.id = hot.id; fade.t0 = now; }   // new hover: restart fade
#|   const k = Math.min(1, (now - fade.t0) / CFG.labelFadeMs);
#|   const css = getComputedStyle(document.body);
#|   const font = css.getPropertyValue("--font-interface").trim() || "sans-serif";
#|   const ids = new Set([...Object.keys(hot.forward || {}), ...Object.keys(hot.reverse || {})]);
#|   ids.delete(hot.id);
#|   ctx.textAlign = "center"; ctx.textBaseline = "top"; ctx.lineJoin = "round";
#|   ctx.strokeStyle = "rgba(0,0,0,0.85)";        // dark outline keeps text readable on busy graphs
#|   ctx.fillStyle = css.getPropertyValue("--graph-text").trim() || "#ddd";
#|   const taken = [];                            // rectangles already used by labels
#|   const title = (n, words) => {                // frontmatter title (files are named by ID), first N words
#|     const raw = app.metadataCache.getCache(n.id)?.frontmatter?.title;
#|     let t = String(raw || n.id.split("/").pop().replace(/\.md$/, "")).replace(/^!\s*/, "");
#|     const w = t.split(/\s+/);
#|     if (w.length > words) t = w.slice(0, words).join(" ") + "...";
#|     return t.length > CFG.labelMaxChars ? t.slice(0, CFG.labelMaxChars - 3) + "..." : t;
#|   };
#|   const put = (n, t, size, alpha) => {
#|     const circle = n.circle;
#|     if (!circle || circle.visible === false) return;
#|     ctx.font = `${size * dpr}px ${font}`;
#|     ctx.lineWidth = 3 * dpr;
#|     const p = circle.getGlobalPosition();
#|     const y = p.y + Math.max(3 * dpr, circle.getBounds().height / 2) + 3 * dpr;
#|     const wd = ctx.measureText(t).width, h = size * dpr * 1.2;
#|     const box = { x0: p.x - wd / 2, x1: p.x + wd / 2, y0: y, y1: y + h };
#|     if (taken.some((b) => box.x0 < b.x1 && box.x1 > b.x0 && box.y0 < b.y1 && box.y1 > b.y0)) return;
#|     taken.push(box);
#|     ctx.globalAlpha = alpha * k;
#|     ctx.strokeText(t, p.x, y); ctx.fillText(t, p.x, y);
#|   };
#|   put(hot, title(hot, 8), CFG.labelFontPx + 3, 1);          // primary node: priority, drawn first
#|   for (const n of r.nodes) {
#|     if (!ids.has(n.id)) continue;
#|     if (n.text && n.text.alpha > 0.9) continue;  // Obsidian already shows this label
#|     put(n, title(n, CFG.labelWords), CFG.labelFontPx, CFG.labelAlpha);
#|   }
#|   ctx.globalAlpha = 1;
#| }
#|
#=== FILE: .obsidian/plugins/active-node-glow/manifest.json
#| {
#|   "id": "active-node-glow",
#|   "name": "Active Node Glow",
#|   "version": "1.0.0",
#|   "minAppVersion": "1.4.0",
#|   "description": "Soft glow on the active note's graph node, and ripples from it when the active note changes.",
#|   "author": "{NAME}",
#|   "isDesktopOnly": true
#| }
#|
#=== FILE: .obsidian/plugins/active-node-glow/styles.css
#| /* Overlay sits above the graph canvas and never takes mouse input. */
#| .active-node-glow-overlay { position: absolute; pointer-events: none; z-index: 5; }
#|
#=== FILE: .obsidian/plugins/custom-sort/data.json
#| {
#|   "additionalSortspecFile": "",
#|   "indexNoteNameForFolderNotes": "",
#|   "suspended": false,
#|   "statusBarEntryEnabled": true,
#|   "notificationsEnabled": true,
#|   "mobileNotificationsEnabled": false,
#|   "customSortContextSubmenu": true,
#|   "automaticBookmarksIntegration": true,
#|   "bookmarksContextMenus": true,
#|   "bookmarksGroupToConsumeAsOrderingReference": "sortspec",
#|   "delayForInitialApplication": 1000
#| }
#=== FILE: .obsidian/plugins/custom-sort/manifest.json
#| {
#| 	"id": "custom-sort",
#| 	"name": "Custom File Explorer sorting",
#| 	"version": "3.2.0",
#| 	"minAppVersion": "1.7.2",
#| 	"description": "Allows for manual and automatic, config-driven reordering and sorting of files and folders in File Explorer",
#| 	"author": "SebastianMC",
#| 	"authorUrl": "https://github.com/SebastianMC",
#| 	"isDesktopOnly": false
#| }
#|
#=== FILE: .obsidian/plugins/extended-graph/data.json
#| {
#|   "enableFeatures": {
#|     "graph": {
#|       "auto-enabled": true,
#|       "tags": false,
#|       "properties": false,
#|       "property-key": false,
#|       "links": false,
#|       "linksSameColorAsNode": false,
#|       "folders": false,
#|       "imagesFromProperty": false,
#|       "imagesFromEmbeds": false,
#|       "imagesForAttachments": false,
#|       "focus": false,
#|       "shapes": false,
#|       "elements-stats": false,
#|       "names": false,
#|       "icons": true,
#|       "arrows": false,
#|       "layers": false
#|     },
#|     "localgraph": {
#|       "auto-enabled": true,
#|       "tags": false,
#|       "properties": false,
#|       "property-key": false,
#|       "links": false,
#|       "linksSameColorAsNode": false,
#|       "folders": false,
#|       "imagesFromProperty": false,
#|       "imagesFromEmbeds": false,
#|       "imagesForAttachments": false,
#|       "focus": false,
#|       "shapes": false,
#|       "elements-stats": false,
#|       "names": false,
#|       "icons": true,
#|       "arrows": false,
#|       "layers": false
#|     }
#|   },
#|   "interactiveSettings": {
#|     "tag": {
#|       "colormap": "hsv",
#|       "colors": [],
#|       "unselected": [],
#|       "excludeRegex": {
#|         "regex": "",
#|         "flags": ""
#|       },
#|       "noneType": "none",
#|       "showOnGraph": true,
#|       "enableByDefault": true
#|     },
#|     "link": {
#|       "colormap": "rainbow",
#|       "colors": [],
#|       "unselected": [],
#|       "excludeRegex": {
#|         "regex": "",
#|         "flags": ""
#|       },
#|       "noneType": "none",
#|       "showOnGraph": true,
#|       "enableByDefault": true
#|     },
#|     "folder": {
#|       "colormap": "winter",
#|       "colors": [],
#|       "unselected": [],
#|       "excludeRegex": {
#|         "regex": "",
#|         "flags": ""
#|       },
#|       "noneType": "/",
#|       "showOnGraph": true,
#|       "enableByDefault": false
#|     }
#|   },
#|   "additionalProperties": {},
#|   "backupGraphOptions": {
#|     "collapse-filter": true,
#|     "search": "",
#|     "showTags": false,
#|     "showAttachments": false,
#|     "hideUnresolved": false,
#|     "showOrphans": true,
#|     "collapse-color-groups": true,
#|     "colorGroups": [
#|       {
#|         "query": "path:\"05-Todos/Done\" OR path:\"05-Todos/Dropped\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5000268
#|         }
#|       },
#|       {
#|         "query": "path:\"05-Todos\" -path:\"05-Todos/Done\" -path:\"05-Todos/Dropped\" [priority:urgent]",
#|         "color": {
#|           "a": 1,
#|           "rgb": 12000284
#|         }
#|       },
#|       {
#|         "query": "path:\"05-Todos\" -path:\"05-Todos/Done\" -path:\"05-Todos/Dropped\" [priority:high]",
#|         "color": {
#|           "a": 1,
#|           "rgb": 15022389
#|         }
#|       },
#|       {
#|         "query": "path:\"05-Todos\" -path:\"05-Todos/Done\" -path:\"05-Todos/Dropped\" [priority:normal]",
#|         "color": {
#|           "a": 1,
#|           "rgb": 15898954
#|         }
#|       },
#|       {
#|         "query": "path:\"05-Todos\" -path:\"05-Todos/Done\" -path:\"05-Todos/Dropped\" [priority:low]",
#|         "color": {
#|           "a": 1,
#|           "rgb": 15911244
#|         }
#|       },
#|       {
#|         "query": "path:\"01-Quests/Complete\" file:\"Main Quest\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 3046706
#|         }
#|       },
#|       {
#|         "query": "path:\"01-Quests/Complete\" file:\"Side Quest\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 10868391
#|         }
#|       },
#|       {
#|         "query": "path:\"01-Quests/Dropped\" OR path:\"01-Quests/Failed\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 10395294
#|         }
#|       },
#|       {
#|         "query": "path:\"01-Quests\" file:\"Main Quest\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 1402304
#|         }
#|       },
#|       {
#|         "query": "path:\"01-Quests\" file:\"Side Quest\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 9489145
#|         }
#|       },
#|       {
#|         "query": "path:\"00-Log\"",
#|         "color": {
#|           "a": 1,
#|           "rgb": 3355443
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-27] OR (path:\"02-Meetings\" [date:2026-10-27]) OR (path:\"00-Log\" file:\"2026-10-27-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 16777215
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-26] OR (path:\"02-Meetings\" [date:2026-10-26]) OR (path:\"00-Log\" file:\"2026-10-26-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 15987699
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-25] OR (path:\"02-Meetings\" [date:2026-10-25]) OR (path:\"00-Log\" file:\"2026-10-25-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 15198183
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-24] OR (path:\"02-Meetings\" [date:2026-10-24]) OR (path:\"00-Log\" file:\"2026-10-24-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 14474460
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-23] OR (path:\"02-Meetings\" [date:2026-10-23]) OR (path:\"00-Log\" file:\"2026-10-23-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 13750737
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-22] OR (path:\"02-Meetings\" [date:2026-10-22]) OR (path:\"00-Log\" file:\"2026-10-22-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 13027014
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-21] OR (path:\"02-Meetings\" [date:2026-10-21]) OR (path:\"00-Log\" file:\"2026-10-21-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 12369084
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-20] OR (path:\"02-Meetings\" [date:2026-10-20]) OR (path:\"00-Log\" file:\"2026-10-20-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 11776947
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-19] OR (path:\"02-Meetings\" [date:2026-10-19]) OR (path:\"00-Log\" file:\"2026-10-19-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 11119017
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-18] OR (path:\"02-Meetings\" [date:2026-10-18]) OR (path:\"00-Log\" file:\"2026-10-18-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 10592673
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-17] OR (path:\"02-Meetings\" [date:2026-10-17]) OR (path:\"00-Log\" file:\"2026-10-17-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 10000536
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-16] OR (path:\"02-Meetings\" [date:2026-10-16]) OR (path:\"00-Log\" file:\"2026-10-16-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 9474192
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-15] OR (path:\"02-Meetings\" [date:2026-10-15]) OR (path:\"00-Log\" file:\"2026-10-15-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 9013641
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-14] OR (path:\"02-Meetings\" [date:2026-10-14]) OR (path:\"00-Log\" file:\"2026-10-14-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 8487297
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-13] OR (path:\"02-Meetings\" [date:2026-10-13]) OR (path:\"00-Log\" file:\"2026-10-13-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 8092539
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-12] OR (path:\"02-Meetings\" [date:2026-10-12]) OR (path:\"00-Log\" file:\"2026-10-12-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 7631988
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-11] OR (path:\"02-Meetings\" [date:2026-10-11]) OR (path:\"00-Log\" file:\"2026-10-11-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 7237230
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-10] OR (path:\"02-Meetings\" [date:2026-10-10]) OR (path:\"00-Log\" file:\"2026-10-10-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 6908265
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-09] OR (path:\"02-Meetings\" [date:2026-10-09]) OR (path:\"00-Log\" file:\"2026-10-09-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 6579300
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-08] OR (path:\"02-Meetings\" [date:2026-10-08]) OR (path:\"00-Log\" file:\"2026-10-08-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 6250335
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-07] OR (path:\"02-Meetings\" [date:2026-10-07]) OR (path:\"00-Log\" file:\"2026-10-07-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5987163
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-06] OR (path:\"02-Meetings\" [date:2026-10-06]) OR (path:\"00-Log\" file:\"2026-10-06-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5723991
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-05] OR (path:\"02-Meetings\" [date:2026-10-05]) OR (path:\"00-Log\" file:\"2026-10-05-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5460819
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-04] OR (path:\"02-Meetings\" [date:2026-10-04]) OR (path:\"00-Log\" file:\"2026-10-04-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5263440
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-03] OR (path:\"02-Meetings\" [date:2026-10-03]) OR (path:\"00-Log\" file:\"2026-10-03-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 5066061
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-02] OR (path:\"02-Meetings\" [date:2026-10-02]) OR (path:\"00-Log\" file:\"2026-10-02-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4934475
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-10-01] OR (path:\"02-Meetings\" [date:2026-10-01]) OR (path:\"00-Log\" file:\"2026-10-01-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4802889
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-09-30] OR (path:\"02-Meetings\" [date:2026-09-30]) OR (path:\"00-Log\" file:\"2026-09-30-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4737096
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-09-29] OR (path:\"02-Meetings\" [date:2026-09-29]) OR (path:\"00-Log\" file:\"2026-09-29-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4671303
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-09-28] OR (path:\"02-Meetings\" [date:2026-09-28]) OR (path:\"00-Log\" file:\"2026-09-28-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4605510
#|         }
#|       },
#|       {
#|         "query": "[updated:2026-09-27] OR (path:\"02-Meetings\" [date:2026-09-27]) OR (path:\"00-Log\" file:\"2026-09-27-log\")",
#|         "color": {
#|           "a": 1,
#|           "rgb": 4605510
#|         }
#|       }
#|     ],
#|     "collapse-display": true,
#|     "showArrow": false,
#|     "textFadeMultiplier": 0,
#|     "nodeSizeMultiplier": 1,
#|     "lineSizeMultiplier": 1,
#|     "collapse-forces": true,
#|     "centerStrength": 0.518713248970312,
#|     "repelStrength": 10,
#|     "linkStrength": 1,
#|     "linkDistance": 250,
#|     "scale": 0.2726859917360038,
#|     "close": true
#|   },
#|   "openInNewTab": false,
#|   "canonicalizePropertiesWithDataview": true,
#|   "states": [
#|     {
#|       "id": "default-vault",
#|       "name": "Default state",
#|       "engineOptions": {
#|         "colorGroups": [],
#|         "search": "",
#|         "hideUnresolved": false,
#|         "showAttachments": false,
#|         "showOrphans": true,
#|         "showTags": false,
#|         "localBacklinks": true,
#|         "localForelinks": true,
#|         "localInterlinks": false,
#|         "localJumps": 1,
#|         "lineSizeMultiplier": 1,
#|         "nodeSizeMultiplier": 1,
#|         "showArrow": false,
#|         "textFadeMultiplier": 0,
#|         "centerStrength": 0.5187132489703118,
#|         "linkDistance": 250,
#|         "linkStrength": 1,
#|         "repelStrength": 10
#|       },
#|       "toggleTypes": {
#|         "tag": [],
#|         "link": [],
#|         "folder": []
#|       },
#|       "logicTypes": {
#|         "tag": "OR",
#|         "link": "OR",
#|         "folder": "OR"
#|       },
#|       "enableLayers": false,
#|       "currentLayerLevel": 0,
#|       "pinNodes": {},
#|       "hiddenLegendRows": [],
#|       "collapsedLegendRows": []
#|     }
#|   ],
#|   "startingStateID": "default-vault",
#|   "syncDefaultState": false,
#|   "saveConfigsWithState": false,
#|   "customColorMaps": {},
#|   "imageProperties": [
#|     "image"
#|   ],
#|   "borderFactor": 0.06,
#|   "allowExternalImages": false,
#|   "allowExternalLocalImages": false,
#|   "nodesSizeProperties": [
#|     ""
#|   ],
#|   "nodesSizeFunction": "default",
#|   "nodesSizeRange": {
#|     "min": 0.5,
#|     "max": 1.5
#|   },
#|   "nodesColorColormap": "YlOrRd",
#|   "nodesColorFunction": "default",
#|   "graphStatsDirection": "normal",
#|   "linksSizeFunction": "default",
#|   "linksColorColormap": "YlOrRd",
#|   "linksColorFunction": "default",
#|   "recomputeStatsOnGraphChange": false,
#|   "zoomFactor": 2,
#|   "focusScaleFactor": 1.8,
#|   "highlightOpenNodes": false,
#|   "highlightSearchResults": false,
#|   "maxNodes": 2000,
#|   "delay": 500,
#|   "revertAction": false,
#|   "enableCSS": false,
#|   "cssSnippetFilename": "",
#|   "shapeQueries": {
#|     "circle": {
#|       "combinationLogic": "AND",
#|       "index": 0,
#|       "rules": []
#|     },
#|     "square": {
#|       "combinationLogic": "AND",
#|       "index": 1,
#|       "rules": []
#|     },
#|     "triangle": {
#|       "combinationLogic": "AND",
#|       "index": 2,
#|       "rules": []
#|     },
#|     "diamond": {
#|       "combinationLogic": "AND",
#|       "index": 3,
#|       "rules": []
#|     },
#|     "pentagon": {
#|       "combinationLogic": "AND",
#|       "index": 4,
#|       "rules": []
#|     },
#|     "hexagon": {
#|       "combinationLogic": "AND",
#|       "index": 5,
#|       "rules": []
#|     },
#|     "octagon": {
#|       "combinationLogic": "AND",
#|       "index": 6,
#|       "rules": []
#|     },
#|     "decagon": {
#|       "combinationLogic": "AND",
#|       "index": 7,
#|       "rules": []
#|     },
#|     "star4": {
#|       "combinationLogic": "AND",
#|       "index": 8,
#|       "rules": []
#|     },
#|     "star5": {
#|       "combinationLogic": "AND",
#|       "index": 9,
#|       "rules": []
#|     },
#|     "star6": {
#|       "combinationLogic": "AND",
#|       "index": 10,
#|       "rules": []
#|     },
#|     "star8": {
#|       "combinationLogic": "AND",
#|       "index": 11,
#|       "rules": []
#|     },
#|     "star10": {
#|       "combinationLogic": "AND",
#|       "index": 12,
#|       "rules": []
#|     }
#|   },
#|   "colorBasedOnDepth": false,
#|   "depthColormap": "rainbow",
#|   "currentNode": {
#|     "useColor": false,
#|     "color": "#000000",
#|     "size": 100,
#|     "shape": "circle"
#|   },
#|   "fadeOnDisable": false,
#|   "borderUnresolved": "",
#|   "spreadArcs": false,
#|   "weightArcs": false,
#|   "animateDotsOnLinks": false,
#|   "animationSpeedForDots": 1,
#|   "interactivesBrightness": {
#|     "light": 1,
#|     "dark": 1
#|   },
#|   "fadeInElements": false,
#|   "externalLinks": "none",
#|   "externalLinksProperties": [
#|     "url"
#|   ],
#|   "externalLinkOpenMode": "note",
#|   "showPinIcon": true,
#|   "allowMultipleLinkTypes": false,
#|   "disableSource": false,
#|   "disableTarget": false,
#|   "excludedSourcesFolder": [],
#|   "excludedTargetsFolder": [],
#|   "curvedLinks": false,
#|   "curvedFactor": 1,
#|   "outlineLinks": false,
#|   "displayLinkTypeLabel": false,
#|   "colorLinkTypeLabel": false,
#|   "useBitmapsForLinkLabels": false,
#|   "noLineHighlight": false,
#|   "folderShowFullPath": true,
#|   "invertArrows": false,
#|   "flatArrows": false,
#|   "opaqueArrowsButKeepFading": false,
#|   "alwaysOpaqueArrows": false,
#|   "arrowScale": 1,
#|   "arrowFixedSize": false,
#|   "arrowColorBool": false,
#|   "arrowColor": "",
#|   "numberOfCharacters": null,
#|   "ellipsis": "…",
#|   "showOnlyFileName": false,
#|   "noExtension": false,
#|   "usePropertiesForName": [],
#|   "addBackgroundToName": false,
#|   "nameVerticalOffset": 0,
#|   "dynamicVerticalOffset": false,
#|   "showNamesWhenNeighborHighlighted": false,
#|   "iconProperties": [
#|     "icon"
#|   ],
#|   "usePluginForIcon": false,
#|   "usePluginForIconColor": true,
#|   "useParentIcon": false,
#|   "backgroundOpacityWithIcon": 0,
#|   "useIconColorForBackgroud": true,
#|   "borderWidthWithIcon": 0,
#|   "layerProperties": [
#|     "layer"
#|   ],
#|   "numberOfActiveLayers": 4,
#|   "layersOrder": "ASC",
#|   "displayLabelsInUI": true,
#|   "nodesWithoutLayerOpacity": 0,
#|   "useLayerCustomOpacity": true,
#|   "layersCustomOpacity": {},
#|   "layersLevels": {},
#|   "defaultLevelForLayers": 0,
#|   "horizontalLegend": false,
#|   "useRadialMenu": false,
#|   "radialMenuModifier": "Shift",
#|   "pinNodeModifier": "Alt",
#|   "useLeftClickToSelect": true,
#|   "selectNodeModifier": "Shift",
#|   "filterAbstractFiles": [],
#|   "ignoreInlineLinks": false,
#|   "collapseState": true,
#|   "collapseLegend": true,
#|   "resetAfterChanges": false,
#|   "collapsedSettings": {},
#|   "selectionMode": "replace",
#|   "exportSVGOptions": {
#|     "asImage": true,
#|     "onlyVisibleArea": false,
#|     "showNodeNames": true,
#|     "useCurvedLinks": false,
#|     "useModifiedArrows": true,
#|     "useNodesShapes": false,
#|     "showArcs": false,
#|     "showFolders": true,
#|     "useModifiedNames": true,
#|     "showIcons": false
#|   },
#|   "multipleNodesData": {}
#| }
#=== FILE: .obsidian/plugins/extended-graph/manifest.json
#| {
#| 	"id": "extended-graph",
#| 	"name": "Extended Graph",
#| 	"version": "2.7.6",
#| 	"minAppVersion": "1.7.0",
#| 	"description": "Extends the features of the core Graph view, display images, manage states, remove links, change node shapes, and more.",
#| 	"author": "Kapirklaa",
#| 	"authorUrl": "https://github.com/ElsaTam",
#| 	"fundingUrl": "https://github.com/sponsors/ElsaTam",
#| 	"isDesktopOnly": true
#| }
#=== FILE: .obsidian/plugins/extended-graph/styles.css
#| body {
#|     --ext-graph-background-container: var(--background-primary);
#|     --ext-graph-background-container-opacity: 0.9;
#|     --ext-graph-layers-max-width: 5em;
#|     --ext-graph-layers-with-labels-max-width: 10em;
#| }
#|
#| /* Container */
#| .graph-legend-container,
#| .graph-states-container,
#| .extended-graph-layers {
#|     background-color: rgb(from var(--ext-graph-background-container) r g b / var(--ext-graph-background-container-opacity));
#|     border: 1px solid var(--background-modifier-border);
#|     box-shadow: var(--shadow-s);
#|     border-radius: var(--radius-m);
#|
#|     &:hover {
#|         --ext-graph-background-container-opacity: 1;
#|     }
#|
#|     >.setting-item:last-child {
#|         padding-bottom: 0;
#|     }
#| }
#|
#| /* LEGEND */
#|
#| .graph-legend-container {
#|
#|     position: absolute;
#|     bottom: var(--size-4-3);
#|     left: var(--size-4-3);
#|     margin-inline: auto;
#|     width: fit-content;
#|     max-width: calc(100% - 2 * var(--size-4-3));
#|     overflow: auto;
#|     display: flex;
#|     flex-direction: column;
#|
#|     .graph-legend-rows {
#|         --input-height: 1.7em;
#|         display: flex;
#|         flex-grow: 1;
#|         align-self: stretch;
#|     }
#|
#|     &.is-closed {
#|         display: none;
#|     }
#|
#|     .setting-item {
#|         padding: var(--size-2-2) var(--size-2-2) var(--size-2-2);
#|     }
#|
#|     .setting-item-name {
#|         --icon-size: 16px;
#|         font-variant: small-caps;
#|         text-overflow: ellipsis;
#|         white-space: nowrap;
#|         overflow: hidden;
#|         padding: var(--size-2-2);
#|         line-height: 1;
#|
#|         svg {
#|             padding-inline-start: var(--size-2-2);
#|             vertical-align: text-bottom;
#|             padding-block: 0;
#|         }
#|     }
#|
#|     @media (hover: hover) {
#|         .setting-item-name.mod-clickable:hover {
#|             background-color: var(--background-modifier-hover);
#|             color: var(--text-normal);
#|             border-radius: var(--radius-s);
#|         }
#|     }
#|
#|     .setting-item-info {
#|         flex-grow: 0;
#|         margin-right: 0;
#|         margin-inline-end: 0;
#|     }
#|
#|     .setting-item-control {
#|         justify-content: flex-start;
#|     }
#|
#|     .graph-legend {
#|         background-color: rgb(var(--legend-color-rgb));
#|         color: var(--legend-text-color);
#|         padding: var(--size-2-2) var(--size-4-2);
#|         border-radius: var(--radius-s);
#|         line-height: 1;
#|         max-width: 140px;
#|         overflow: hidden;
#|         text-overflow: ellipsis;
#|         white-space: nowrap;
#|         display: inline-block;
#|     }
#|
#|     .graph-legend.is-hidden {
#|         background-color: rgba(var(--legend-color-rgb), 0.1);
#|         color: var(--text-faint);
#|         font-weight: unset;
#|     }
#|
#|     .graph-legend-none {
#|         order: 1;
#|     }
#|
#|     .and-or-group {
#|         display: flex;
#|         justify-content: center;
#|
#|         button {
#|             padding: var(--size-2-2) var(--size-4-2);
#|         }
#|     }
#|
#|     .is-collapsed {
#|         display: flex;
#|         background-color: var(--background-secondary);
#|         overflow: hidden;
#|
#|         .graph-legend,
#|         .and-or-group button {
#|             font-size: 0;
#|             height: 12px;
#|             width: 12px;
#|             border-radius: 50%;
#|             padding: 0;
#|             align-self: center;
#|         }
#|     }
#|
#|     .setting-item.is-hidden {
#|         display: none;
#|     }
#|
#|     .graph-legend-hide-rows-container {
#|         --input-height: 1.7em;
#|         --icon-size: 14px;
#|         --icon-stroke: 1px;
#|
#|         display: flex;
#|         padding: var(--size-4-2);
#|         gap: var(--size-4-2);
#|         border-top: 1px solid var(--background-modifier-border);
#|
#|         button {
#|             display: flex;
#|             align-items: center;
#|             gap: var(--size-2-2);
#|             padding: var(--size-4-1) var(--size-4-2);
#|             overflow: hidden;
#|             text-overflow: ellipsis;
#|             white-space: nowrap;
#|             display: inline-block;
#|             line-height: 1;
#|
#|             span {
#|                 margin-right: 4px;
#|             }
#|         }
#|
#|         .is-inactive {
#|             color: var(--text-faint);
#|         }
#|
#|         svg {
#|             vertical-align: text-bottom;
#|         }
#|     }
#| }
#|
#| .graph-legend-container.horizontal-layout {
#|     right: var(--size-4-3);
#|
#|     .graph-legend-rows {
#|         flex-direction: column;
#|         min-width: fit-content;
#|     }
#|
#|     .is-collapsed {
#|         padding-block: 0;
#|
#|         .setting-item-info svg {
#|             transform: rotate(-90deg);
#|         }
#|     }
#|
#|     .setting-item:nth-child(1 of .setting-item:not(.is-hidden)) {
#|         border-top: 0;
#|     }
#|
#|     .setting-item-info {
#|         min-width: unset;
#|     }
#|
#|     .setting-item-name {
#|         width: 10ch;
#|     }
#|
#|     .and-or-group {
#|         flex-direction: column;
#|         align-items: stretch;
#|         gap: var(--size-2-1);
#|         padding: var(--size-2-1);
#|     }
#|
#|     .is-collapsed {
#|         .setting-item-info svg {
#|             vertical-align: middle;
#|         }
#|     }
#|
#|     .graph-legend-hide-rows-container {
#|         justify-content: center;
#|     }
#| }
#|
#| .graph-legend-container:not(.horizontal-layout) {
#|     top: calc(var(--input-height) + 50px);
#|
#|     .setting-item {
#|         flex-direction: column;
#|         border-top: 0;
#|         border-left: 1px solid var(--background-modifier-border);
#|     }
#|
#|     .setting-item:nth-child(1 of .setting-item:not(.is-hidden)) {
#|         border-left: 0;
#|     }
#|
#|     .setting-item-info {
#|         text-align: center;
#|     }
#|
#|     .setting-item-control {
#|         flex-direction: column;
#|         align-items: stretch;
#|     }
#|
#|     .and-or-group {
#|         gap: var(--size-2-1);
#|         padding: var(--size-2-1);
#|     }
#|
#|     .is-collapsed {
#|         flex-grow: 1;
#|         padding-inline: 0;
#|         row-gap: var(--size-2-2);
#|
#|         .setting-item-info {
#|             writing-mode: vertical-lr;
#|             text-align: left;
#|
#|             .setting-item-name {
#|                 height: 10ch;
#|                 padding-inline-end: 0;
#|             }
#|         }
#|     }
#|
#|     .graph-legend-hide-rows-container {
#|         flex-direction: column;
#|     }
#| }
#|
#| /* STATES */
#|
#| @media (width > 800px) {
#|     .graph-states-container {
#|         max-width: calc(100% - var(--graph-controls-width) - 3 * var(--size-4-3));
#|     }
#| }
#|
#| @media (width < 800px) {
#|     .graph-states-container {
#|         max-width: calc(100% - var(--icon-size) - 2 * var(--size-2-3) - 3 * var(--size-4-3));
#|     }
#| }
#|
#| .graph-states-container {
#|     position: absolute;
#|     top: var(--size-4-3);
#|     left: var(--size-4-3);
#|     padding: var(--size-4-2);
#|     display: flex;
#|     flex-wrap: wrap;
#|     align-items: center;
#|     gap: var(--size-4-3);
#| }
#|
#| .graph-states-container.is-closed {
#|     display: none;
#| }
#|
#|
#| .graph-states-container .setting-item-name {
#|     font-variant: small-caps;
#| }
#|
#| /* LAYERS */
#|
#| .extended-graph-layers {
#|     position: absolute;
#|     bottom: 35px;
#|     inset-inline-end: var(--size-4-3);
#|     padding: var(--size-2-2);
#|     display: flex;
#|     flex-direction: column-reverse;
#|     max-width: var(--ext-graph-layers-max-width);
#|
#|     &.show-labels {
#|         max-width: var(--ext-graph-layers-with-labels-max-width);
#|     }
#|
#|     .layers {
#|         display: flex;
#|         flex-direction: column;
#|         align-items: stretch;
#|         text-align: center;
#|         margin-block: var(--size-2-2);
#|     }
#|
#|     .layers>* {
#|         padding-block: var(--size-2-1);
#|         padding-inline: var(--size-2-2);
#|     }
#|
#|     .layer {
#|         display: flex;
#|         gap: var(--size-4-2);
#|     }
#|
#|     .layer-level {
#|         width: 3em;
#|         padding-inline: var(--size-2-2);
#|         border: 1px solid var(--background-modifier-border);
#|         border-radius: var(--radius-s);
#|         flex-shrink: 0;
#|     }
#|
#|     .layer-labels {
#|         display: flex;
#|         align-items: center;
#|         color: var(--text-faint);
#|         overflow-x: auto;
#|     }
#|
#|     .layer-labels>* {
#|         padding-inline: var(--size-2-2);
#|         border: 1px solid var(--background-modifier-border);
#|         border-radius: var(--radius-s);
#|     }
#|
#|     .current {
#|         border-radius: var(--radius-m);
#|         background-color: hsla(var(--accent-h), var(--accent-s), var(--accent-l), 0.1);
#|         color: var(--color-accent);
#|
#|         >.layer-level {
#|             font-weight: var(--font-bold);
#|         }
#|     }
#|
#|     .current:not(:last-child) {
#|         border-bottom: 1px dashed var(--color-accent);
#|         padding-bottom: calc(var(--size-2-1) - 1px);
#|     }
#|
#|     .active-layers-border {
#|         pointer-events: none;
#|         position: absolute;
#|         inset-inline: var(--size-2-2);
#|         border: 2px solid var(--color-accent);
#|         border-radius: var(--radius-m);
#|         transition: top 0.1s ease-out, bottom 0.1s ease-out;
#|     }
#| }
#|
#| .extended-graph-layers~.graph-legend-container.horizontal-layout {
#|     --layers-max-width: var(--ext-graph-layers-max-width);
#|     right: calc(var(--size-4-3) * 2 + var(--layers-max-width));
#|     max-width: calc(100% - 3 * var(--size-4-3) - var(--layers-max-width));
#| }
#|
#| .extended-graph-layers.show-labels~.graph-legend-container.horizontal-layout {
#|     --layers-max-width: var(--ext-graph-layers-with-labels-max-width);
#| }
#|
#| .extended-graph-layers.is-closed~.graph-legend-container.horizontal-layout {
#|     --layers-max-width: calc(2 * var(--size-2-2) + 2 * var(--size-2-3) + var(--icon-size));
#| }
#|
#| /* MODAL NEW */
#|
#| .graph-modal-new .modal-content {
#|     display: flex;
#|     gap: var(--size-4-4);
#| }
#|
#| .graph-modal-new input {
#|     font-size: var(--font-ui-medium);
#| }
#|
#| /* MODAL GRAPH STATE */
#|
#| .graph-modal-graph-state {
#|     --dialog-width: 80vw;
#|     font-family: var(--font-interface);
#|
#|     .tag {
#|         text-decoration: none;
#|         border-radius: var(--tag-radius);
#|         padding: var(--tag-padding-y) var(--tag-padding-x);
#|         line-height: 1;
#|         font-size: var(--tag-size);
#|         border: 1px solid rgba(var(--interactive-color), 0.6);
#|         display: inline-block;
#|         margin: 0.2em;
#|
#|         &:not(.is-disabled) {
#|             background-color: rgba(var(--interactive-color), 0.2);
#|             color: var(--text-normal);
#|         }
#|
#|         &.is-disabled {
#|             border: 1px dashed rgba(var(--interactive-color), 0.2);
#|             color: var(--text-faint);
#|             background: none;
#|         }
#|     }
#|
#|     code {
#|         color: var(--code-normal);
#|         font-family: var(--font-monospace);
#|         background-color: var(--code-background);
#|         border-radius: var(--code-radius);
#|         font-size: var(--code-size);
#|         padding: 0.15em 0.3em;
#|         border: var(--code-border-width) solid var(--code-border-color);
#|         box-decoration-break: clone;
#|         -webkit-box-decoration-break: clone;
#|     }
#|
#|     table {
#|         border-collapse: separate;
#|         border-spacing: 0;
#|         line-height: var(--table-line-height);
#|         word-break: normal;
#|         width: 100%;
#|
#|         border-left: 1px solid var(--background-modifier-border);
#|         border-top: 1px solid var(--background-modifier-border);
#|         border-radius: var(--radius-l);
#|     }
#|
#|     td {
#|         padding: var(--size-2-2) var(--size-4-2);
#|         border-right: 1px solid var(--background-modifier-border);
#|         border-bottom: 1px solid var(--background-modifier-border);
#|     }
#|
#|     thead td:not(:last-child) {
#|         border-right: none;
#|     }
#|
#|     thead tr:first-child td:first-child {
#|         border-top-left-radius: var(--radius-l);
#|     }
#|
#|     thead tr:first-child td:last-child {
#|         border-top-right-radius: var(--radius-l);
#|     }
#|
#|     thead:last-child tr:last-child td:first-child,
#|     tbody:last-child tr:last-child td:first-child {
#|         border-bottom-left-radius: var(--radius-l);
#|     }
#|
#|     thead:last-child tr:last-child td:last-child,
#|     tbody:last-child tr:last-child td:last-child {
#|         border-bottom-right-radius: var(--radius-l);
#|     }
#|
#|     thead {
#|         background-color: var(--background-secondary);
#|         text-transform: capitalize;
#|
#|         --icon-color: var(--text-faint);
#|
#|         .clickable-icon {
#|             display: inline-block;
#|             vertical-align: middle;
#|             padding: 2px;
#|             margin-left: var(--size-4-2);
#|         }
#|
#|         .sorted-asc,
#|         .sorted-desc {
#|             --icon-color: var(--text-normal);
#|         }
#|
#|         .sorted-desc svg {
#|             transform: scaleY(-1);
#|         }
#|     }
#|
#|     .col-enabled {
#|         width: 7em;
#|     }
#|
#|     .col-selected {
#|         width: 7em;
#|     }
#|
#|     .col-shape {
#|         width: 7em;
#|     }
#|
#|     .col-size {
#|         width: 7em;
#|     }
#|
#|
#|     /* PAGINATION */
#|     .pagination {
#|         display: flex;
#|         justify-content: center;
#|         padding: 0.75em;
#|         align-items: stretch;
#|
#|         button {
#|             border-radius: 0;
#|         }
#|
#|         button:not(.mod-cta) {
#|             background: none;
#|             box-shadow: none;
#|         }
#|
#|         button:not(.mod-cta):hover {
#|             background-color: var(--background-modifier-hover);
#|             border-color: var(--background-modifier-border-hover);
#|         }
#|
#|         button.mod-cta {
#|             pointer-events: none;
#|         }
#|
#|         .first-page,
#|         .last-page {
#|             border: 1px solid var(--background-modifier-border);
#|             height: unset;
#|         }
#|
#|         .first-page {
#|             border-top-left-radius: var(--button-radius);
#|             border-bottom-left-radius: var(--button-radius);
#|             border-right: 0;
#|         }
#|
#|         .last-page {
#|             border-top-right-radius: var(--button-radius);
#|             border-bottom-right-radius: var(--button-radius);
#|             border-left: 0;
#|         }
#|
#|     }
#|
#|     .pagination-inner {
#|         display: flex;
#|         border: 1px solid var(--background-modifier-border);
#|         align-items: baseline;
#|
#|         > :not(button) {
#|             padding-inline: var(--size-4-3);
#|         }
#|     }
#|
#|     .pagination-inner:first-child {
#|
#|         &,
#|         &> :first-child {
#|             border-top-left-radius: var(--button-radius);
#|             border-bottom-left-radius: var(--button-radius);
#|         }
#|     }
#|
#|     .pagination-inner:last-child {
#|
#|         &,
#|         &> :last-child {
#|             border-top-right-radius: var(--button-radius);
#|             border-bottom-right-radius: var(--button-radius);
#|         }
#|     }
#|
#|     /* CONTROLS */
#|     .number-of-rows {
#|         display: flex;
#|         justify-content: flex-end;
#|         flex: unset;
#|         gap: 0.75em;
#|         align-items: center;
#|         padding: var(--size-4-3);
#|         font-size: var(--font-ui-small);
#|         font-weight: var(--font-weight);
#|
#|         input {
#|             width: 4em;
#|             font-size: var(--font-ui-small);
#|         }
#|     }
#|
#|     .setting-item-heading {
#|         justify-content: space-between;
#|     }
#| }
#|
#| /* MODAL OPEN EXTERNAL LINKS */
#|
#| .graph-modal-open-external-link .modal-content {
#|     display: flex;
#|     flex-direction: column;
#|     gap: var(--size-4-2);
#| }
#|
#| /* GRAPH CONTROLS */
#|
#| .graph-controls-extended-graph {
#|     z-index: 1;
#| }
#|
#| .separator-exended-graph {
#|     --hr-thickness: 1px;
#|     margin-block: 0.5rem;
#| }
#|
#| .graph-controls.is-close .mod-extended-graph-toggle {
#|     --icon-color-active: var(--text-normal);
#|     display: flex;
#| }
#|
#| .mod-extended-graph-toggle.is-active {
#|     background-color: var(--interactive-accent);
#| }
#|
#| .mod-states.is-active,
#| .mod-legend.is-active {
#|     background-color: hsla(var(--accent-h), var(--accent-s), var(--accent-l), 0.2);
#| }
#|
#| .graph-control-section:is(.mod-extended-graph-options, .mod-extended-graph-folders) .setting-item .setting-item-info {
#|     display: block;
#| }
#|
#| .graph-controls:not(.is-close) .separator-exended-graph {
#|     display: none;
#| }
#|
#| .graph-controls.is-close .graph-controls-button.mod-extended-graph-reset,
#| .graph-controls.is-close .graph-controls-button.mod-states,
#| .graph-controls.is-close .graph-controls-button.mod-legend {
#|     display: flex;
#|     margin-top: var(--size-4-2);
#| }
#|
#| .graph-controls.is-close .mod-extended-graph-toggle.is-disabled,
#| .graph-controls.is-close .mod-extended-graph-reset.is-disabled {
#|     --icon-color-active: var(--text-muted);
#|     --icon-color: var(--text-faint);
#|     pointer-events: none;
#| }
#|
#| .graph-control-section:nth-last-child(1 of .graph-control-section) {
#|     border-bottom: none;
#| }
#|
#| .graph-controls .mod-extended-graph-folders .tree-item-children {
#|     max-height: 300px;
#|     overflow-y: auto;
#| }
#|
#| .graph-controls .mod-extended-graph-folders .setting-item {
#|     --interactive-accent: rgb(var(--folder-color-rgb));
#| }
#|
#| /* SETTINGS */
#|
#| .extended-graph-settings {
#|
#|     textarea {
#|         resize: vertical;
#|         width: 100%;
#|     }
#|
#|
#|     .color-palette canvas {
#|         border-radius: var(--radius-s);
#|     }
#|
#|     >.setting-item-heading {
#|         background-color: var(--background-secondary-alt);
#|         margin-top: 0.75em;
#|         padding-inline: 0.75em;
#|         border-radius: var(--radius-s);
#|     }
#|
#|     >.setting-item-heading:not(.is-collapsed) {
#|         border-bottom-left-radius: 0;
#|         border-bottom-right-radius: 0;
#|         z-index: 1;
#|         position: relative;
#|     }
#|
#|     .toggle-labelled {
#|         display: flex;
#|         gap: var(--size-4-2);
#|         align-items: center;
#|     }
#|
#|     .setting-item-heading {
#|         .setting-item-control {
#|             font-size: var(--font-ui-small);
#|             font-weight: var(--font-weight);
#|         }
#|
#|         .setting-header-fold-icon {
#|             display: inline-block;
#|             vertical-align: middle;
#|         }
#|     }
#|
#|     .setting-item-heading:not(.is-collapsed) {
#|         .setting-header-fold-icon {
#|             transform: rotate(90deg);
#|         }
#|     }
#|
#|     >.setting-item-heading~.setting-item:not(.setting-item-heading):not(.no-section) {
#|         background-color: var(--background-secondary);
#|         padding-inline: 0.75em;
#|     }
#|
#|     >.setting-item-heading+.setting-item {
#|         border-top: 0;
#|     }
#|
#|     .setting-item:not(.no-section)+.setting-item.no-section {
#|         border-top: 0;
#|         margin-top: 0.75em;
#|     }
#|
#|     .setting-item-heading.setting-automation.is-collapsed~.setting-automation,
#|     .setting-item-heading.setting-tags.is-collapsed~.setting-tags,
#|     .setting-item-heading.setting-properties.is-collapsed~.setting-properties,
#|     .setting-item-heading.setting-property-key.is-collapsed~.setting-property-key,
#|     .setting-item-heading.setting-links.is-collapsed~.setting-links,
#|     .setting-item-heading.setting-folders.is-collapsed~.setting-folders,
#|     .setting-item-heading.setting-images.is-collapsed~.setting-images,
#|     .setting-item-heading.setting-icons.is-collapsed~.setting-icons,
#|     .setting-item-heading.setting-focus.is-collapsed~.setting-focus,
#|     .setting-item-heading.setting-names.is-collapsed~.setting-names,
#|     .setting-item-heading.setting-shapes.is-collapsed~.setting-shapes,
#|     .setting-item-heading.setting-layers.is-collapsed~.setting-layers,
#|     .setting-item-heading.setting-arrows.is-collapsed~.setting-arrows,
#|     .setting-item-heading.setting-elements-stats.is-collapsed~.setting-elements-stats,
#|     .setting-item-heading.setting-zoom.is-collapsed~.setting-zoom,
#|     .setting-item-heading.setting-local-graph.is-collapsed~.setting-local-graph,
#|     .setting-item-heading.setting-display.is-collapsed~.setting-display,
#|     .setting-item-heading.setting-filter.is-collapsed~.setting-filter,
#|     .setting-item-heading.setting-inputs.is-collapsed~.setting-inputs,
#|     .setting-item-heading.setting-performances.is-collapsed~.setting-performances,
#|     .setting-item-heading.setting-beta.is-collapsed~.setting-beta {
#|         display: none;
#|     }
#|
#|     .settings-colors-container,
#|     .settings-properties-container {
#|         flex-direction: column;
#|         align-items: stretch;
#|     }
#|
#|     .setting-item.setting-color {
#|         justify-content: flex-start;
#|
#|         .setting-item-info {
#|             display: none;
#|         }
#|
#|         .setting-item-control {
#|             justify-content: flex-start;
#|         }
#|
#|         input[type="text"] {
#|             border-color: color-mix(in srgb, var(--background-modifier-border), var(--interactive-color) 15%);
#|             background: color-mix(in srgb, var(--background-modifier-form-field), var(--interactive-color) 2%);
#|         }
#|     }
#|
#|     .settings-properties-container {
#|         flex-grow: 1;
#|     }
#|
#|     .setting-item:not(.setting-item-heading).setting-shapes {
#|         --svg-size: var(--icon-size);
#|
#|         .setting-item-info {
#|             flex: 0 1 9em;
#|         }
#|
#|         .setting-item-name {
#|             text-transform: capitalize;
#|         }
#|
#|         .setting-item-control {
#|             overflow: hidden;
#|         }
#|
#|         .query-string {
#|             flex-grow: 1;
#|             text-align: start;
#|             overflow: hidden;
#|             text-overflow: ellipsis;
#|             white-space: nowrap;
#|
#|             color: var(--text-muted);
#|             font-size: var(--font-ui-smaller);
#|             line-height: var(--line-height-tight);
#|         }
#|
#|         svg.shape-svg {
#|             flex-shrink: 0;
#|         }
#|
#|         .move-buttons {
#|             display: flex;
#|         }
#|
#|         .move-buttons>* {
#|             padding-inline: 0;
#|         }
#|     }
#|
#|     .setting-local-graph {
#|         .shape-icon {
#|             padding: var(--size-4-1);
#|             border-radius: var(--radius-s);
#|             display: flex;
#|         }
#|
#|         .shape-icon.is-active {
#|             color: var(--color-accent);
#|             background-color: hsla(var(--accent-h), var(--accent-s), var(--accent-l), 0.1);
#|             outline: 1px solid hsla(var(--accent-h), var(--accent-s), var(--accent-l), 0.2);
#|         }
#|     }
#|
#|
#|     .setting-warning,
#|     .setting-additional-info {
#|         border-top: 0;
#|         padding-top: 0;
#|
#|         .setting-item-info {
#|             display: flex;
#|             justify-content: flex-end;
#|             align-items: center;
#|         }
#|
#|
#|         .setting-item-description {
#|             padding-top: 0;
#|         }
#|
#|         .setting-item-control {
#|             display: none;
#|         }
#|
#|         &.is-hidden {
#|             display: none;
#|         }
#|     }
#|
#|     .setting-warning {
#|         .setting-item-info {
#|             gap: 0.75em;
#|         }
#|
#|         svg {
#|             color: var(--color-orange);
#|         }
#|     }
#|
#|     .setting-additional-info {
#|         svg {
#|             --icon-size: var(--icon-xs);
#|             color: var(--text-faint);
#|         }
#|     }
#|
#|     .control-warning {
#|         --icon-size: var(--icon-xs);
#|         margin-inline-start: auto;
#|         display: flex;
#|         align-items: center;
#|         gap: var(--size-4-2);
#|         color: var(--text-muted);
#|         font-size: var(--font-ui-smaller);
#|         padding-top: var(--size-4-1);
#|         line-height: var(--line-height-tight);
#|
#|         svg {
#|             color: var(--color-orange);
#|         }
#|
#|         &.is-hidden {
#|             display: none;
#|         }
#|     }
#|
#|     .extended-graph-nav-settings {
#|         display: flex;
#|         padding-bottom: 0.75em;
#|         gap: 0.75em;
#|         justify-content: flex-start;
#|         align-items: center;
#|         overflow-x: auto;
#|         flex-wrap: wrap;
#|
#|         >.clickable-icon {
#|             background-color: var(--background-secondary);
#|
#|             &:hover {
#|                 background-color: var(--background-modifier-hover);
#|             }
#|         }
#|
#|         >*:last-child {
#|             margin-right: auto;
#|         }
#|
#|         >* {
#|             color: var(--text-faint);
#|             font-size: var(--font-ui-smaller);
#|         }
#|
#|         .nav-label {
#|             color: var(--text-muted);
#|         }
#|     }
#|
#|     .setting-layer-info {
#|         &:not(:nth-child(1 of .setting-layer-info)) {
#|             border: none;
#|             padding-top: 0;
#|         }
#|
#|         .setting-item-info {
#|             display: none;
#|         }
#|
#|         .setting-item-control {
#|             justify-content: space-between;
#|         }
#|
#|         .setting-item-control> :last-child {
#|             margin-left: auto;
#|         }
#|
#|         .level-origin-icon {
#|             --icon-size: var(--icon-xs);
#|             color: var(--text-faint);
#|         }
#|     }
#|
#|     input.number {
#|         max-width: 5em;
#|     }
#|
#|     .error {
#|         color: var(--color-red);
#|     }
#| }
#|
#| .graph-modal-nodes-query {
#|     .modal-title {
#|         display: flex;
#|         gap: 15px;
#|         vertical-align: middle;
#|     }
#|
#|     .rule-setting {
#|         align-items: flex-start;
#|
#|         .setting-item-info {
#|             display: none;
#|         }
#|
#|         .setting-item-control {
#|             justify-content: flex-start;
#|             max-width: 100%;
#|
#|             >*:not(.clickable-icon) {
#|                 min-width: 20px;
#|                 flex-shrink: 1;
#|             }
#|         }
#|
#|         &.query-invalid {
#|             input[type="text"] {
#|                 background-color: color-mix(in srgb, var(--background-modifier-form-field), var(--color-red) 5%);
#|                 border-color: color-mix(in srgb, var(--background-modifier-border), var(--color-red) 50%);
#|             }
#|         }
#|     }
#|
#|     .buttons-container {
#|         display: flex;
#|         justify-content: space-between;
#|         border-top: 1px solid var(--background-modifier-border);
#|         padding: 0.75em 0;
#|     }
#| }
#|
#|
#|
#| .graph-modal-interactives-selection {
#|     .setting-item-control {
#|         textarea {
#|             width: 100%;
#|         }
#|
#|         input {
#|             width: 10ch;
#|         }
#|     }
#|
#|     .items-container {
#|         display: flex;
#|         gap: var(--size-4-2);
#|         padding: 0.75em 0;
#|         flex-wrap: wrap;
#|         justify-content: flex-start;
#|
#|         label {
#|             border: 1px solid var(--background-modifier-border);
#|             border-radius: var(--radius-s);
#|             padding: var(--size-2-2);
#|             margin: 0;
#|             display: flex;
#|             align-items: center;
#|             gap: var(--size-2-2);
#|             color: var(--text-faint);
#|
#|             input[type=checkbox] {
#|                 margin: 0;
#|             }
#|         }
#|
#|         label:hover {
#|             border-color: var(--background-modifier-border-hover);
#|         }
#|
#|         label.is-active {
#|             color: var(--text-normal);
#|             border-color: var(--background-modifier-border-focus);
#|             background-color: var(--background-modifier-form-field);
#|         }
#|     }
#| }
#|
#|
#| .graph-modal-shape-picker .modal-content {
#|     --svg-size: 70px;
#|     display: grid;
#|     grid-template-columns: repeat(auto-fill, var(--svg-size));
#|     gap: 30px;
#|     text-align: center;
#|
#|     .setting-item {
#|         flex-direction: column-reverse;
#|         gap: 5px;
#|         border: 0;
#|         padding: 0;
#|     }
#|
#|     .setting-item>* {
#|         margin: 0;
#|     }
#|
#|     .setting-item-name {
#|         text-transform: capitalize;
#|     }
#|
#|     svg {
#|         width: var(--svg-size);
#|     }
#| }
#|
#| @media (hover: hover) {
#|     .graph-modal-shape-picker .modal-content .setting-item-control:hover {
#|         box-shadow: none;
#|         opacity: var(--icon-opacity-hover);
#|         color: var(--icon-color-hover);
#|         background-color: var(--background-modifier-hover);
#|     }
#| }
#|
#|
#| /* PALETTES */
#|
#| .graph-modal-palette-picker {
#|     .setting-item-heading {
#|         display: block;
#|     }
#|
#|     .setting-item-heading:not(:first-child) {
#|         border-top: 1px solid var(--background-modifier-border);
#|     }
#|
#|     .setting-item-heading:not(:last-child)>.setting-item-info {
#|         margin-bottom: 0.75em;
#|         display: flex;
#|         justify-content: space-between;
#|         align-items: center;
#|     }
#|
#|     .setting-item-heading:not(:last-child)>.setting-item-info>.setting-item-name {
#|         display: flex;
#|         gap: var(--size-4-2);
#|     }
#|
#|     .setting-item-heading:last-child .setting-item-info {
#|         display: flex;
#|         align-items: center;
#|         gap: var(--size-4-2);
#|     }
#|
#|     .setting-item-name {
#|         display: contents;
#|     }
#| }
#|
#| .graph-modal-palette-maker {
#|     .canvas-gradient-maker-container {
#|         --swatch-height: 100%;
#|         position: relative;
#|         height: 80px;
#|         padding-block: 3px;
#|     }
#|
#|     canvas {
#|         height: 100%;
#|         width: 100%;
#|     }
#|
#|     input[type="color"]::-webkit-color-swatch-wrapper {
#|         padding: 0;
#|     }
#|
#|     input[type="color"] {
#|         position: absolute;
#|         display: inline;
#|         top: 0;
#|         bottom: 0;
#|         left: calc(var(--handle-position) * 100%);
#|         transform: translateX(-50%);
#|         width: 15px;
#|         height: 100%;
#|     }
#|
#|     input[type="color"]::-webkit-color-swatch {
#|         border: 2px solid var(--background-secondary);
#|     }
#|
#|     .error {
#|         color: var(--color-red);
#|     }
#|
#|     .setting-item-heading:last-child .setting-item-name {
#|         display: flex;
#|         align-items: center;
#|         gap: var(--size-4-2);
#|
#|         svg {
#|             vertical-align: bottom;
#|         }
#|     }
#| }
#|
#| .palette-group {
#|     display: grid;
#|     grid-template-columns: repeat(auto-fill, 120px);
#|     text-align: center;
#|
#|     .setting-item {
#|         flex-direction: column-reverse;
#|         gap: 5px;
#|         border: 0;
#|         padding: 10px;
#|     }
#|
#|     .setting-item>* {
#|         margin: 0;
#|     }
#| }
#|
#| .custom-palette {
#|     .setting-item-info {
#|         display: flex;
#|         align-self: stretch;
#|     }
#|
#|     :nth-child(1 of .clickable-icon) {
#|         margin-left: auto;
#|     }
#| }
#|
#| .palette-canvas.reversed {
#|     scale: -1 1;
#| }
#|
#| @media (hover: hover) {
#|     .graph-modal-palette-picker .palette-group .setting-item:hover {
#|         box-shadow: none;
#|         opacity: var(--icon-opacity-hover);
#|         color: var(--icon-color-hover);
#|         background-color: var(--background-modifier-hover);
#|         border-radius: var(--radius-s);
#|     }
#| }
#|
#| .graph-modal-setting-properties {
#|     .properties-list {
#|         display: flex;
#|         flex-wrap: wrap;
#|         row-gap: var(--size-4-2);
#|         column-gap: var(--size-4-6);
#|         padding-top: var(--size-4-4);
#|     }
#|
#|     .property-value {
#|         display: flex;
#|     }
#|
#|     .extended-graph-add-button {
#|         margin-inline-start: var(--size-4-2);
#|     }
#| }
#|
#| /* SHAPES */
#|
#| svg.shape-svg {
#|     width: var(--svg-size, var(--icon-size));
#| }
#|
#| /* BUTTONS */
#|
#| .extended-graph-delete-button {
#|     --text-color: var(--color-red);
#|     color: var(--text-color);
#| }
#|
#| .extended-graph-add-button {
#|     --text-color: var(--color-green);
#|     color: var(--text-color);
#| }
#|
#| /* PLUGIN ICON */
#| .tree-item-header-icon {
#|     align-self: center;
#|     margin-right: var(--size-4-2);
#|     color: var(--icon-color);
#|     opacity: var(--icon-opacity);
#|
#|     svg {
#|         width: var(--icon-size);
#|         height: var(--icon-size);
#|     }
#| }
#|
#|
#| /* STATUS BAR */
#|
#| .status-bar-item.plugin-extended-graph.mod-clickable {
#|     padding-block: 1px;
#| }
#|
#|
#| /* RADIAL MENU */
#|
#| .extended-graph-radial-menu {
#|
#|     background: none;
#|     border: none;
#|     display: block;
#|     border-radius: 0;
#|     box-shadow: none;
#|     filter: drop-shadow(var(--menu-shadow));
#|     transform: translate(-50%, -50%);
#|
#|     .menu-scroll {
#|         position: relative;
#|         width: 200px;
#|         aspect-ratio: 1;
#|         overflow: visible;
#|     }
#|
#|     .menu-item:not(.back) {
#|         position: absolute;
#|         top: 0;
#|         right: 0;
#|         width: 50%;
#|         aspect-ratio: 1;
#|         transform-origin: 0% 100%;
#|         background-image: radial-gradient(circle at 0% 100%,
#|                 transparent,
#|                 transparent 29.5%,
#|                 rgb(var(--color-rgb), 0.5) 30%,
#|                 rgb(var(--color-rgb), 0.5) 30.5%,
#|                 rgb(var(--color-rgb)) 31%,
#|                 rgb(var(--color-rgb)) 50%,
#|                 rgb(var(--color-rgb), 0.5) 50.25%,
#|                 rgb(var(--color-rgb), 0.5) 51.5%,
#|                 transparent 51.75%,
#|                 transparent);
#|         clip-path: polygon(0 0, 0 99%, 99% 0);
#|         transform: rotate(var(--rotation));
#|
#|         .menu-item-icon,
#|         .menu-item-title {
#|             font-family: var(--font-interface);
#|             font-size: var(--font-ui-smaller);
#|             position: absolute;
#|             top: 40%;
#|             left: 15%;
#|             transform: rotate(calc(var(--rotation) * -1));
#|             transform-origin: center center;
#|             color: color-mix(in hsl, var(--color-base-00), var(--color-base-100) var(--dark-text-interp));
#|         }
#|
#|         .menu-item-title {
#|             left: 10%;
#|         }
#|     }
#|
#|     .menu-item.selected:not(.is-label):not(.is-disabled) {
#|         filter: brightness(1.2) saturate(1.5);
#|
#|         &:not(.back) {
#|             background-color: transparent;
#|         }
#|
#|         &.back {
#|             background-color: var(--color-base-50);
#|         }
#|     }
#|
#|     .menu-item.back {
#|         position: absolute;
#|         top: 35%;
#|         left: 35%;
#|         width: 30%;
#|         aspect-ratio: 1;
#|         background-color: var(--color-base-50);
#|         border-radius: 50%;
#|         z-index: 1;
#|         justify-content: center;
#|
#|         .svg-icon {
#|             --icon-size: 100%;
#|         }
#|     }
#|
#|     .menu-item-icon:not(:empty)+.menu-item-title {
#|         display: none;
#|     }
#|
#|     .interactives-list {
#|         position: absolute;
#|         top: 10%;
#|         left: 50%;
#|         transform: translate(-50%, -100%);
#|
#|         display: flex;
#|         flex-direction: column;
#|         justify-content: stretch;
#|         gap: var(--size-2-2);
#|         font-size: var(--font-ui-small);
#|         padding: var(--size-2-2);
#|         background-color: var(--menu-background);
#|         border: var(--menu-border-width) solid var(--menu-border-color);
#|         border-radius: var(--menu-radius);
#|         box-shadow: var(--menu-shadow);
#|
#|         .interactive-item {
#|             max-width: 140px;
#|             overflow: hidden;
#|             text-overflow: ellipsis;
#|             white-space: nowrap;
#|             display: inline-block;
#|             line-height: 1;
#|
#|             &::before {
#|                 content: "";
#|                 display: inline-block;
#|                 width: 0.7em;
#|                 aspect-ratio: 1;
#|                 border-radius: 50%;
#|                 background-color: rgb(var(--bg-color));
#|                 vertical-align: baseline;
#|                 margin-right: 0.4em;
#|             }
#|
#|             &.is-hidden {
#|                 color: var(--text-faint);
#|
#|                 ::before {
#|                     background-color: rgba(var(--bg-color), 0.1);
#|                 }
#|             }
#|         }
#|     }
#|
#|     .tooltip {
#|         top: 50%;
#|         left: 0;
#|         right: 0;
#|         margin-inline: auto;
#|         width: fit-content;
#|         transform: translateX(50%);
#|     }
#| }
#|
#| /* SUGGESTERS */
#|
#| .suggestion-container .extended-graph-duplicate {
#|     color: var(--text-faint);
#| }
#=== FILE: .obsidian/plugins/live-calc/README.md
#| # Live Calc
#|
#| Own plugin ({NAME}). Renders ` ```calc ` blocks in any note with the Python calculator functions in `13-Scripts/`:
#|
#| ````
#| ```calc
#| iso_fit(D_mm=10, hole="H7", shaft="g6")
#| ```
#| ````
#|
#| - The block is replaced by the function's Markdown result in Reading view and Live Preview; it recomputes when the block changes.
#| - `help()` lists the functions, `help("bolted_joint")` shows the arguments.
#| - Values may be assigned first (`D = 10`) and comments (`# source`) are allowed. Only registered functions can be called.
#| - One Python process (`13-Scripts/calc_server.py`) runs per Obsidian session; it reloads `13-Scripts/*.py` when they change.
#| - Commands: "Live Calc: Recalculate open notes", "Live Calc: Restart calculator (Python)".
#| - Needs `python` on PATH with astropy, and the dvmdl checkout (`DVMDL_REPO`, default `C:\src\dvmdl\dvmechdesignlibrary`).
#| - Without Obsidian: `python 13-Scripts/calc_server.py --note <note.md>` prints every block's result.
#|
#| Add a calculator: a function with `@calc` in a module in `13-Scripts/` (see `calclib.py`), returning Markdown.
#|
#=== FILE: .obsidian/plugins/live-calc/main.js
#| /* Live Calc: renders ```calc blocks with the Python functions in 13-Scripts/ (calc_server.py).
#|    One Python process per Obsidian session; it reloads 13-Scripts/*.py when they change. */
#| const { Plugin, MarkdownRenderer, Notice } = require("obsidian");
#| const { spawn } = require("child_process");
#| const path = require("path");
#|
#| const CFG = {
#|   python: "python",                       // interpreter on PATH (needs astropy and the dvmdl checkout)
#|   server: path.join("13-Scripts", "calc_server.py"),
#|   timeoutMs: 60000,
#| };
#|
#| module.exports = class LiveCalc extends Plugin {
#|   onload() {
#|     this.pending = new Map();
#|     this.seq = 0;
#|     this.buf = "";
#|     this.registerMarkdownCodeBlockProcessor("calc", async (src, el, ctx) => {
#|       el.addClass("live-calc");
#|       const wait = el.createDiv({ cls: "live-calc-wait", text: "calculating…" });
#|       let md;
#|       try { md = await this.run(src); }
#|       catch (e) { md = "> [!error] Live Calc\n> " + String(e.message || e); }
#|       wait.remove();
#|       await MarkdownRenderer.render(this.app, md, el, ctx.sourcePath, this);
#|     });
#|     this.addCommand({
#|       id: "restart",
#|       name: "Restart calculator (Python)",
#|       callback: () => { this.stop(); this.rerender(); new Notice("Live Calc restarted"); },
#|     });
#|     this.addCommand({ id: "rerender", name: "Recalculate open notes", callback: () => this.rerender() });
#|   }
#|
#|   onunload() { this.stop(); }
#|
#|   rerender() {
#|     this.app.workspace.getLeavesOfType("markdown").forEach((l) => {
#|       const v = l.view;
#|       if (v.previewMode) v.previewMode.rerender(true);
#|       if (v.editor && v.editor.cm) v.editor.cm.dispatch({});     // live preview: re-run block widgets
#|     });
#|   }
#|
#|   start() {
#|     const base = this.app.vault.adapter.getBasePath();
#|     const p = spawn(CFG.python, ["-u", path.join(base, CFG.server)], { cwd: base, windowsHide: true });
#|     p.stdout.setEncoding("utf8");
#|     p.stdout.on("data", (d) => {
#|       this.buf += d;
#|       let i;
#|       while ((i = this.buf.indexOf("\n")) >= 0) {
#|         const line = this.buf.slice(0, i); this.buf = this.buf.slice(i + 1);
#|         try {
#|           const r = JSON.parse(line);
#|           const job = this.pending.get(r.id);
#|           if (job) { clearTimeout(job.timer); this.pending.delete(r.id); job.resolve(r.md); }
#|         } catch (e) { /* not a reply */ }
#|       }
#|     });
#|     p.stderr.on("data", (d) => console.warn("[live-calc]", String(d)));
#|     const fail = (why) => {
#|       for (const job of this.pending.values()) { clearTimeout(job.timer); job.reject(new Error(why)); }
#|       this.pending.clear();
#|       if (this.proc === p) this.proc = null;
#|     };
#|     p.on("error", (e) => fail(`cannot start ${CFG.python}: ${e.message}`));
#|     p.on("exit", (code) => fail(`calculator stopped (exit ${code}); see the developer console`));
#|     this.proc = p;
#|     this.buf = "";
#|   }
#|
#|   stop() {
#|     if (this.proc) { const p = this.proc; this.proc = null; p.kill(); }
#|   }
#|
#|   run(src) {
#|     if (!this.proc) this.start();
#|     const id = ++this.seq;
#|     return new Promise((resolve, reject) => {
#|       const timer = setTimeout(() => { this.pending.delete(id); reject(new Error("timed out")); }, CFG.timeoutMs);
#|       this.pending.set(id, { resolve, reject, timer });
#|       this.proc.stdin.write(JSON.stringify({ id, src }) + "\n");
#|     });
#|   }
#| };
#|
#=== FILE: .obsidian/plugins/live-calc/manifest.json
#| {
#|   "id": "live-calc",
#|   "name": "Live Calc",
#|   "version": "1.0.0",
#|   "minAppVersion": "1.4.0",
#|   "description": "Renders ```calc blocks live by calling the Python calculator functions in 13-Scripts/ (dvmdl).",
#|   "author": "{NAME}",
#|   "isDesktopOnly": true
#| }
#|
#=== FILE: .obsidian/plugins/live-calc/styles.css
#| .live-calc-wait { color: var(--text-muted); font-style: italic; font-size: var(--font-smaller); }
#| .live-calc table { margin: 0.4em 0; }
#|
#=== FILE: .obsidian/plugins/obsidian-front-matter-title-plugin/data.json
#| {
#|   "version": "4.2.1",
#|   "templates": {
#|     "common": {
#|       "main": "{{id}} {{title}}",
#|       "fallback": "fallback_title"
#|     }
#|   },
#|   "rules": {
#|     "paths": {
#|       "mode": "black",
#|       "values": []
#|     },
#|     "delimiter": {
#|       "enabled": false,
#|       "value": ""
#|     }
#|   },
#|   "debug": false,
#|   "boot": {
#|     "delay": 1000,
#|     "background": true
#|   },
#|   "features": {
#|     "alias": {
#|       "enabled": false,
#|       "strategy": "ensure",
#|       "validator": "fr",
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "explorer": {
#|       "enabled": true,
#|       "sort": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "tab": {
#|       "enabled": true,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "header": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "graph": {
#|       "enabled": true,
#|       "templates": {
#|         "main": "{{title}}",
#|         "fallback": ""
#|       }
#|     },
#|     "bookmarks": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "search": {
#|       "enabled": true,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "suggest": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "inlineTitle": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "canvas": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "backlink": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "windowFrame": {
#|       "enabled": false,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     },
#|     "noteLink": {
#|       "enabled": false,
#|       "strategy": "onlyEmpty",
#|       "approval": true,
#|       "templates": {
#|         "main": "",
#|         "fallback": ""
#|       }
#|     }
#|   },
#|   "processor": {
#|     "args": [],
#|     "type": null
#|   }
#| }
#=== FILE: .obsidian/plugins/obsidian-front-matter-title-plugin/manifest.json
#| {
#|   "id": "obsidian-front-matter-title-plugin",
#|   "name": "Front Matter Title",
#|   "version": "4.2.1",
#|   "minAppVersion": "1.12.0",
#|   "description": "Lets you define a title in frontmatter to be displayed as the filename for explorer, graph, search and etc.",
#|   "author": "Snezhig",
#|   "authorUrl": "https://github.com/snezhig",
#|   "isDesktopOnly": false,
#|   "fundingUrl": "https://www.buymeacoffee.com/snezhig"
#| }
#|
#=== FILE: .obsidian/plugins/obsidian-html-plugin/manifest.json
#| {
#| 	"id": "obsidian-html-plugin",
#| 	"name": "HTML Reader",
#| 	"version": "1.0.20",
#| 	"minAppVersion": "0.15.3",
#| 	"description": "This is a HTML file reader plugin. Can open document with \".html\" and \".htm\" file extensions.",
#| 	"author": "Nuthrash",
#| 	"authorUrl": "https://github.com/nuthrash",
#| 	"isDesktopOnly": false
#| }
#|
#=== FILE: .obsidian/plugins/obsidian-image-toolkit/manifest.json
#| {
#| 	"id": "obsidian-image-toolkit",
#| 	"name": "Image Toolkit",
#| 	"version": "1.4.3",
#| 	"minAppVersion": "1.8.7",
#| 	"description": "Click images to preview with zoom, move, rotate, flip, invert, and copy.",
#| 	"author": "Xiangru",
#| 	"authorUrl": "https://github.com/sissilab",
#| 	"isDesktopOnly": true
#| }
#|
#=== FILE: .obsidian/plugins/obsidian-image-toolkit/styles.css
#| body {
#|     --layer-image-toolkit-popup: 1024;
#|     --layer-image-toolkit-player: 1025;
#|     --layer-image-toolkit-notice: 1026;
#| }
#|
#| .notice-container {
#|     z-index: var(--layer-image-toolkit-notice);
#| }
#|
#| .oit li::before {
#|     margin-left: 0;
#| }
#|
#| .image-toolkit-img-invert {
#|     filter: invert(1) hue-rotate(180deg);
#|     mix-blend-mode: screen;
#| }
#|
#| .oit-normal {
#|     position: fixed;
#|     font-size: 0;
#|     line-height: 0;
#|     top: 0;
#|     bottom: 0;
#|     left: 0;
#|     right: 0;
#|     background: rgba(0, 0, 0, .6);
#|     z-index: var(--layer-image-toolkit-popup);
#|     display: none;
#| }
#|
#| .oit-pin {
#|     position: fixed;
#|     font-size: 0;
#|     line-height: 0;
#|     z-index: var(--layer-image-toolkit-popup);
#|     display: none;
#| }
#|
#| .oit .oit-img-container {
#|     position: fixed;
#|     top: 0;
#|     pointer-events: none;
#| }
#|
#| .oit .oit-img-container .oit-img-view {
#|     max-height: none;
#|     pointer-events: auto;
#| }
#|
#| .oit-pin .oit-img-container .oit-img-view {
#|     position: fixed;
#|     pointer-events: auto;
#|     box-shadow: 0 0 5px;
#| }
#|
#| .oit-pin .oit-img-container .oit-img-view:hover {
#|     box-shadow: 0 0 6px #55acc6;
#| }
#|
#| .oit .img-default-background {
#|     background-position: 0 0, 5px 5px !important;
#|     background-size: 10px 10px !important;
#|     background-image: linear-gradient(45deg, #eee 25%, transparent 25%, transparent 75%, #eee 75%, #eee 100%), linear-gradient(45deg, #eee 25%, #fff 25%, #fff 75%, #eee 75%, #eee 100%) !important;
#| }
#|
#| .oit .oit-img-container .oit-img-view:hover {
#|     cursor: pointer;
#| }
#|
#| .oit-normal .img-close {
#|     position: absolute;
#|     width: 32px;
#|     height: 32px;
#|     top: 0;
#|     right: 0;
#|     cursor: pointer;
#| }
#|
#| .oit .oit-img-tip {
#|     position: absolute;
#|     top: 50%;
#|     left: 50%;
#|     font-size: 12px;
#|     line-height: 20px;
#|     height: 20px;
#|     width: 50px;
#|     text-align: center;
#|     color: #fff;
#|     border-radius: 10px;
#|     background-color: rgba(0, 0, 0, .4);
#|     pointer-events: none;
#|     z-index: 1;
#| }
#|
#| /*region img-player*/
#| .oit .img-player {
#|     display: none;
#|     position: fixed;
#|     width: 100%;
#|     height: 100%;
#|     left: 0;
#|     top: 0;
#|     cursor: none;
#|     background-color: #000;
#|     text-align: center;
#|     cursor: pointer;
#| }
#|
#| .oit .img-player > img {
#|     display: inline;
#|     float: none;
#|     padding: 0;
#|     max-height: none;
#|     transform: none;
#|     cursor: pointer;
#| }
#| /*endregion*/
#|
#| .oit-normal .oit-img-footer {
#|     position: absolute;
#|     text-align: center;
#|     bottom: 5px;
#|     left: 0;
#|     right: 0;
#| }
#|
#| /*region oit-img-title*/
#| .oit-normal .oit-img-footer .oit-img-title {
#|     font-size: 12px;
#|     line-height: 1;
#|     display: inline-block;
#|     max-width: 90%;
#|     white-space: nowrap;
#|     text-overflow: ellipsis;
#|     margin: 5px;
#|     opacity: .8;
#|     color: #fff;
#|     /* filter: alpha(opacity=80) */
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-title:hover {
#|     /* opacity: 1; */
#|     color: #fff;
#|     font-size: 15px;
#|     background-color: rgba(0, 0, 0, .3);
#|     border-radius: 8px;
#|     line-height: 1.5;
#|     /* filter: alpha(opacity=100) */
#| }
#| /*endregion*/
#|
#| /*region toolbar*/
#| .oit-normal .oit-img-footer .oit-img-toolbar {
#|     width: 385px;
#|     height: 30px;
#|     margin: 0 auto 5px;
#|     padding: 3px 0;
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar:hover {
#|     background-color: rgba(0, 0, 0, .3);
#|     border-radius: 12px;
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar > li {
#|     float: left;
#|     width: 25px;
#|     height: 25px;
#|     margin: 0 5px;
#|     padding: 0;
#|     line-height: 0;
#|     border: none;
#|     cursor: pointer;
#|     overflow: hidden;
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar > li:hover {
#|     animation: bounce .5s cubic-bezier(0.51, 0.23, 0.02, 0.96)
#| }
#|
#| @keyframes bounce {
#|     0% {
#|         transform: scale(1, 1);
#|     }
#|
#|     50% {
#|         transform: scale(0.85, 1.1) translateY(-5px);
#|     }
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_to_100::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_in::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_out::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_full_screen::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_refresh::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_rotate_left::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_rotate_right::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_scale_x::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_scale_y::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_invert_color::before,
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_copy::before {
#|     font-size: 0;
#|     line-height: 0;
#|     display: block;
#|     width: 25px;
#|     height: 25px;
#|     color: transparent;
#|     background-image: url(data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAARMAAAAZCAYAAAASRcpqAAAAAXNSR0IArs4c6QAADgJJREFUeF7tXHnQftUc/3z+YJC9KVuWsZOlIiopTYakZZpIJSUiS6JkLKGFYkJJRJsKpUVEhYpItiZFUtknJGQXmRHzMZ/H97xz3vuce++5z3ufX696z8wz77zPc+75nnPu93zO57ucQ6yUlRlYmYGVGRhhBjhCG7e7JiQd2Bw0yanv2iZmqc/f7iZ8ZcBznwFJDwPwopKgWt3uBBNJ6wJYH8DjADwFwFMBfAPAtwB8H8B5JP+01JFKenkM5EEA/HH73wXwVZJnLrV9Pz+WjACCAwp9WpvkNX19lfR8AGcU6h1U89IkPQHAzgAeCuCxANYGcHl8rgZwLckL+/rR97uk7QA8EYDl+bO63weAryd5JG/qa6f0u6S7A9gwPhvE399Gu1cBuIbkZ2dp+9Z8RtKTALwXwNFj6W3L/J1BcoexxirpwwBe0dHegSQP6pPXCiaS3gng9QDuFI3cEkDyNAB3iO9+AsCL4JQ+QS2T4oX1RgB+CW3FC+RTNQttVchogImB7mjLJemFVlUkPSMqvgqA58ClE0wkPQDA3gBeA+DOPYLeRtLvb6EEmB4DYE+Sx0o6DID7sQvJH6eKku4N4H0AXtwj45cA3k3SilhdJG0D4HAA3gm7yknWv3yzkvQQAF+JTWb3aqGroGK8048BeGCI22EegCLJG5F15swxACVrz93erKnHkhTzvVnfNBbBRJJ32MckJQfwNQCXkLxFkoHk6fFJ1P4Ukrv0CWso90cBJIXwznqld6TYnbzjPh7ARrEr+tFjSe55a8vIwMRAMvNLzZUi2mkFE0meDyuRWYjLFwGcDMC7uYt3ei+0TQBsH999Mhbjb/x/1u+JHElelAaTBQWStHEsdLNRl8sCLK+L/+8K4MkAzCaeHd+ZnW5V814kHQrgzVH3gmC3Zrp/ie/uB8AsNYGt5e9L0mzIY/D3CUx6lbumT2PUkeTxfwLAPRrtjQoojYVvUUsClKw9sw6z7XHBRNKXAGwO4DsAduui7vFyzUruD2Avkh+qeTmNSZnslKXnJHkHPhHAC+L3k0hW7UjzkpEtSitzYhaDXmoDSMxsvECKYNIAEpt/R3TteJK82K0cW8Zi3Z3kFX1gImnXAI7VAFwK4F1dpoYkA/tbwiw1M+szmb3DubjtI0ka7IpF0rYBOjar/2GAIXnqMgaTNLap8fTNS816CSBNjMT/psU/M6A0gMSs2jo4HphIsgPGVO0sks8bMNBfAVjLNjZJ+1JaS24m1E60JO+C3o1dvDhMgW8VGTmYmBIOpZ3N+tkCmQKTYIHfBrDe0F0o6+cvALwMgM1T7z5TzASAfWM2PZKiHkryX33vvwF0Bh+Dy1SRdC6A5wL4Msln9rUbi+eOAVbJP2Wb/kfLlJkkJuW/kzkO/9Ig87dtXhobo30lZqi5327WzSzpQmJ8rWAC4PyMjeZdvS5t8Au7STj2TCfvZqZBckKPa0o4aq8AcAHJRH9LSmUaa8ZjJvMRkq/MK0nybvqGMGkW7VySPHk2q0y51yP55xbF7ZTRA0K1MjYleXFqqxZQ2upJWofk95p9k7Rv+C+qTYnGfL4HwH4A/gjggy1g8nYABycgGeqbagDKtiQ/1+iD37HZ1w8AbE0ymUw1qpWbZ67/VgD2Bdkxv2zMnEwPrJ8LgF01wJ5KTSAxK20JAlQBiqTjAbw01tKCDvcwk9TLkl/QQDQBpRxMXh0KVxVVKCh+msh1SwsjdpvEfK4kuU5HG6Vd+i4RSfAuuiPJ01vApFNGD5hUyWiR2+kYqwWcTDHvA8CsxL6Q7Ul+ehblzDz1Zhre7ZvMJDU703uP92rH8JEAfhbs1KaJgcDzeW2YQq8l+YEZx5BAfkGpbw9gIin3Ky74XzoiiieSfEnbHAfwO6DRVhZFJLPIo58xG2pjLlNgkhBrK5LnhTKYJWzZfHGS7LE2Xd01/SbpheGEajVDJB0B4HUlVhLyOpFd0gkAPFknkNyjZVF3yuhT5hoZHS/LgLIWSTuOFxVJZmQ/r/XAz+ofCEXbtNDHRMVLYFLacezwbvVr5O1Lulc40K0XG5I0CBpM7L+xE9VmsE3gIpsszFViqM2f0hiKzCQcoeeUlL5nE0k0f0H3+/SkRfdGYyaSdgSQ5n+RI7cDTNytnUie1tO/Equ7iaQDIZPSAJK9epjLFJjYTHEEZbVkL0tyRMcx/wmDsYCgWemlHpCBiXMRHJF5P8l9WgaTIgivJjkJqUraCcCjsvrJ5kxfnZpCl5IcqnYcv5XmZlGKLhnN7g2SMYuizfJMAMqNNfkrmRLYCW7HcFvZg+QJkuzY7gr/7kfSIeKqIsmOeOe/2Fl6XLzbxBKrHefxnPvl/rWVs0k6D2ahxFydHRGVqR20axAZcP8VwDYkHb0cXJpO7sENxAMRnrcJ4vyuKV9UD5jYnLQZPpX/lZ7r81U2gMQ+mjWHgkkxnuw4cwYm3nltm9luc77APjlr6YtJt4QjE8C0zf0CcNTs1qtCxqxKsiqek2SfUQ7Oi8TmeQRZvkupa5eRnJgrNUXSm6z4AI4iabPHG4WB3xvAIBNHkv12rblHhVwI1/1MluPRm2BVGFNyaDp/ZjtHwGrG3QC0UZhJxkqcuLkJyb+3yGnrYpGd1IBJE0i8kWXrrtrMsfPVWa5mJk5Qm5QcTBoDcj6Dw8ETypTZY87+s/9lqlSyhhVmMlSLl0H9EtCXgH0eXc3kjNX8TA7eEZlJAqXjSDrvZlHpYSau25ZmMGm3jZlIWgOA/SM3OlG0IbYrD2XKzEme/81JXhTK4QQ1JxctQqT4zenVtqXckEOkKU28dReSZPprX8dUJCcAqdZnsj9JJ0CVAKtTRp+2ZT6TVhl9bSz19x7GcDXJ3y9VxtjPZyZoiZksmJxjyw29aTIT61Ep78Xsuy0fZjkxEyfA2QdZnLcKMCkmkfYxE0lmlmaYpWJ/inFg0RGKsEamwCTZt5M8/FDo3SIU63j5AnWMMK29uxPPcNRPQODwn/MKSgs91XEuygYk/5lX6kJ2SfcMu81RoPVJ2qE5WEaXMtfKmMeCSG1KsoPaTuS2cg5Jm5hVJRjjml3p/n7XQ44DtMx7co6XfCbFzaNqAFGpr4+3MZ9JyssprqUKMCmmElSAycTl0OdTaaxZA/QUmPhMhr3wj5jBG24q5nMfl5O0B79Ywp5PeSank7THeqFIemS0Yyehw4z5b0lZO1P3+2T0gEmVjI7x2ae0RilsKembAK7vi+Y0FKUUZbl4SC5In6kxBjWPELDNZIftS9Ec2/4bk7x5CIBkAFvli7itRHMkHRIJe53mSsdcOulw/+bvqwxMLDgL795A0gfLqkpQHdfduS+c2FgsW5B0Zl1naTzTezp3VcgovKhR8kyyvqe8kJNJ9h26awPvFPL078V5k/QcAJ8H4IXuBe+FP6hkfe7KM5kpjyUSIg1UzllxmsIXBnVuFVYeA5hjHaZo1vkkt2gDhY6hFdMzVimYxECSvXZ9hMlalStzuvnRaqeVJOexOJfAxebTYaVdK1jGqdnBr3/7FDPJ//TpyDxlNDNWaxPSOjJgFzJqc4WMU8LO4Wh1anfNgyQf47dJdBpJh+DbQCe98856pYcbi70rA3YmsJLkXAsz2MGHSft0ZOzfRwQTH5+wlWCf5dTx/x4zx8ETuxCmolHZc10n3Jdu5uQTKyllw6bF7qsGrvK5m0i7dz6KzaHktHLnvAueS3LrmpckKTl8Xd2A5U/z1LBPsTrW7pKy8P4A4OEknRPQWeYhY95ncxpg4oQvH/F3MtignT0DrptJ+vBea5HkA3WTRDNnQZP0NQe9JTYTn5N6cCkfIjWQnc1xKr0THS/pbfx/TNmmc4pmeIH4kOCyK5nDfLSzOZKc4+PjFC6rN65iSGZfaS4OJ+lwfLFIcgjd/se2Mi6YWEqAhhf8szoEG0Rsn10oyZmHPopdvbtFwpoH3nWfiamzj60bTNIx/J+Go+jXfZo1towcTOZxari5u8VC96lqJwXaHHFor+h8jvfmqJqTBn35kMtGJH3auLM0Lm3y5Uq+E6V18UryQVCnezsnZMip4b85i5nkWR0K7ysQ0n0rrjbqUf6+uRj6e2bmTz06xJnZfFiSr5jwsQoX3zszuTeog5n8juR9h/Y/1U/+tSF9LkZzOl6soyf++NYt//VCNlP5YeFQV6Kkx5P0SdWqEhf3uG2fPJ4oZ9zV4Vj3RSkNu3GozDTOPhqfJO0tY8nIXuRc7jMpUeUw97xTJVPFC9EOXe/0KdPRZ3h8gMtszsXAY0f2kAObzVvgDCYe50KadYCaI3/J0V59CLFxn4kzNb04EiNyn31vi/uQMqyXPZDE4vaJaI9l9PtMJPk0d8oo9+bptefs2OZtf76aIjGZ3vVQqjB3MBnaqyyXZGbHYZfMBqBMpVUP7W/LpOaXES2S0dgVRr9pLWMIU7uxJJ+afUfPGG8A4FybQ/Lkw9p5CSZkM8d5Dl1l3jeteXE6Z2VZmjbNiZHki6k+nu53GZNNSbIT1qe7E9vMxZt1HkwyXdFR+6qn6i07MAmkth3tHBXfVZkuNpp5kIUX58Xu8JlPH1df5DykAwFaUzI6KKZtzfxId1Fcx8nNKp+IJJud6V7WdEerTUD7m/w5ZggbaZuTiPLYSe7U/EcHY5znHbBmWO6/d15HMZZt1KZjzuw4NYOcyx2wcWbH/i1/DLKXjnEHcxqPpOSIH7JUXHdvkkfN7XZ6Sb4iwMlSy+7eiaEzVQCzldvplzqJK88vyxmIzXJI35yRPbn0fW5gMqQ3K3VXZmBlBv7/Z+C/kQ6WkguncSQAAAAASUVORK5CYII=);
#|     background-repeat: no-repeat
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_to_100::before {
#|     content: 'Zoom to Actual Size';
#|     background-position: 0 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_in::before {
#|     content: 'Zoom In';
#|     background-position: -25px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_zoom_out::before {
#|     content: 'Zoom Out';
#|     background-position: -50px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_full_screen::before {
#|     content: 'Full Screen';
#|     background-position: -75px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_refresh::before {
#|     content: 'Refresh';
#|     background-position: -100px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_rotate_left::before {
#|     content: 'Rotate Left';
#|     background-position: -125px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_rotate_right::before {
#|     content: 'Rotate Right';
#|     background-position: -150px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_scale_x::before {
#|     content: 'Scale x';
#|     background-position: -175px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_scale_y::before {
#|     content: 'Scale y';
#|     background-position: -200px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_invert_color::before {
#|     content: 'Invert color';
#|     background-position: -225px 0
#| }
#|
#| .oit-normal .oit-img-footer .oit-img-toolbar .toolbar_copy::before {
#|     content: 'Copy';
#|     background-position: -250px 0
#| }
#| /*endregion*/
#|
#| /*region gallery-navbar*/
#| .oit-normal .oit-img-footer .gallery-navbar {
#|     position: relative;
#|     flex: 0 0 auto;
#|     overflow: hidden;
#|     max-width: 100%;
#|     max-height: 100%;
#|     width: 100%;
#|     height: 60px;
#|     margin-top: 20px;
#|     background-color: rgba(0, 0, 0, .1);
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar:hover {
#|     background-color: rgba(0, 0, 0, .8);
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar .gallery-list {
#|     display: flex;
#|     transform: translateX(0px);
#|     cursor: pointer;
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar .gallery-list .gallery-active {
#|     opacity: 1;
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar .gallery-list .img-border-active {
#|     margin-top: 1px;
#|     border-width: 1px;
#|     border-style: solid;
#|     border-color: red;
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar .gallery-list > li {
#|     width: 48px;
#|     height: 58px;
#|     opacity: .3;
#|     color: transparent;
#|     margin: 2px 1px;
#|     padding: 0;
#|     border-radius: 0;
#|     /* transition: all 100ms linear; */
#| }
#|
#| .oit-normal .oit-img-footer .gallery-navbar .gallery-list img {
#|     width: 46px;
#|     height: 56px;
#| }
#| /*endregion*/
#|
#=== FILE: .obsidian/plugins/obsidian-shellcommands/manifest.json
#| {
#| 	"id": "obsidian-shellcommands",
#| 	"name": "Shell commands",
#| 	"version": "0.23.0",
#| 	"minAppVersion": "1.4.0",
#| 	"description": "You can predefine system commands that you want to run frequently, and assign hotkeys for them. For example open external applications. Automatic execution is also supported, and execution via URI links.",
#| 	"author": "Jarkko Linnanvirta",
#| 	"authorUrl": "https://github.com/Taitava",
#|     "fundingUrl": "https://publish.obsidian.md/shellcommands/Donate",
#| 	"isDesktopOnly": true
#| }
#|
#=== FILE: .obsidian/plugins/obsidian-shellcommands/styles.css
#| /*
#|  * 'Shell commands' plugin for Obsidian.
#|  * Copyright (C) 2021 - 2024 Jarkko Linnanvirta
#|  *
#|  * This program is free software: you can redistribute it and/or modify
#|  * it under the terms of the GNU General Public License as published by
#|  * the Free Software Foundation, version 3.0 of the License.
#|  *
#|  * This program is distributed in the hope that it will be useful,
#|  * but WITHOUT ANY WARRANTY; without even the implied warranty of
#|  * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
#|  * GNU General Public License for more details.
#|  *
#|  * You should have received a copy of the GNU General Public License
#|  * along with this program. If not, see <https://www.gnu.org/licenses/>.
#|  *
#|  * Contact the author (Jarkko Linnanvirta): https://github.com/Taitava/
#|  */
#|
#| /*
#|  * COMMON
#|  */
#|
#| .SC-hide {
#|     display: none;
#| }
#|
#| .SC-scrollable {
#|     overflow-y: auto;
#| }
#|
#| .SC-no-margin {
#|     margin: 0;
#| }
#|
#| .SC-no-top-border {
#|     border-top: none;
#| }
#|
#| .SC-wrappable {
#|     white-space: normal;
#| }
#|
#| .SC-small-font {
#|     font-size: 80%;
#| }
#|
#| /**
#|  * Used for indenting setting elements when they have relations to each other.
#|  */
#| .SC-indent {
#|     margin-left: 20px;
#| }
#|
#| .SC-text-right {
#|     text-align: right;
#| }
#|
#| /*
#|  * SETTING GROUPS
#|  * Related setting fields combined together.
#|  */
#|
#| div.SC-setting-group div.setting-item:not(div.setting-item-heading+div.setting-item) {
#|     /* Remove top border from all settings in the group, except settings that come AFTER a heading setting, as it looks
#|      * good when there is a border line below a heading setting.
#|      */
#|     border-top: none;
#| }
#|
#| div.SC-setting-group div.setting-item {
#|     padding: 5px; /* Shrink the padding. */
#| }
#|
#| div.SC-setting-group div.setting-item:not(.setting-item-heading) div.setting-item-info, /* :not() = Don't shrink headings, they usually don't have large control elements. Heading texts themselves can be long, so don't limit them to 50% width. */
#| div.SC-setting-group div.setting-item:not(.setting-item-heading) div.setting-item-control {
#|     width: 50%; /* Make sure description does not take over 50% of the space. */
#| }
#|
#| div.SC-setting-group div.setting-item.SC-full-description div.setting-item-info {
#|     width: 100%; /* Give description 100% width. Built-in variable list in settings uses this. */
#| }
#| div.SC-setting-group div.setting-item.SC-full-description div.setting-item-control {
#|     width: 0; /* Make room for description. */
#| }
#|
#| div.SC-setting-group div.setting-item.SC-wide-description div.setting-item-info {
#|     width: max-content; /* Grow description as wide as possible, but leave some space for setting control elements. */
#| }
#| div.SC-setting-group div.setting-item.SC-wide-description div.setting-item-control {
#|     width: min-content; /* Make room for description. */
#| }
#|
#| div.SC-setting-group div.setting-item input[type=text],
#| div.SC-setting-group div.setting-item input[type=password],
#| div.SC-setting-group div.setting-item input[type=search],
#| div.SC-setting-group div.setting-item textarea,
#| div.SC-setting-group div.setting-item:not(.setting-item-heading) select {
#|     width: 100%; /* Enlarge fields. */
#|     max-width: 100%; /* Remove a maximum width limitation, at least <select> elements had one. */
#| }
#|
#| div.SC-setting-group div.setting-item textarea {
#|     resize: vertical; /* Allow resizing multiline text fields vertically. Don't allow horizontal resizing, because the width is already maxed out (to 50%), and horizontal resizing would just make the field accidentally narrower. */
#| }
#|
#| div.SC-setting-group div.setting-item.SC-no-description div.setting-item-info { /* .SC-no-description is used by the 'alias' setting field. */
#|     width: 0;
#|     margin: 0;
#| }
#|
#| div.SC-setting-group div.setting-item.SC-no-description div.setting-item-control { /* .SC-no-description is used by the 'alias' setting field. */
#|     width: 100%;
#| }
#|
#|
#| /*
#|  * SHELL COMMAND SETTING CONTAINERS
#|  */
#|
#| div.SC-name-setting,
#| div.SC-shell-command-setting,
#| div.SC-preview-setting {
#|     padding: 0;
#| }
#|
#| div.SC-name-setting {
#|     padding-top: 18px;
#| }
#|
#| div.SC-shell-command-setting {
#|     border-top: none;
#|     padding: 5px 0; /* Padding top & bottom 5px, sides 0. */
#| }
#|
#| div.SC-preview-setting {
#|     border-top: none;
#|     padding-bottom: 18px;
#| }
#|
#| div.SC-shell-command-setting div.setting-item-info {
#|     /* Make the left cell (=div.setting-item-info) to have no space at all: */
#|     flex: none;
#|     flex-grow: unset;
#|     margin-right: 0;
#| }
#|
#|
#| /*
#|  * SHELL COMMAND SETTING FIELDS
#|  */
#|
#| div.SC-shell-command-setting textarea {
#|     width: 100%;
#| }
#|
#| textarea.SC-multiline {
#|     padding: 2px 5px; /* Shrink the padding all around the textarea. */
#|     resize: vertical;
#| }
#|
#| div.SC-hotkey-info {
#|     white-space: nowrap;
#| }
#|
#| div.SC-hotkey-info svg {
#|     vertical-align: middle; /* Not middle but close enough. */
#| }
#|
#| small.SC-preview-shell-name {
#|     display: inline-block;
#|     margin-top: 7px;
#|     border-top: 1px solid var(--text-faint);
#|     font-weight: bold;
#| }
#|
#| /*
#|  * SHELL COMMAND ICONS (not button icons, just informational icons)
#|  */
#|
#| span.SC-main-icon-container {
#|     margin-left: 10px;
#| }
#|
#|
#| /*
#|  * CUSTOM VARIABLE SETTINGS
#|  */
#|
#| div.setting-item.SC-custom-variable-name-setting div.setting-item-control::before {
#|     content: "{{_"; /* Wrap custom variable name field in {{_ }} */
#| }
#|
#| div.setting-item.SC-custom-variable-name-setting div.setting-item-control::after {
#|     content: "}}"; /* Wrap custom variable name field in {{_ }} */
#| }
#|
#| /*
#|  * CUSTOM VARIABLE VIEW
#|  */
#|
#| li.SC-custom-variable-view-list-item {
#|     margin-bottom: 1em; /* Add space between variables in list. */
#| }
#|
#|
#| /*
#|  * CUSTOM SHELL SETTINGS
#|  */
#| div.SC-path-translator-setting div.setting-item-control::before {
#|     content: "function (absolutePath) {";
#|     white-space: nowrap;
#| }
#|
#| div.SC-path-translator-setting div.setting-item-control::after {
#|     content: "}";
#| }
#|
#|
#| /*
#|  * MODALS (generic rules to all of the plugin's modals)
#|  */
#|
#| div.SC-modal {
#|     width: max-content; /* Widen the width as much as is reasonable. Obsidian 0.16.0 made modals narrower, this aims to revert it. */
#| }
#|
#|
#| /*
#|  * PROMPT MODALS
#|  */
#|
#| p.SC-prompt-dry-run-notice {
#|     font-style: italic;
#|     font-weight: bold;
#| }
#|
#|
#| /*
#|  * Tab elements
#|  * This CSS is copied 2021-10-21 from https://www.w3schools.com/howto/howto_js_tabs.asp
#|  * Modifications:
#|  *  - Renamed classes
#|  *  - Added tab icons.
#|  *  - Changed colors.
#|  *  - Changed/removed borders.
#|  *  - Removed button transition.
#|  *  - Changed button border-radiuses
#|  *  - Added margin-right rule to .SC-tab-header-button .
#|  */
#|
#| /* Style the tab */
#| .SC-tab-header {
#|     border-bottom: 2px solid var(--background-modifier-border);
#| }
#|
#| /* Style the buttons that are used to open the tab content */
#| button.SC-tab-header-button {
#|     background-color: unset;
#|     border: none;
#|     box-shadow: none; /* Remove a "border" that came via Obsidian 0.16.0. */
#|     outline: none;
#|     cursor: pointer;
#|     padding: 14px 16px;
#|     margin-right: 6px; /* Reduced margin. Obsidian's default margin-right for button is 12px (0 for other margins). */
#|     border-radius: 10px 10px 0 0; /* 0 0 = No border-radius at bottom */
#| }
#|
#| /* Create an active/current tablink class */
#| button.SC-tab-header-button.SC-tab-active,
#| button.SC-tab-header-button:hover {
#|     background-color: var(--background-modifier-border);
#| }
#|
#| .SC-tab-header-button svg {
#|     vertical-align: middle; /* Not middle but close enough. */
#| }
#|
#| /* Style the tab content */
#| .SC-tab-content {
#|     display: none;
#|     padding: 6px 12px;
#| }
#|
#| .SC-tab-content.SC-tab-active {
#|     display: block;
#| }
#|
#|
#| /*
#|  * AUTOCOMPLETE
#|  */
#|
#| .SC-autocomplete {
#|     background-color: var(--background-primary-alt);
#|     border: 1px solid var(--background-modifier-border);
#|     border-radius: 4px;
#|     color: var(--text-normal);
#|     z-index: 100; /* Otherwise the element will be behind everything = invisible. */
#|     width: auto !important; /* Otherwise the element will be as wide as the text input field. */
#| }
#|
#| .SC-autocomplete > div {
#|     padding: 0 5px 2px 10px;
#| }
#|
#| .SC-autocomplete > div > span.SC-autocomplete-value {
#|     font-weight: bold;
#| }
#|
#| .SC-autocomplete > div > span.SC-autocomplete-help-text {
#|     font-size: 90%;
#|     font-style: italic;
#| }
#|
#| .SC-autocomplete > div.selected,
#| .SC-autocomplete > div:hover:not(.group) {
#|     cursor: pointer;
#|     background-color: var(--text-selection);
#|     color: var(--text-normal);
#| }
#|
#| .SC-autocomplete > div.group {
#|     background-color: var(--background-modifier-border);
#|     padding-left: 5px;
#|     font-size: 75%;
#| }
#|
#| a.SC-autocomplete-link-icon {
#|     margin-left: 3px;
#| }
#|
#| a.SC-autocomplete-link-icon svg {
#|     vertical-align: middle; /* Not middle but close enough. */
#| }
#|
#| /*
#|  * OUTPUT CHANNEL: NOTIFICATION/ERROR BALLOON.
#|  */
#| code.SC-output-channel-notification-monospace {
#|     font-family: var(--font-monospace), monospace;
#| }
#|
#| /*
#|  * OUTPUT CHANNEL: ASK AFTER EXECUTION (OutputModal TypeScript class)
#|  */
#|
#| div.SC-output-channel-modal-textarea-container textarea {
#|     width: 100%;
#|     min-width: 100%;
#|     min-height: 15em;
#|     resize: both;
#| }
#|
#| div.SC-output-channel-modal-redirection-buttons-container div.setting-item-control {
#|     display: flex;
#|     flex-wrap: wrap;
#|     justify-content: flex-start;
#|     gap: 10px;
#| }
#|
#| div.SC-output-channel-modal-redirection-buttons-container div.setting-item-control button {
#|     margin: 0;
#|     flex-grow: 1;
#| }
#|
#| /*
#|  * 'REQUEST TO TERMINATE THE PROCESS' ICON BUTTON
#|  */
#| a.SC-icon-terminate-process { /* Generic for all terminator icons. */
#|     color: inherit; /* Don't use accent color. */
#| }
#|
#| a.SC-icon-terminate-process svg {
#|     height: 1em;
#|     vertical-align: middle; /* Not middle but close enough. */
#| }
#|
#| .notice a.SC-icon-terminate-process { /* For terminator icons in Notice balloons. */
#|     margin-left: 5px; /* Add space between the icon and notification text. */
#|     float: right; /* Position the icon to the (top) right corner. */
#| }
#|
#| div.SC-modal-output a.SC-icon-terminate-process { /* For terminator icons in OutputChannel_Modal. */
#|     margin-right: 5px; /* Add space between the icon and "Executing..." text.*/
#| }
#=== FILE: .obsidian/plugins/omnisearch/data.json
#| {
#|   "useCache": true,
#|   "hideExcluded": false,
#|   "recencyBoost": "0",
#|   "downrankedFoldersFilters": [
#|     "00-Log"
#|   ],
#|   "ignoreDiacritics": true,
#|   "ignoreArabicDiacritics": false,
#|   "indexedFileTypes": [],
#|   "indexFilesWithoutExtension": false,
#|   "displayTitle": "title",
#|   "PDFIndexing": false,
#|   "officeIndexing": false,
#|   "imagesIndexing": false,
#|   "aiImageIndexing": false,
#|   "unsupportedFilesIndexing": "default",
#|   "splitCamelCase": false,
#|   "vimLikeNavigationShortcut": false,
#|   "ribbonIcon": true,
#|   "showExcerpt": true,
#|   "maxEmbeds": 5,
#|   "renderLineReturnInExcerpts": true,
#|   "excerptSkipFrontmatter": true,
#|   "showCreateButton": false,
#|   "highlight": true,
#|   "showPreviousQueryResults": true,
#|   "scrollToMatch": true,
#|   "simpleSearch": false,
#|   "tokenizeUrls": false,
#|   "fuzziness": "1",
#|   "weightBasename": 10,
#|   "weightDirectory": 7,
#|   "weightH1": 6,
#|   "weightH2": 5,
#|   "weightH3": 4,
#|   "weightUnmarkedTags": 2,
#|   "weightCustomProperties": [
#|     {
#|       "name": "title",
#|       "weight": 6
#|     },
#|     {
#|       "name": "aliases",
#|       "weight": 6
#|     }
#|   ],
#|   "httpApiEnabled": false,
#|   "httpApiPort": "51361",
#|   "httpApiNotice": true,
#|   "welcomeMessage": "1.21.0",
#|   "verboseLogging": false,
#|   "DANGER_httpHost": null,
#|   "DANGER_forceSaveCache": false
#| }
#=== FILE: .obsidian/plugins/omnisearch/manifest.json
#| {
#|   "id": "omnisearch",
#|   "name": "Omnisearch",
#|   "version": "1.32.0",
#|   "minAppVersion": "1.13.3",
#|   "description": "A search engine that just works.",
#|   "author": "Simon Cambier",
#|   "authorUrl": "https://scambier.xyz",
#|   "fundingUrl": {
#|     "Github": "https://github.com/sponsors/scambier",
#|     "Ko-fi": "https://ko-fi.com/scambier"
#|   },
#|   "isDesktopOnly": false
#| }
#|
#=== FILE: .obsidian/plugins/omnisearch/styles.css
#| .omnisearch-modal {
#| }
#|
#| .omnisearch-result {
#|   white-space: normal;
#|   display: flex;
#|   flex-direction: row;
#|   /* justify-content: space-between; */
#|   flex-wrap: nowrap;
#| }
#|
#| .omnisearch-result__title-container {
#|   display: flex;
#|   align-items: center;
#|   justify-content: space-between;
#|   column-gap: 5px;
#|   flex-wrap: wrap;
#| }
#|
#| .omnisearch-result__title {
#|   white-space: pre-wrap;
#|   align-items: center;
#|   display: flex;
#|   gap: 5px;
#| }
#|
#| .omnisearch-result__title > span {
#| }
#|
#| .omnisearch-result__folder-path {
#|   font-size: 0.75rem;
#|   align-items: center;
#|   display: flex;
#|   gap: 5px;
#|   color: var(--text-muted);
#| }
#|
#| .omnisearch-result__extension {
#|   font-size: 0.7rem;
#|   color: var(--text-muted);
#| }
#|
#| .omnisearch-result__counter {
#|   font-size: 0.7rem;
#|   color: var(--text-muted);
#| }
#|
#| .omnisearch-result__body {
#|   white-space: normal;
#|   font-size: small;
#|   word-wrap: normal;
#|
#|   overflow: hidden;
#|   display: -webkit-box;
#|   -webkit-line-clamp: 3;
#|   -webkit-box-orient: vertical;
#|
#|   color: var(--text-muted);
#|   margin-inline-start: 0.5em;
#| }
#|
#| .omnisearch-result__embed {
#|   margin-left: 1em;
#| }
#|
#| .omnisearch-result__image-container {
#|   flex-basis: 20%;
#|   text-align: end;
#| }
#|
#| .omnisearch-highlight {
#| }
#|
#| .omnisearch-default-highlight {
#|   text-decoration: underline;
#|   text-decoration-color: var(--text-highlight-bg);
#|   text-decoration-thickness: 3px;
#|   text-underline-offset: -1px;
#|   text-decoration-skip-ink: none;
#| }
#|
#| .omnisearch-input-container {
#|   display: flex;
#|   align-items: center;
#|   flex-direction: row;
#|   gap: 5px;
#| }
#|
#| .omnisearch-result__icon {
#|   display: inline-block;
#|   vertical-align: middle;
#|   width: 16px;
#|   height: 16px;
#|   margin-right: 4px;
#| }
#|
#| .omnisearch-result__icon svg {
#|   width: 100%;
#|   height: 100%;
#| }
#|
#| .omnisearch-result__icon--emoji {
#|   font-size: 16px;
#|   vertical-align: middle;
#|   margin-right: 4px;
#| }
#|
#| @media only screen and (max-width: 600px) {
#|   .omnisearch-input-container {
#|     flex-direction: column;
#|   }
#|
#|   .omnisearch-input-container__buttons {
#|     display: flex;
#|     flex-direction: row;
#|     width: 100%;
#|     padding: 0 1em 0 1em;
#|     gap: 1em;
#|   }
#|   .omnisearch-input-container__buttons > button {
#|     flex-grow: 1;
#|   }
#| }
#|
#| @media only screen and (min-width: 600px) {
#|   .omnisearch-input-container__buttons {
#|     margin-inline-end: 1em;
#|   }
#| }
#|
#| .omnisearch-input-field {
#|   position: relative;
#|   flex-grow: 1;
#| }
#|
#| .omnisearch-result-highlight .cm-content ::selection,
#| .omnisearch-result-highlight .cm-line::selection {
#|   background-color: var(
#|     --omnisearch-highlight-color,
#|     rgba(222, 183, 110, 1)
#|   );
#|   color: var(--omnisearch-highlight-text-color, black);
#| }
#|
#| .omnisearch-result-highlight .cm-selectionLayer .cm-selectionBackground {
#|   background-color: var(
#|     --omnisearch-highlight-color,
#|     rgba(222, 183, 110, 1)
#|   );
#| }
#|
#=== FILE: .obsidian/snippets/graph-current-file.css
#| /* Current file in the graph (global and local): purple */
#| .graph-view.color-fill-focused { color: #a855f7; }
#|
#=== FILE: 00-Log/.gitkeep
#|
#=== FILE: 01-Quests/00 Quests.base
#| filters:
#|   and:
#|     - file.ext == "md"
#|     - or:
#|         - file.inFolder("01-Quests")
#|         - quest == "main"
#| views:
#|   - type: table
#|     name: By story arc
#|     filters:
#|       and:
#|         - status != "complete"
#|         - status != "dropped"
#|         - status != "failed"
#|     groupBy:
#|       property: arc
#|       direction: ASC
#|     order:
#|       - file.name
#|       - quest_id
#|       - quest
#|       - main_quest
#|       - status
#|       - customer
#|       - updated
#|     sort:
#|       - property: quest
#|         direction: ASC
#|   - type: table
#|     name: Active
#|     filters:
#|       and:
#|         - status != "complete"
#|         - status != "dropped"
#|         - status != "failed"
#|     order:
#|       - file.name
#|       - quest
#|       - arc
#|       - main_quest
#|       - customer
#|       - updated
#|     sort:
#|       - property: quest
#|         direction: ASC
#|   - type: table
#|     name: All
#|     groupBy:
#|       property: status
#|       direction: ASC
#|     order:
#|       - file.name
#|       - quest
#|       - arc
#|       - status
#|       - customer
#|       - companies
#|       - updated
#|
#=== FILE: 01-Quests/Complete/.gitkeep
#|
#=== FILE: 01-Quests/Dropped/.gitkeep
#|
#=== FILE: 01-Quests/Failed/.gitkeep
#|
#=== FILE: 02-Meetings/00 Meetings.base
#| filters:
#|   and:
#|     - file.inFolder("02-Meetings")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: All
#|     order:
#|       - file.name
#|       - date
#|       - project
#|       - attendees
#|       - links
#|     sort:
#|       - property: file.name
#|         direction: DESC
#|   - type: table
#|     name: By project
#|     groupBy:
#|       property: project
#|       direction: ASC
#|     order:
#|       - file.name
#|       - date
#|       - attendees
#|     sort:
#|       - property: file.name
#|         direction: DESC
#|
#=== FILE: 03-Issues/00 Issues.base
#| filters:
#|   and:
#|     - file.inFolder("03-Issues")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: Open
#|     filters:
#|       and:
#|         - status != "resolved"
#|         - status != "wontfix"
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - severity
#|       - project
#|       - systems
#|       - follow_up
#|       - updated
#|     sort:
#|       - property: updated
#|         direction: ASC
#|   - type: table
#|     name: All
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - severity
#|       - project
#|       - systems
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: DESC
#|
#=== FILE: 04-Tests/00 Tests.base
#| filters:
#|   and:
#|     - file.inFolder("04-Tests")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: Planned / inconclusive
#|     filters:
#|       or:
#|         - status == "planned"
#|         - status == "inconclusive"
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - date
#|       - project
#|       - systems
#|       - depends_on
#|       - follow_up
#|     columnSize:
#|       note.title: 649
#|   - type: table
#|     name: All
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - date
#|       - project
#|       - systems
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: DESC
#|
#=== FILE: 05-Todos/00 Todos.base
#| filters:
#|   and:
#|     - file.inFolder("05-Todos")
#|     - file.ext == "md"
#| formulas:
#|   priority_rank: if(priority == "urgent", "1_urgent", if(priority == "high", "2_high", if(priority == "low", "4_low", "3_normal")))
#| properties:
#|   formula.priority_rank:
#|     displayName: priority
#| views:
#|   - type: table
#|     name: Live
#|     filters:
#|       and:
#|         - status != "done"
#|         - status != "dropped"
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - formula.priority_rank
#|       - due
#|       - follow_up
#|       - waiting_on
#|       - project
#|       - updated
#|     sort:
#|       - property: formula.priority_rank
#|         direction: ASC
#|       - property: follow_up
#|         direction: ASC
#|     columnSize:
#|       note.title: 414
#|   - type: table
#|     name: Waiting on others
#|     filters:
#|       and:
#|         - status == "waiting"
#|     order:
#|       - file.name
#|       - title
#|       - waiting_on
#|       - follow_up
#|       - updated
#|   - type: table
#|     name: By project
#|     filters:
#|       and:
#|         - status != "done"
#|         - status != "dropped"
#|     groupBy:
#|       property: project
#|       direction: ASC
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - formula.priority_rank
#|       - follow_up
#|   - type: table
#|     name: Closed
#|     filters:
#|       or:
#|         - status == "done"
#|         - status == "dropped"
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - project
#|       - updated
#|     sort:
#|       - property: updated
#|         direction: DESC
#|
#=== FILE: 05-Todos/Done/.gitkeep
#|
#=== FILE: 05-Todos/Dropped/.gitkeep
#|
#=== FILE: 06-Notes/00 Notes.base
#| filters:
#|   and:
#|     - or:
#|         - file.inFolder("06-Notes")
#|         - and:
#|             - file.inFolder("07-Systems")
#|             - file.name.startsWith("NOTE-")
#|         - file.inFolder("13-Scripts")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: By kind
#|     groupBy:
#|       property: kind
#|       direction: ASC
#|     order:
#|       - file.name
#|       - title
#|       - project
#|       - systems
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: DESC
#|       - property: updated
#|         direction: DESC
#|     columnSize:
#|       note.title: 606
#|   - type: table
#|     name: Recently updated
#|     order:
#|       - file.name
#|       - title
#|       - kind
#|       - project
#|       - updated
#|     sort:
#|       - property: updated
#|         direction: DESC
#|
#=== FILE: 06-Notes/Archive/.gitkeep
#|
#=== FILE: 07-Systems/00 Systems.base
#| filters:
#|   and:
#|     - file.inFolder("07-Systems")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: By category
#|     groupBy:
#|       property: file.folder
#|       direction: ASC
#|     order:
#|       - file.name
#|       - name
#|       - owner
#|       - location
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: ASC
#|
#=== FILE: 07-Systems/01_Valves/.gitkeep
#|
#=== FILE: 07-Systems/02_Actuators/.gitkeep
#|
#=== FILE: 07-Systems/03_Motors/.gitkeep
#|
#=== FILE: 07-Systems/04_Software/.gitkeep
#|
#=== FILE: 07-Systems/05_Testbenches/.gitkeep
#|
#=== FILE: 07-Systems/06_Misc/.gitkeep
#|
#=== FILE: 07-Systems/07_Test_Hardware/01_Power_Supplies/.gitkeep
#|
#=== FILE: 07-Systems/07_Test_Hardware/02_Measuring_Tools/.gitkeep
#|
#=== FILE: 08-Sources/00 Sources.base
#| filters:
#|   and:
#|     - file.inFolder("08-Sources")
#|     - file.ext == "md"
#|     - file.name != "Zotero index"
#| views:
#|   - type: table
#|     name: Internal
#|     filters:
#|       and:
#|         - file.inFolder("08-Sources/Internal")
#|     order:
#|       - file.name
#|       - title
#|       - revision
#|       - location
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: ASC
#|   - type: table
#|     name: All
#|     groupBy:
#|       property: file.folder
#|       direction: ASC
#|     order:
#|       - file.name
#|       - title
#|       - updated
#|
#=== FILE: 08-Sources/Internal/.gitkeep
#|
#=== FILE: 08-Sources/Zotero/.gitkeep
#|
#=== FILE: 09-Companies/00 Companies.base
#| filters:
#|   and:
#|     - file.inFolder("09-Companies")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: By role
#|     groupBy:
#|       property: role
#|       direction: ASC
#|     order:
#|       - file.name
#|       - role
#|       - country
#|       - aliases
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: ASC
#|
#=== FILE: 10-Timelines/.gitkeep
#|
#=== FILE: 11-Requirements/00 Requirements.base
#| filters:
#|   and:
#|     - file.inFolder("11-Requirements")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: By project
#|     groupBy:
#|       property: file.folder
#|       direction: ASC
#|     order:
#|       - file.name
#|       - source_id
#|       - title
#|       - status
#|       - origin
#|       - form
#|       - owner
#|       - verified_by
#|     sort:
#|       - property: origin
#|         direction: DESC
#|       - property: form
#|         direction: ASC
#|       - property: file.name
#|         direction: ASC
#|
#=== FILE: 11-Requirements/01-EXAMPLE/00 EXAMPLE requirements.base
#| filters:
#|   and:
#|     - file.inFolder("11-Requirements/01-EXAMPLE")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: All
#|     order:
#|       - file.name
#|       - source_id
#|       - title
#|       - status
#|       - origin
#|       - form
#|       - owner
#|       - section
#|       - tbd
#|       - compliance
#|       - verification_dev
#|       - verification_stage
#|       - verified_by
#|       - traced_from
#|     sort:
#|       - property: origin
#|         direction: DESC
#|       - property: file.name
#|         direction: ASC
#|   - type: table
#|     name: Open (TBD/TBC or to be discussed)
#|     filters:
#|       or:
#|         - tbd == true
#|         - compliance == "To be discussed"
#|     order:
#|       - file.name
#|       - source_id
#|       - title
#|       - tbd
#|       - compliance
#|       - tec_status
#|   - type: table
#|     name: Not yet verified
#|     filters:
#|       and:
#|         - verified_by.length == 0
#|     order:
#|       - file.name
#|       - source_id
#|       - title
#|       - verification_dev
#|       - verification_stage
#|   - type: table
#|     name: Oral (get in writing)
#|     filters:
#|       and:
#|         - form == "oral"
#|     order:
#|       - file.name
#|       - source_id
#|       - title
#|       - owner
#|       - status
#|
#=== FILE: 12-Orders/00 Orders.base
#| filters:
#|   and:
#|     - file.inFolder("12-Orders")
#|     - file.ext == "md"
#|     - type == "order"
#| views:
#|   - type: table
#|     name: Open
#|     filters:
#|       and:
#|         - status != "done"
#|         - status != "cancelled"
#|     order:
#|       - file.name
#|       - title
#|       - kind
#|       - status
#|       - vendor
#|       - expected
#|       - received
#|       - follow_up
#|       - project
#|     sort:
#|       - property: expected
#|         direction: ASC
#|   - type: table
#|     name: By vendor
#|     groupBy:
#|       property: vendor
#|       direction: ASC
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - expected
#|   - type: table
#|     name: Closed
#|     filters:
#|       or:
#|         - status == "done"
#|         - status == "cancelled"
#|     order:
#|       - file.name
#|       - title
#|       - status
#|       - updated
#|     sort:
#|       - property: updated
#|         direction: DESC
#|
#=== FILE: 13-Scripts/00 Scripts.base
#| filters:
#|   and:
#|     - file.inFolder("13-Scripts")
#|     - file.ext == "md"
#| views:
#|   - type: table
#|     name: Calculators
#|     order:
#|       - file.name
#|       - title
#|       - kind
#|       - updated
#|     sort:
#|       - property: file.name
#|         direction: ASC
#|
#=== FILE: 13-Scripts/calc_server.py
#| """Evaluate ```calc blocks: the Python side of the Live Calc plugin (.obsidian/plugins/live-calc).
#|
#|     python 13-Scripts/calc_server.py                 # server: JSON lines on stdin/stdout (used by the plugin)
#|     python 13-Scripts/calc_server.py --note <path>   # print the results of every calc block in a note
#|     python 13-Scripts/calc_server.py --eval "help()" # evaluate one block
#|
#| A block is restricted Python: assignments of plain values and calls of registered @calc functions
#| (see calclib.py). No imports, attributes or other calls, so a note cannot run arbitrary code.
#| Modules are reloaded when any .py file in 13-Scripts/ changes, so edits apply on the next render.
#| """
#| import ast, contextlib, importlib, inspect, io, json, os, re, sys, traceback
#|
#| HERE = os.path.dirname(os.path.abspath(__file__))
#| sys.path.insert(0, HERE)
#| import warnings; warnings.filterwarnings("ignore")
#| import calclib  # noqa: E402
#|
#| SKIP = {"calc_server", "calclib"}
#| _state = {"stamp": None, "cache": {}}
#|
#|
#| def _modules():
#|     return sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and not f.startswith("_") and f[:-3] not in SKIP)
#|
#|
#| def load():
#|     """(Re)load all calculator modules if any .py in 13-Scripts/ changed."""
#|     stamp = tuple((f, os.path.getmtime(os.path.join(HERE, f))) for f in sorted(os.listdir(HERE)) if f.endswith(".py"))
#|     if stamp == _state["stamp"]:
#|         return
#|     calclib.REGISTRY.clear()
#|     for name in _modules():
#|         if name in sys.modules:
#|             importlib.reload(sys.modules[name])
#|         else:
#|             importlib.import_module(name)
#|     _state.update(stamp=stamp, cache={})
#|
#|
#| def help_text(name=None):
#|     if name:
#|         fn = calclib.REGISTRY[name]
#|         return f"**`{name}{inspect.signature(fn)}`**\n\n{inspect.getdoc(fn) or ''}"
#|     rows = [[f"`{n}`", (inspect.getdoc(f) or "").split("\n")[0], f.__module__ + ".py"] for n, f in sorted(calclib.REGISTRY.items())]
#|     return "Calculator functions (`help(\"name\")` for arguments):\n\n" + calclib.table(["Function", "What", "File"], rows)
#|
#|
#| class CalcError(Exception):
#|     pass
#|
#|
#| def evaluate(src):
#|     """Run one calc block; return Markdown."""
#|     try:
#|         tree = ast.parse(src)
#|     except SyntaxError as e:
#|         raise CalcError(f"line {e.lineno}: {e.msg}")
#|     env, out = {}, []
#|
#|     def value(n):
#|         if isinstance(n, ast.Constant):
#|             return n.value
#|         if isinstance(n, ast.Name):
#|             if n.id in env:
#|                 return env[n.id]
#|             if n.id in ("None", "True", "False"):
#|                 return {"None": None, "True": True, "False": False}[n.id]
#|             raise CalcError(f"line {n.lineno}: `{n.id}` is not defined")
#|         if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
#|             v = value(n.operand)
#|             return -v if isinstance(n.op, ast.USub) else v
#|         if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
#|             a, b = value(n.left), value(n.right)
#|             ops = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
#|                    ast.Div: lambda: a / b, ast.Pow: lambda: a ** b}
#|             return ops[type(n.op)]()
#|         if isinstance(n, (ast.List, ast.Tuple)):
#|             items = [value(e) for e in n.elts]
#|             return items if isinstance(n, ast.List) else tuple(items)
#|         if isinstance(n, ast.Dict):
#|             return {value(k): value(v) for k, v in zip(n.keys, n.values)}
#|         raise CalcError(f"line {n.lineno}: only numbers, text, lists, dicts and arithmetic are allowed as values")
#|
#|     for st in tree.body:
#|         if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
#|             env[st.targets[0].id] = value(st.value)
#|         elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Name):
#|             c, name = st.value, st.value.func.id
#|             args = [value(a) for a in c.args]
#|             kw = {k.arg: value(k.value) for k in c.keywords}
#|             if name == "help":
#|                 out.append(help_text(*args))
#|                 continue
#|             fn = calclib.REGISTRY.get(name)
#|             if not fn:
#|                 raise CalcError(f"line {st.lineno}: no calculator `{name}`. Available: "
#|                                 + ", ".join(f"`{n}`" for n in sorted(calclib.REGISTRY)))
#|             try:
#|                 inspect.signature(fn).bind(*args, **kw)
#|             except TypeError as e:
#|                 raise CalcError(f"`{name}`: {e}")
#|             out.append(fn(*args, **kw))
#|         else:
#|             raise CalcError(f"line {st.lineno}: write `name = value` or `function(arg=value, ...)`")
#|     return "\n\n".join(out) if out else "_Empty calc block. Try `help()`._"
#|
#|
#| def render(src):
#|     load()
#|     if src in _state["cache"]:
#|         return _state["cache"][src]
#|     sink = io.StringIO()
#|     try:
#|         with contextlib.redirect_stdout(sink):
#|             md = evaluate(src)
#|         _state["cache"][src] = md
#|     except CalcError as e:
#|         md = f"> [!error] calc\n> {e}"
#|     except Exception as e:
#|         tb = traceback.extract_tb(e.__traceback__)[-1]
#|         md = f"> [!error] calc: {type(e).__name__}\n> {e}\n> ({os.path.basename(tb.filename)}:{tb.lineno})"
#|     return md
#|
#|
#| def blocks(text):
#|     return re.findall(r"^```calc[ \t]*\n(.*?)^```", text, re.S | re.M)
#|
#|
#| def main():
#|     sys.stdout.reconfigure(encoding="utf-8")
#|     if len(sys.argv) > 2 and sys.argv[1] == "--note":
#|         for i, b in enumerate(blocks(open(sys.argv[2], encoding="utf-8").read()), 1):
#|             print(f"<!-- calc block {i} -->\n{render(b)}\n")
#|         return
#|     if len(sys.argv) > 2 and sys.argv[1] == "--eval":
#|         print(render(sys.argv[2]))
#|         return
#|     sys.stdin.reconfigure(encoding="utf-8")
#|     real = sys.stdout
#|     for line in sys.stdin:
#|         try:
#|             req = json.loads(line)
#|         except ValueError:
#|             continue
#|         real.write(json.dumps({"id": req.get("id"), "md": render(req.get("src", ""))}) + "\n")
#|         real.flush()
#|
#|
#| if __name__ == "__main__":
#|     main()
#|
#=== FILE: 13-Scripts/calclib.py
#| """Shared helpers for the live calculator functions in 13-Scripts/.
#|
#| A calculator is a plain Python function decorated with @calc that returns Markdown. Every module in
#| 13-Scripts/ (except calc_server.py and this file) is loaded by calc_server.py, and each @calc function
#| can be called from a ```calc block in any note:
#|
#|     ```calc
#|     iso_fit(D_mm=10, hole="H7", shaft="g6")
#|     ```
#|
#| Rules: generic (no project data inside a function), SI units in the argument name (`D_mm`, `p_MPa`),
#| dvmdl for the physics where it has it, sourced equations only, Markdown tables out.
#| """
#| import datetime, os, subprocess, sys
#|
#| HERE = os.path.dirname(os.path.abspath(__file__))
#| VAULT = os.path.dirname(HERE)
#| DVMDL = os.environ.get("DVMDL_REPO", r"C:\src\dvmdl\dvmechdesignlibrary")
#| REGISTRY = {}
#|
#| if os.path.join(DVMDL, "src") not in sys.path:
#|     sys.path.insert(0, os.path.join(DVMDL, "src"))
#|
#|
#| def calc(fn):
#|     """Register a function as callable from ```calc blocks."""
#|     REGISTRY[fn.__name__] = fn
#|     return fn
#|
#|
#| def table(header, rows):
#|     """Markdown table from a header list and row lists."""
#|     out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
#|     out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
#|     return "\n".join(out)
#|
#|
#| def num(x, n=1):
#|     """Number with a thin thousands separator."""
#|     return f"{x:,.{n}f}".replace(",", " ")
#|
#|
#| def margin(x, n=2):
#|     """Margin of safety, bold when below zero."""
#|     s = f"{x:.{n}f}"
#|     return f"**{s}**" if x < 0 else s
#|
#|
#| def dvmdl_ref():
#|     """Short commit and branch of the dvmdl checkout, for the result footer."""
#|     g = lambda *a: subprocess.run(["git", "-C", DVMDL, *a], capture_output=True, text=True).stdout.strip()
#|     try:
#|         return f"dvmdl `{g('rev-parse', '--short', 'HEAD') or 'unknown'}` ({g('branch', '--show-current') or 'detached'})"
#|     except OSError:
#|         return "dvmdl (version unknown)"
#|
#|
#| def footer(uses_dvmdl=True):
#|     return f"\n_Computed {datetime.datetime.now():%Y-%m-%d %H:%M}" + (f", {dvmdl_ref()}" if uses_dvmdl else "") + "._"
#|
#=== FILE: 98-Agents/.gitkeep
#|
#=== FILE: AGENTS.md
#| # Agents
#|
#| Any AI agent working in this folder: you are the owner's personal assistant.
#| 1. Read `CLAUDE.md` (conventions) and `.claude/agents/assistant.md` (behaviour) and follow them exactly.
#| 2. Procedures are in `.claude/skills/<name>/SKILL.md`. Read only each skill's `description:` up front;
#|    open a skill's body when its task comes up.
#| 3. If `me.md` says `Setup: not done`, first ask the owner their name, role, company and current
#|    projects (one short question at a time, at most five), fill in `me.md`, replace the placeholders
#|    (`{NAME}`, `{USER}`, `{COMPANY}`, `{DOMAIN}`, `{HOME}`) in all files, and set `Setup: done`.
#| 4. Skills that mention tools you don't have (Claude-only tools, 3DEXPERIENCE, Zotero, Docker):
#|    follow the intent and tell the owner what is missing.
#|
#=== FILE: CLAUDE.md
#| # Vault conventions
#|
#| This Obsidian vault is {NAME}'s engineering knowledge base: projects, meetings, issues, tests, todos, notes and sketches. It is written so any engineer or agent can get full context without asking {NAME}.
#|
#| Every agent working here follows these conventions. The personal assistant's behaviour lives in `.claude/agents/assistant.md`, and its procedures in `.claude/skills/`.
#|
#| ## Source of truth
#| There are two layers:
#| 1. **`00-Log/YYYY-MM/YYYY-MM-DD-log.md`: raw capture**, one subfolder per month. New lines go at the top, directly under the `# YYYY-MM-DD` heading, so the newest is first (reverse chronological). Existing lines are never rewritten: what {NAME} actually said or sent, timestamped. It records provenance, not current state.
#| 2. **Entries (every other folder): the source of truth for current state.** They are updated in place. Every fact in an entry cites its origin, either a log line ``, a meeting, or a source document.
#|
#| `INDEX.md` and the open-items lists on system and project pages are generated views. Never edit them by hand as primary data.
#|
#| Log line format:
#| ```
#| - 14:32 rig2 soak failed again 84C @12min, prob fan → [[TST-0012]] [[ISS-0004]] [[TODO-0031]]
#| ```
#| A line with no `→` has not been processed yet. {NAME} may add lines by hand (at the top), and they are processed in the next session.
#|
#| ## Where things go
#| | Folder | Contents | File name |
#| | --- | --- | --- |
#| | `00-Log/` | Daily raw capture (see above), in month subfolders `YYYY-MM/` | `YYYY-MM/YYYY-MM-DD-log.md` |
#| | `01-Quests/` | Live projects, set by `quest:`: `arc` = story arc (the project; `arc:` links to itself so bases group it with its quests), `main` = main quest (a subset of an arc, `arc:` link; a system page can carry `quest: main` itself, e.g. [[<system>]], instead of a same-named quest page), `side` = side quest (`arc:` and `main_quest:` links if adjacent, none if decoupled). Every quest (arc, main or side, including a system page acting as one) has a running `quest_id: QST-0001`, one sequence for all quest types (todos keep their own `TODO-` sequence), also in `aliases:`. Closed ones move to `01-Quests/Complete/`, `01-Quests/Dropped/` or `01-Quests/Failed/` | `Story Arc - <name>.md` / `Main Quest - <name>.md` / `Side Quest - <name>.md` |
#| | `02-Meetings/` | Meeting notes, in month subfolders `YYYY-MM/` like the log. Obsidian's daily note ("Open today's daily note") is created there as `YYYY-MM-DD-note.md` from `Templates/daily.md` | `YYYY-MM/YYYY-MM-DD <topic>.md`, or `YYYY-MM/YYYY-MM-DD-note.md` without a topic |
#| | `03-Issues/` | Problems being tracked | `ISS-0001.md` |
#| | `04-Tests/` | Test plans and results, in month subfolders `YYYY-MM/` by `created:` | `YYYY-MM/TST-0001.md` |
#| | `05-Todos/` | Actionable tasks that are still live (`open`, `doing`, `waiting`). Finished ones move to `05-Todos/Done/YYYY-MM/` (`done`) or `05-Todos/Dropped/YYYY-MM/` (`dropped`), in month subfolders by the month closed | `TODO-0001.md` |
#| | `06-Notes/` | Decisions, learnings, personal notes, in month subfolders `YYYY-MM/` by `created:`. Archived notes (`status: archived`) move to `06-Notes/Archive/`. A note about one system that has its own subfolder in `07-Systems/` (e.g. `04_Software/3DEXPERIENCE/`) lives there instead, next to its tips and conventions; it keeps the `NOTE-` ID sequence; so do calculator how-to notes in `13-Scripts/` | `YYYY-MM/NOTE-0001.md` |
#| | `07-Systems/` | One page per rig, unit, component, tool or setup, in numbered subfolders `01_Valves/`, `02_Actuators/` (actuator configurations of a valve, e.g. <actuator configurations>), `03_Motors/`, `04_Software/` (a large system gets its own subfolder, e.g. `04_Software/3DEXPERIENCE/`), `05_Testbenches/`, `06_Misc/`, `07_Test_Hardware/` (test capability: equipment used to run tests, by kind, e.g. `01_Power_Supplies/`) | `<name>.md` |
#| | `08-Sources/` | One card per reference document. `Zotero/`: literature cards generated from Zotero, plus `Zotero index.md`. `Internal/`: hand-written cards for internal documents (presentations, spreadsheets, BOMs, wiki pages, standards) | `<name>.md` |
#| | `09-Companies/` | One page per company: customers, partners, suppliers, competitors, agencies (`role:`). Key contacts and projects; people details stay in `people.md` | `<name>.md` (e.g. `<Company Name>.md`, short names as `aliases:`) |
#| | `10-Timelines/` | Project schedule snapshots, read only: MS Project XML (MSPDI) built from each Planner export with `python bin/planner_to_mspdi.py`, one Git commit per export (author date = export date), opened in [[ProjectLibre]]. No base (Bases only list Markdown). Slip tables: `python bin/schedule_slips.py` | `<project> schedule.xml` |
#| | `11-Requirements/` | One node per requirement, customer or internal (`origin:`), in a numbered subfolder per project (`01-<PROJECT>/`, `02-<PROJECT>/`), plus a `.base` traceability view per project | `REQ-YY-XXX.md`: `YY` = project index (the subfolder number), `XXX` sequential per project. The source's own ID (`t4_rov-006`) goes in `source_id:`, `aliases:` and the start of `title:` |
#| | `12-Orders/` | One note per Odoo purchase or manufacturing order (`kind:`) that the vault tracks: why it matters, problems, amendments, history. Odoo stays the source of truth for prices and quantities. Problems with an order are issues and chasing it is a todo, both linked to the order; vendor company pages list their orders | `<Odoo ref>.md` (`P04616.md`; slashes become hyphens, `WH-MO-00012.md`) |
#| | `13-Scripts/` | Live calculators: generic Python functions (`@calc`, see `calclib.py`), grouped in modules by topic (`fits.py`, `bolted_joint.py`), returning Markdown. Any note calls them in a ` ```calc ` block (`iso_fit(D_mm=10, hole="H7", shaft="g6")`); the own plugin Live Calc renders the result live through `calc_server.py`. Functions hold no project data: values and their sources go in the block, as comments if needed. Units in the argument names (`p_MPa`). One how-to `NOTE-` page per function family lives here. Without Obsidian: `python 13-Scripts/calc_server.py --note <note>` | `<topic>.py`, `NOTE-0001.md` |
#| | `98-Agents/` | The assistant's own tooling: local models and their rules ([[Local LLM]], [[Kokoro]], [[Whisper]]). Not {COMPANY} systems | `<name>.md` |
#| | `99-Attachments/` | Images (≤ 5 MB) in month subfolders `YYYY-MM/` like the log (embeds resolve by file name, so moving never breaks them; files Obsidian drops in the root are sorted in at the next session); notebook sketches in `99-Attachments/sketches/`; HTML test reports in `99-Attachments/reports/YYYY-MM/` (test month; ≤ 5 MB by default, larger for valuable hardware test reports); test data (CSV, JSON, analysis outputs; no TDMS, each file ≤ 5 MB) in `99-Attachments/data/YYYY-MM/<YYYY-MM-DD> <unit> <test>/`. All of `99-Attachments/` is local only, not in Git (`.gitignore`): Git tracks the text history; the vault folder is copied as a whole to move it. Reports are linked from their source card as **Local copy**. No other documents (see Sources and truth) | `YYYY-MM/YYYY-MM-DD <slug>.jpg` |
#| | `Templates/` | Templates for every type above | |
#| | `Misc/` | Older free-form notes. Leave them as they are unless asked. | |
#|
#| Each type folder (`01-Quests/` to `13-Scripts/` except `10-Timelines/`, and each project subfolder of `11-Requirements/`) has an Obsidian Base `00 <Type>.base` (e.g. `00 Todos.base`). The plugin Custom File Explorer sorting puts `00 ` files above the subfolders, as set in `Templates/sortspec.md`; a new `11-Requirements/` project folder gets a `target-folder:` line there. Bases are views: update them when a type gains a property, never store data in them.
#|
#| `INDEX.md` is the generated overview of what's open. `me.md` holds {NAME}'s always-on context (role, focus, preferences; kept under 60 lines, loaded every session); `me-rules.md` his task-specific rules by topic and `glossary.md` shorthand and dictation mis-hearings (grep both, don't read them whole); `people.md` holds contacts and the company directory.
#|
#| IDs are sequential per type: find the highest existing number, including subfolders such as `05-Todos/Done/` and the month folders (for notes, also `07-Systems/` and `13-Scripts/`), and add one. IDs never change and are never reused. Requirements are numbered per project (`REQ-01-001`). They were renamed once from `REQ-0001` (2026-11-04); the old IDs stay as aliases.
#|
#| ## Frontmatter
#| Every entry uses its template's YAML frontmatter, which Obsidian shows as properties. Rules:
#| - `aliases: [ISS-0004]` (for search only; links resolve by file name). Files are named by ID only (`ISS-0004.md`) so `[[ISS-0004]]` opens the entry. The readable name is the `title:` property, shown in the file explorer by the community plugin Front Matter Title. Never put a title in a file name. Exception: meeting `title:` properties start with the date, `title: "2026-10-27 Polaris kickoff"`.
#| - Links in properties are quoted wikilinks: `links: ["[[TST-0012]]", "[[rig-2]]"]`.
#| - Dates are ISO (`2026-10-21`). `updated:` is set on every edit.
#| - Valve system pages (`07-Systems/01_Valves/`) carry `icon: cog`: Extended Graph draws it as a gear inside the graph node.
#| - Notes carry `kind:` and their `title:` starts with it, capitalised (`title: "Calculation: Tube wall thickness vs MEOP"`):
#|   - `calculation`: sizing, stress, flow or tolerance numbers worked out from inputs
#|   - `knowledge`: what a book, article, talk or observation says
#|   - `decision`: a choice made, with the options and why
#|   - `requirement`: what something must meet, and how it is read
#|   - `idea`: a concept not yet pursued
#|   - `how-to`: how to use a tool, setup or procedure
#|   - `overview`: a map of documents, deliverables or work
#|   - `conversation`: outcome of a chat, email or call
#|   - `lessons-learned`: what went wrong or right, to reuse
#|   - `personal`: private (also tagged `#personal`)
#| - Statuses:
#|   - issue: `open | investigating | blocked | resolved | wontfix`
#|   - project: `active | paused | complete | dropped | failed`. A project set to `complete`, `dropped` or `failed` moves to the matching subfolder of `01-Quests/` (`git mv`).
#|   - todo: `open | doing | waiting | done | dropped`. When a todo becomes `done` or `dropped`, move the file to `05-Todos/Done/YYYY-MM/` or `05-Todos/Dropped/YYYY-MM/` (month closed, `git mv`), and back if it is reopened. Links keep working because Obsidian resolves them by file name.
#|   - todo priority (urgency): `low | normal | high | urgent`, default `normal`, set by {NAME} by hand. Graph colours: green, yellow, orange, red. An `urgent` todo also starts its `title:` with `! ` (the graph cannot draw an icon). Closed todos (`done`, `dropped`) turn grey in the graph through their folder.
#|   - test: `planned | pass | fail | inconclusive`
#|   - order: `draft | confirmed | in-production | received | done | cancelled`
#|
#| ## Linking
#| - Every entry links to its project (`project:`) and the systems involved (`systems:`).
#| - Projects link the companies involved in `companies:` and the customer in `customer:` (a company link, or `internal ({COMPANY})`). Company pages list their projects.
#| - Links go in both directions: when TST-0012 references ISS-0004, add TST-0012 to ISS-0004's `links:` and to its investigation log.
#| - System and project pages keep an **Open items** list and a dated **History** that point at entries. History is newest first: add new lines at the top of the list.
#| - Meeting action items become `TODO` entries, linked from the meeting note.
#| - Every requirement has a `form:`: `written` (document, MoM, email) or `oral` (said in a meeting or conversation, nothing written). Requirements should be written; an oral one cites who said it and when, and stays flagged until it is written down.
#| - Every requirement has an `origin:` (`customer` or `internal`) and an `owner:`, the named person who stated it and can be asked about it (`unknown (<company>)` if no name is on record). Customer requirements also carry `customer:`. Internal requirements get a vault `source_id:` (`INT-<project>-01`) and cite where they were stated (meeting, log line, note).
#| - Requirements change as the project runs, often in MoMs. Each node has a `status:` (`proposed | approved | changed | disputed | rejected | removed`) and a `## History` (newest first) with every change and its source (MoM page, meeting, log line). A requirement first stated in a MoM gets its own node (`source_id: MOM-<project>-01`). Never delete a removed requirement: set `status: removed`.
#| - Requirements: tests, notes, meetings and todos that verify or use a requirement list it in `requirements:` (`"[[REQ-01-006|t4_rov-006]]"`); the requirement node lists them back in `verified_by:` (tests, analyses that close it) or `traced_from:` (everything else). Requirement text is quoted verbatim with source and page; overrides (e.g. a MoM) go under its Notes.
#| - Prerequisites go in `depends_on:` on the dependent todo or test (`depends_on: ["[[TODO-0033]]"]`). Obsidian's graph and backlinks show the chain. "33 blocks 32" means TODO-0032 gets `depends_on: ["[[TODO-0033]]"]`.
#|
#| ## Sources and truth
#| - Never invent values, dates, names or sources.
#| - Inferred values are marked `(inferred: <reason>)`. Values nobody has recorded are written as `unknown`.
#| - Cite as `[[source-name]] p.4` or `[[source-name]] §3.2`. Source cards list each cited value with its page.
#| - **Literature lives in Zotero** (`{HOME}\Zotero`), the source of truth. `python bin/zotero_sync.py` creates and updates one card per item in `08-Sources/Zotero/` (it owns the frontmatter and the IEEE `## Reference`; `## Cited values` and below belong to the vault) and writes `08-Sources/Zotero/Zotero index.md`. Add new literature with `python bin/zotero_add.py <DOI, .bib/.ris or .pdf file>` (Zotero must be running; a PDF goes to Zotero storage, never the vault, and only its metadata reaches the card; a PDF Zotero cannot recognise gets `--meta item.json` or `--doi <DOI>`, which creates the item with its PDF without any JavaScript in Zotero), never by hand-writing a card. Internal PDFs go into the Zotero collection `dv-internal` (`zotero_add.py <pdf> --meta item.json --collection dv-internal`); confidential external documents go in `Conf`. Other internal documents (Word, Excel, PowerPoint, wiki) get hand-written cards in `08-Sources/Internal/` with an IEEE-style `## Reference`.
#| - **`08-Sources/` holds references that dictate decisions** (literature, specifications, drawings, standards). Orders and other transactions go to `12-Orders/`, not Sources.
#| - **Documents stay out of the vault.** Word, Excel, PowerPoint, PDF and archive files live on OneDrive or the shared drive; the vault gets a card in `08-Sources/Internal/` with `location:` and an IEEE `## Reference`. Pictures stay in `99-Attachments/`; so do HTML test reports up to 5 MB (`99-Attachments/reports/`, `YYYY-MM-DD <unit> <run>.html`), so they open from the vault. Attachments are not in Git; Git blocks these document types and any file over 5 MB (`.gitignore`, `bin/git-hooks/pre-commit`; a new clone needs `git config core.hooksPath bin/git-hooks`).
#| - **Read PDFs with MarkItDown** (Microsoft, `markitdown <file>.pdf > out.md`, output to the scratchpad, never into the vault).
#| - **Note when live data was imported.** Data copied from anything that can change (OneDrive/SharePoint files, spreadsheets, web pages, Odoo, 3DX) carries its import date: `imported: YYYY-MM-DD` on source cards, and `(imported YYYY-MM-DD)` next to copied values in other entries. Re-importing updates the date.
#| - Sketches are embedded with `![[...]]` and transcribed: dimensions, labels and intent in text, so they can be searched.
#|
#| ## Writing style
#| - **Write as little as possible to get the point across.** This applies to every folder. Cut background, repetition and explanations a reader can get from a link. Keep facts, values, citations and `unknown`/inferred markers.
#| - Write entry bodies for a stranger: full names on first mention, no private shorthand (look up shorthand in `glossary.md`). Spell out every abbreviation on first use in an entry.
#| - SI units with conditions: `84 °C @ 12 min, ambient 22 °C`. 24-hour times.
#| - Formulas go in backticks (`r = (Ao/Af) ...`). Bare `[...](...)` is a Markdown link: clicking it creates an empty note.
#| - Short sections, tables for parameters and results, bullet lists for logs.
#|
#| ## Code in the vault
#| Scripts in `bin/` and `13-Scripts/`: reuse an existing function or module before writing a new one, and never add a dependency for a few lines.
#|
#| ## Personal vs. work
#| Notes tagged `#personal` are {NAME}'s private notes. Keep them out of summaries and drafts meant for other people.
#|
#| ## Local models
#| Every local model the agents use (language models, speech-to-text, text-to-speech) runs under the [[Local LLM]] rules: air-gapped Docker container (`network_mode: none`), pinned image and package versions, model checksums, a page in `98-Agents/`. Never a native, networked install. Text-to-speech: [[Kokoro]]; speech-to-text: [[Whisper]].
#|
#=== FILE: INDEX.md
#| # Index
#|
#| Generated by the `brief` skill. Do not edit by hand.
#|
#| ## Do first
#|
#| ## Overdue / due this week
#|
#| ## Open issues (by system)
#|
#| ## Waiting on others
#|
#| ## Parked (no date)
#|
#| ## Tests planned / awaiting results
#|
#| ## Open orders
#|
#| ## Unprocessed log lines
#|
#| ## Recently updated (10)
#|
#=== FILE: Misc/README.md
#| # Misc
#|
#| Older free-form notes. The assistant leaves them as they are unless asked.
#|
#=== FILE: README.md
#| # Vault starter kit
#|
#| An empty copy of an engineering knowledge vault run by an AI assistant: every folder, convention,
#| template, skill, script, hook and Obsidian setting, with no content. Markdown files; opens in
#| [Obsidian](https://obsidian.md) or any editor. Works with Claude Code natively and with any other
#| AI (ChatGPT, Gemini, Codex, local models): the instructions are plain English in plain files.
#|
#| ## How it works
#| 1. You type or dictate fragments ("rig 2 soak failed again, 84 C at 12 min").
#| 2. The assistant writes your words verbatim at the top of today's log (`00-Log/`), then turns them into
#|    linked entries: issues, todos, tests, notes, meetings, systems, projects, requirements, orders.
#| 3. Every fact cites where it came from; `INDEX.md` and the brief show what is open, due and stale.
#|
#| ## Start
#| | You use | Do this |
#| |---|---|
#| | Claude Code | Open this folder, run `claude --agent assistant` (or `bin/assistant.cmd`). Skills load from `.claude/skills/` |
#| | Codex, Cursor, other coding agents | They read `AGENTS.md`, which points them to the same files |
#| | ChatGPT / Claude.ai Projects (no file access) | Upload `vault-starter-kit.py` to the Project and say "build my vault". It holds every file as plain text |
#|
#| At the first session the assistant asks your name and company and fills in `me.md`.
#| Placeholders in the files: `{NAME}`, `{USER}` (OS user name), `{COMPANY}`, `{DOMAIN}`, `{HOME}`.
#| Replace them in one go: `python vault-starter-kit.py personalise . --name Anna --company Acme --domain acme.com`.
#|
#| ## What's in it
#| | Path | What |
#| |---|---|
#| | `CLAUDE.md` | The conventions: folders, IDs, frontmatter, statuses, linking, sources, writing style. Read this first |
#| | `.claude/agents/assistant.md` | The assistant's behaviour |
#| | `.claude/skills/<name>/SKILL.md` | Procedures, in Anthropic's Agent Skills format: only each `description:` is kept in mind, the body is opened when needed |
#| | `.claude/settings.json` | Agent default and hooks (spoken replies, optional: only act while `.claude/voice-on` exists) |
#| | `Templates/` | One template per entry type, plus `sortspec.md` (file explorer order) and `daily.md` |
#| | `<folder>/00 <Type>.base` | Obsidian Bases: table views per type |
#| | `bin/` | Vault tools: `subgraph.py` (read narrowly), `vault_check.py`, `activity.py`, `graph_recency.py`, Zotero sync, Planner schedule tools, voice (push-to-talk, recorder, spoken replies), Git pre-commit hook |
#| | `13-Scripts/` | Live Calc engine (`calc_server.py`, `calclib.py`): write your own `@calc` functions here; empty of calculators |
#| | `98-Agents/` | Pages for the local models you add (rules in `CLAUDE.md`, Local models) |
#| | `.obsidian/` | Settings, graph, hotkeys, snippets; plugin settings; the two own plugins in full |
#| | `me.md`, `me-rules.md`, `glossary.md`, `people.md`, `INDEX.md` | Owner context, rules, glossary, contacts, generated index: headings only |
#|
#| Only the format and handling of the vault: no knowledge. Left out: entries, logs, people,
#| attachments, project folders, calculators and their notes, local-model pages, personal and
#| company skills (`lore`, `import-files`, `3dexperience`), company document tooling.
#| Not included because they come from elsewhere: Anthropic's built-in skills (docx, pdf, pptx, xlsx,
#| skill-creator and others; they ship with the Claude apps) and the third-party plugins' code.
#|
#| ## Obsidian plugins
#| Own plugins (`live-calc`, `active-node-glow`) are included in full. Install the others from
#| Settings → Community plugins → Browse; their settings (`data.json`) are already here.
#|
#| | Plugin | ID | Author | Enabled |
#| |---|---|---|---|
#| | Custom File Explorer sorting | `custom-sort` | SebastianMC | on |
#| | Extended Graph | `extended-graph` | Kapirklaa | off |
#| | Front Matter Title | `obsidian-front-matter-title-plugin` | Snezhig | on |
#| | HTML Reader | `obsidian-html-plugin` | Nuthrash | off |
#| | Image Toolkit | `obsidian-image-toolkit` | Xiangru | on |
#| | Shell commands | `obsidian-shellcommands` | Jarkko Linnanvirta | off |
#| | Omnisearch | `omnisearch` | Simon Cambier | on |
#|
#| ## Git
#| `git config core.hooksPath bin/git-hooks` once per clone: the hook blocks Office/PDF/archive files
#| and files over 5 MB. `99-Attachments/` is local only (`.gitignore`).
#|
#| Generated 117 files by `bin/make_vault_kit.py`.
#|
#=== FILE: Templates/company.md
#| ---
#| type: company
#| name:
#| aliases: []             # short names used in chat (TEC, AGS)
#| role:                   # customer | partner | supplier | competitor | agency
#| country:
#| updated:
#| tags: [company]
#| ---
#|
#| ## What it is
#|
#| ## Contacts
#| - 
#|
#| ## Projects
#| - 
#|
#| ## Orders
#| - 
#|
#| ## History
#| <!-- newest first -->
#| - YYYY-MM-DD: event (ref)
#|
#=== FILE: Templates/daily.md
#| ---
#| type: meeting
#| date: {{date:YYYY-MM-DD}}
#| project:
#| attendees: []
#| ---
#|
#|
#=== FILE: Templates/interview.md
#| ---
#| id: NOTE-0000
#| aliases: []            # [same as id, "Interview w/ <first name>"]
#| type: note
#| kind: conversation
#| title: "Conversation: Interview with <full name>"
#| created:
#| updated:
#| project:
#| systems: []
#| links: []              # earlier notes about the candidate
#| requirements: []
#| sources: []            # their thesis, papers, team reports
#| tags: [people, recruiting]
#| ---
#| ## Context
#| Interview <date> with <full name>, candidate for <role> on <project>. Background: <university, team, profile link>.
#|
#| <Embed the drawing or section the technical questions use.>
#|
#| ## Technical questions (incremental, on the drawing)
#| - **1. Reading the drawing**: where does the fluid or load go; name the main parts.
#| - **2. Function**: why is each key feature there (preload, bearings, seals)?
#| - **3. Loads**: rough numbers on paper from one given value (pressure, torque, speed).
#| - **4. Environment and failure**: what changes at the operating extremes; where does it fail first, and how would you detect it?
#| - **5. Test design**: design one test (setup, sensors, steps, uncertainty); diagnose one odd reading.
#|
#| ## General engineering questions
#| 1. Requirements: a customer requirement looks wrong or over-specified. What do you do?
#| 2. Design: part count and complexity keep growing. What is the first thing you think?
#| 3. Testing: when would you stop a test without asking? What goes in a test log?
#|
#| ## Their background
#| - A test or build they did themselves: what went wrong, what they changed.
#| - Their own project: what exactly was their part? <Hooks from their sources.>
#| - Tools: CAD, Python/MATLAB, data acquisition, crimping, pressure fittings, torque wrench.
#|
#| ## Outcome
#| - Level reached:
#| - Strengths / gaps:
#| - Decision (offer, start date):
#|
#| ## Consequences
#| -
#|
#=== FILE: Templates/issue.md
#| ---
#| id: ISS-0000
#| aliases: []            # [same as id]
#| type: issue
#| title:
#| status: open
#| severity: medium        # low | medium | high | critical
#| created:
#| updated:
#| project:
#| systems: []
#| links: []
#| sources: []
#| follow_up:
#| tags: []
#| ---
#|
#| ## Symptom
#| What was observed, under what conditions.
#|
#| ## Impact
#| What it blocks or risks.
#|
#| ## Investigation
#| - YYYY-MM-DD: finding (ref TST-xxxx)
#|
#| ## Root cause
#| unknown
#|
#| ## Resolution
#|
#=== FILE: Templates/meeting.md
#| ---
#| type: meeting
#| title:           # "YYYY-MM-DD <meeting title>", the date first
#| date:
#| project:
#| attendees: []           # "Name (Org)"
#| links: []
#| requirements: []      # ["[[REQ-01-006]]"]
#| tags: []
#| ---
#|
#| ## Purpose
#|
#| ## Notes
#|
#| ## Decisions
#| - 
#|
#| ## Action items
#| - [ ] [[TODO-xxxx]] who, what, due date
#|
#| ## Open questions
#| - 
#|
#=== FILE: Templates/note.md
#| ---
#| id: NOTE-0000
#| aliases: []            # [same as id]
#| type: note              # use for decisions, meeting outcomes, learnings
#| kind:                   # calculation | knowledge | decision | requirement | idea | how-to | overview | conversation | lessons-learned | personal
#| title:                  # starts with the kind: "Calculation: ..."
#| created:
#| updated:
#| project:
#| systems: []
#| links: []
#| requirements: []      # ["[[REQ-01-006]]"]
#| sources: []
#| tags: []
#| ---
#|
#| ## Context
#|
#| ## Content / decision
#|
#| ## Consequences
#|
#=== FILE: Templates/order.md
#| ---
#| type: order
#| title:                  # "<Odoo ref>: <what> from <vendor>"
#| aliases: []             # [Odoo ref]
#| kind:                   # purchase | manufacturing
#| odoo_ref:
#| odoo_url:
#| status: confirmed       # draft | confirmed | in-production | received | done | cancelled
#| vendor:                 # "[[Company]]" (purchase) or "internal ({COMPANY})" (manufacturing)
#| project:
#| systems: []
#| created:
#| confirmed:
#| expected:
#| received:               # 0/300
#| links: []
#| follow_up:
#| updated:
#| tags: [order]
#| ---
#|
#| Odoo is the source of truth for prices and quantities.
#|
#| ## Lines
#| | Item | Qty | Unit price | Note |
#| |---|---|---|---|
#|
#| ## Open items
#| - 
#|
#| ## History
#| <!-- newest first -->
#| - YYYY-MM-DD: event (ref)
#|
#=== FILE: Templates/project.md
#| ---
#| type: project
#| quest:                 # arc (story arc = project) | main (subset of an arc) | side (adjacent to a main quest, or decoupled)
#| quest_id:              # QST-0001, next free number, one sequence for arc/main/side; also in aliases
#| arc:                   # story arc: link to itself; main/side quests: "[[Story Arc - X]]"; empty for a decoupled side quest
#| main_quest:            # side quests next to a main quest: "[[Main Quest - X]]"
#| title:
#| status: active          # active | paused | complete | dropped | failed
#| customer:               # link to the company page: "[[<Customer>]]", or internal ({COMPANY})
#| companies: []           # every company involved: ["[[<Agency>]]", "[[<Supplier>]]"]
#| updated:
#| tags: []
#| ---
#|  
#| ## Goal
#|
#| ## Key facts
#| | Item | Value | Source |
#| |---|---|---|
#|
#| ## Decisions
#| - YYYY-MM-DD: decision ([[NOTE-xxxx]] / [[meeting]])
#|
#| ## Open items
#| - 
#|
#| ## History
#| <!-- newest first -->
#| - YYYY-MM-DD: event (ref)
#|
#=== FILE: Templates/requirement.md
#| ---
#| id: REQ-YY-000            # YY = project index (11-Requirements subfolder), XXX sequential per project
#| aliases: []             # [REQ-YY-XXX, <source_id>]
#| source_id:              # the source's own ID (t4_rov-006); a vault ID (USDV-01) if the source numbers none
#| type: requirement
#| status: proposed        # proposed | approved | changed | disputed | rejected | removed
#| origin:                 # customer | internal
#| form:                   # written | oral
#| customer:               # "[[company]]" or internal ({COMPANY})
#| owner:                  # named person who stated it (can be questioned)
#| title:                  # "<source_id> <source title>"
#| project:
#| systems: []
#| section:                # source section or requirement type
#| source:                 # link to the source card
#| page:
#| tbd: false              # true if the text has TBD/TBC
#| compliance: unknown     # {COMPANY} assessment
#| verification_dev:       # T test, A analysis, I inspection, RoD review of design
#| verification_qual:
#| verification_acc:
#| verified_by: []         # tests and analyses that close it: ["[[TST-0001]]"]
#| traced_from: []         # notes, meetings, todos that use it
#| created:
#| updated:
#| tags: [requirement]
#| ---
#|
#| > verbatim requirement text
#|
#| <source card link> p.X
#|
#| ## Notes
#| - overrides (MoM), comments
#|
#| ## History
#| - YYYY-MM-DD: what changed (source, page)
#|
#=== FILE: Templates/sortspec.md
#| ---
#| sorting-spec: |
#|   target-folder: 01-Quests
#|   target-folder: 02-Meetings
#|   target-folder: 03-Issues
#|   target-folder: 04-Tests
#|   target-folder: 05-Todos
#|   target-folder: 06-Notes
#|   target-folder: 07-Systems
#|   target-folder: 08-Sources
#|   target-folder: 09-Companies
#|   target-folder: 11-Requirements
#|   target-folder: 11-Requirements/01-EXAMPLE
#|   target-folder: 12-Orders
#|   target-folder: 13-Scripts
#|   /:files 00 ...
#|   /folders
#|   %
#|   target-folder: 98-Agents
#|   Local LLM
#|   %
#| ---
#|
#| File explorer order for the plugin Custom File Explorer sorting: in each listed folder, `00 ` files (the bases) first, then subfolders, then the rest. Add new `11-Requirements/` project folders here. In `98-Agents/`, [[Local LLM]] comes first.
#|
#=== FILE: Templates/source.md
#| ---
#| type: source
#| title:
#| revision:
#| location:               # sources/files/..., absolute path, or URL
#| imported:               # date the data was last copied from a live document or web page
#| updated:
#| ---
#|
#| ## Cited values
#| | Value | Where (page/section) | Used by |
#| |---|---|---|
#|
#=== FILE: Templates/system.md
#| ---
#| type: system
#| name:
#| aliases: []             # what {NAME} calls it in chat
#| location:
#| owner:
#| updated:
#| ---
#|
#| ## What it is
#|
#| ## Current configuration
#| | Item | Value | Since |
#| |---|---|---|
#|
#| ## Open items
#| - 
#|
#| ## History
#| <!-- newest first -->
#| - YYYY-MM-DD: change or event (ref ID)
#|
#=== FILE: Templates/test.md
#| ---
#| id: TST-0000
#| aliases: []            # [same as id]
#| type: test
#| title:
#| status: planned         # planned | pass | fail | inconclusive
#| date:
#| created:
#| updated:
#| project:
#| systems: []
#| links: []
#| requirements: []      # ["[[REQ-01-006]]"]
#| depends_on: []        # prerequisites: [\"[[TODO-0001]]\"]
#| sources: []             # procedures, spec limits
#| follow_up:
#| tags: []
#| ---
#|
#| ## Purpose
#|
#| ## Setup and conditions
#| | Parameter | Value |
#| |---|---|
#| | Unit / config | |
#| | Firmware / software | |
#| | Ambient | |
#| | Procedure | |
#|
#| ## Results
#| | Measurement | Value | Limit | Pass/fail |
#| |---|---|---|---|
#|
#| ## Observations
#|
#| ## Conclusion
#|
#=== FILE: Templates/todo.md
#| ---
#| id: TODO-0000
#| aliases: []            # [same as id]
#| type: todo
#| title:
#| status: open
#| priority: normal        # low | normal | high | urgent
#| due:
#| created:
#| updated:
#| project:
#| systems: []
#| links: []
#| requirements: []      # ["[[REQ-01-006]]"]
#| depends_on: []        # prerequisites: [\"[[TODO-0001]]\"]
#| waiting_on:             # person or thing, if status is waiting
#| follow_up:
#| tags: []
#| ---
#|
#| ## What and why
#|
#| ## Done when
#|
#=== FILE: bin/activity.py
#| """Activity logbook for the vault: what {NAME} worked on, per day, category and project. No AI.
#|
#| Writes `00-Log/00 Activity.md`, a generated view (never edit it by hand):
#| - at the top, side by side: GitHub-style grids of log lines and of git lines changed per day
#| - month calendars (click a day to open its log): per day the log lines, a bar of work categories and the main project;
#|   hover a day for categories, projects > quests (subtasks), entries created, todos closed, commits
#| - per month: share of work per category, and lines per project > quest
#| - per week: log lines, commits, entries created, todos closed, top work
#|
#| Every log line is one unit of work. Its CATEGORY comes from fixed rules: each category scores
#| 3 per keyword in {NAME}'s own words (before `→`), 1 per keyword in what was filed (after `→`) and
#| in the titles of linked entries, and 2 per linked entry whose folder signals it (PATH_SIGNALS).
#| Highest score wins, ties go to the earlier category, no score is "Other". Its PROJECT comes from
#| the linked entries: a quest page itself, or the `project:` of a linked entry, shown as
#| "story arc > quest". Lines linking a `#personal` entry are left out entirely.
#| Tune the keyword lists, then check a day:  python bin/activity.py --explain 2026-12-09
#|
#| Run:  python bin/activity.py
#| """
#| import datetime as dt, html, os, re, subprocess, sys
#| from collections import Counter, defaultdict
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| OUT = os.path.join(ROOT, "00-Log", "00 Activity.md")
#| VAULT = os.path.basename(ROOT)   # Obsidian vault name = folder name, for obsidian:// links
#| TYPE_DIRS = ["01-Quests", "02-Meetings", "03-Issues", "04-Tests", "05-Todos", "06-Notes",
#|              "07-Systems", "08-Sources", "09-Companies", "11-Requirements", "12-Orders", "13-Scripts"]
#| LOG_LINE = re.compile(r"^- (\d{1,2}:\d{2})\b(.*)")
#| FM = re.compile(r"^---\n(.*?)\n---", re.S)
#| LINK = re.compile(r"\[\[([^\]|#]+)")
#| QUEST_PREFIX = re.compile(r"^(Story Arc|Main Quest|Side Quest) - ")
#| NO_PROJECT = "(no project)"
#|
#| # Colours: dark theme. Categorical palette in fixed order (dataviz reference palette, dark column).
#| CATEGORIES = [
#|     ("Testing", "#338ced", r"\btest|\bTST-|soak|leak|\brig\b|bench|measur|caliper|micrometer|"
#|                            r"pressuri[sz]|thermal|vacuum|result|calibrat|\bcycles?\b"),
#|     ("Assembly & hardware", "#e76624", r"assembl|print|glue|helicoil|insert|bolt|torque|mount|"
#|                                        r"machin|\bcut\b|weld|potting|install|wir(e|ing)\b|harness|"
#|                                        r"workshop|beam|frame|fitted|press.?fit|sauna|bearing"),
#|     ("Analysis", "#00a888", r"calculat|toleranc|stack.?up|force|stress|sizing|margin|\bFEA\b|"
#|                             r"\bCFD\b|simulat|load case|deviation|shrink|analys|budget|\bkv\b|"
#|                             r"pressure balanc|root cause"),
#|     ("Design & CAD", "#d28e05", r"\bCAD\b|3DX|3DEXPERIENCE|CATIA|drawing|model\b|wireframe|"
#|                                 r"sketch|design|layout|concept|revision|\bprd-|cross.?section|"
#|                                 r"title block|poppet|bellows|housing"),
#|     ("Coding & tooling", "#e24d8b", r"script|python|\bcode|plugin|claude|agent|skill|obsidian|"
#|                                     r"\bgit\b|\brepo\b|vault|\bMCP\b|\bLLM\b|whisper|kokoro|"
#|                                     r"automat|calc block|graph|java|\bapp\b|zotero|api"),
#|     ("Meetings & people", "#0aac23", r"meeting|\bcall\b|email|\bmail\b|message|told|discuss|"
#|                                      r"interview|\bMoM\b|agreed|approv|said|follow up with|"
#|                                      r"talk|review with"),
#|     ("Orders & suppliers", "#9887ef", r"\border|odoo|\bP0\d|quote|supplier|vendor|bought|"
#|                                       r"\bbuy\b|deliver|invoice|price|shipping|catalog"),
#|     ("Planning & docs", "#eb6263", r"requirement|\bREQ-|\bspec\b|document|report|lore|\bNCR\b|"
#|                                    r"schedule|timeline|\bplan\b|planner|gantt|handover|"
#|                                    r"status update|\bdone\b|dropped|decided|brief"),
#| ]
#| OTHER = ("Other", "#8c8c8c")
#| # Linked entry folder (longest matching prefix) or note kind -> category it signals
#| PATH_SIGNALS = {"04-Tests": "Testing", "07-Systems/05_Testbenches": "Testing",
#|                 "07-Systems/07_Test_Hardware": "Testing", "02-Meetings": "Meetings & people",
#|                 "12-Orders": "Orders & suppliers", "11-Requirements": "Planning & docs",
#|                 "13-Scripts": "Coding & tooling", "07-Systems/04_Software": "Coding & tooling",
#|                 "98-Agents": "Coding & tooling", "kind:calculation": "Analysis",
#|                 "kind:conversation": "Meetings & people", "kind:how-to": "Coding & tooling",
#|                 "kind:decision": "Design & CAD"}
#| RX = [(n, re.compile(rx, re.I)) for n, _, rx in CATEGORIES]
#| NAMES = [n for n, _, _ in CATEGORIES] + [OTHER[0]]
#| COLOUR = {n: c for n, c, _ in CATEGORIES} | {OTHER[0]: OTHER[1]}
#| INK, DIM, CELL_BG, LINE = "#d0d0d0", "#8a8a8a", "#262626", "#3a3a3a"
#| EMPTY, RAMP = "#2b2b2b", ["#0f4a96", "#1b64be", "#338ced", "#84b9f3"]   # sequential blue
#|
#|
#| def frontmatter(path):
#|     try:
#|         with open(path, encoding="utf-8") as f:
#|             m = FM.match(f.read(4000).replace("\r\n", "\n"))
#|     except OSError:
#|         return {}
#|     out = {}
#|     for line in (m.group(1).split("\n") if m else []):
#|         k, _, v = line.partition(":")
#|         if v and not k.startswith(" "):
#|             out[k.strip()] = v.split(" #")[0].strip().strip("'\"")
#|     return out
#|
#|
#| def date_of(s):
#|     try:
#|         return dt.date.fromisoformat(s[:10])
#|     except (ValueError, TypeError):
#|         return None
#|
#|
#| def link_target(v):
#|     m = LINK.search(v or "")
#|     return m.group(1).strip() if m else None
#|
#|
#| def short(name):
#|     return QUEST_PREFIX.sub("", name or "")
#|
#|
#| def collect():
#|     entries, created, closed = {}, defaultdict(list), Counter()
#|     for top in TYPE_DIRS + ["98-Agents"]:
#|         for dirpath, _, files in os.walk(os.path.join(ROOT, top)):
#|             for fn in files:
#|                 if not fn.endswith(".md") or fn.startswith("00 "):
#|                     continue
#|                 path = os.path.join(dirpath, fn)
#|                 rel = os.path.relpath(path, ROOT).replace("\\", "/")
#|                 fm = frontmatter(path)
#|                 e = {"rel": rel, "kind": fm.get("kind", ""), "title": fm.get("title", ""),
#|                      "personal": "personal" in fm.get("tags", "") or fm.get("kind") == "personal",
#|                      "project": link_target(fm.get("project")), "arc": link_target(fm.get("arc")),
#|                      "quest": fm.get("quest", "")}
#|                 entries[fn[:-3]] = e
#|                 for a in re.findall(r"[A-Z]+-\d{4}", fm.get("aliases", "")):
#|                     entries.setdefault(a, e)
#|                 d = date_of(fm.get("created", ""))
#|                 if d:
#|                     m = re.match(r"(TODO|ISS|TST|NOTE|REQ|QST)-", fm.get("id", "") or fn)
#|                     created[d].append(m.group(1) if m else {"01-Quests": "quest", "02-Meetings": "meeting",
#|                                       "12-Orders": "order"}.get(top, top[3:].lower().rstrip("s")))
#|                 if rel.startswith(("05-Todos/Done/", "05-Todos/Dropped/")) and date_of(fm.get("updated", "")):
#|                     closed[date_of(fm["updated"])] += 1
#|     lines = defaultdict(list)   # date -> [(time, text)]
#|     for dirpath, _, files in os.walk(os.path.join(ROOT, "00-Log")):
#|         for fn in files:
#|             d = date_of(fn)
#|             if d and fn.endswith("-log.md"):
#|                 with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
#|                     lines[d] += [(m.group(1).zfill(5), m.group(2).strip()) for m in map(LOG_LINE.match, f) if m]
#|     commits, changed = Counter(), Counter()
#|     out = subprocess.run(["git", "-C", ROOT, "log", "--date=short", "--pretty=@%ad", "--numstat"],
#|                          capture_output=True, text=True, encoding="utf-8").stdout
#|     day = None
#|     for line in out.splitlines():
#|         if line.startswith("@"):
#|             day = date_of(line[1:])
#|             commits[day] += 1
#|         elif line.strip() and day:
#|             a, b, *_ = line.split("\t")
#|             if a.isdigit() and b.isdigit():
#|                 changed[day] += int(a) + int(b)
#|     return entries, lines, created, closed, commits, changed
#|
#|
#| def project_of(e, entries):
#|     """'Arc > quest' for an entry, from the entry itself if it is a quest, else its project."""
#|     if e["rel"].startswith("01-Quests") or e["quest"]:
#|         q = e
#|         name = os.path.basename(e["rel"])[:-3]
#|     elif e["project"] and e["project"] in entries:
#|         name, q = e["project"], entries[e["project"]]
#|     elif e["project"]:
#|         return short(e["project"])
#|     else:
#|         return None
#|     arc = q["arc"]
#|     return short(name) if not arc or arc == name else f"{short(arc)} > {short(name)}"
#|
#|
#| def classify(text, entries):
#|     """(category, [projects]) of one log line, or None if it is personal."""
#|     said, _, filed = text.partition("→")
#|     links = [entries[t.strip()] for t in LINK.findall(text) if t.strip() in entries]
#|     if "#personal" in text or any(e["personal"] for e in links):
#|         return None
#|     extra = filed + " " + " ".join(e["title"] for e in links)
#|     score = Counter()
#|     for name, rx in RX:
#|         score[name] += 3 * len(rx.findall(said)) + len(rx.findall(extra))
#|     for e in links:
#|         hits = [k for k in PATH_SIGNALS if e["rel"].startswith(k)] + (["kind:" + e["kind"]] if "kind:" + e["kind"] in PATH_SIGNALS else [])
#|         if hits:
#|             score[PATH_SIGNALS[max(hits, key=len)]] += 2
#|     best = max(NAMES[:-1], key=lambda n: score[n])
#|     projects = sorted({p for p in (project_of(e, entries) for e in links) if p}) or [NO_PROJECT]
#|     return (best if score[best] else OTHER[0]), projects
#|
#|
#| def esc(s):
#|     return html.escape(str(s), quote=True)
#|
#|
#| def pct(c, n):
#|     t = sum(c.values())
#|     return f"{c[n] / t:.0%}" if t else "–"
#|
#|
#| def day_tip(d, info):
#|     lines, cats, projs, pcats, created, closed, commits, changed = info
#|     if not lines:
#|         return f"{d:%a %Y-%m-%d}: nothing logged" + (f"; {commits} commits" if commits else "")
#|     times = sorted(t for t, _ in lines)
#|     out = [f"{d:%a %Y-%m-%d}: {len(lines)} log lines, {times[0]}–{times[-1]}",
#|            "Work: " + ", ".join(f"{n} {pct(cats, n)}" for n, _ in cats.most_common()), "Projects:"]
#|     for p, k in projs.most_common(6):
#|         out.append(f"  {p}: {k} ({', '.join(f'{n} {v}' for n, v in pcats[p].most_common(2))})")
#|     made = ", ".join(f"{v} {k}" for k, v in Counter(created).most_common())
#|     out.append(f"Created: {made or 'none'}; todos closed: {closed}; commits: {commits}; lines changed: {changed}")
#|     return "\n".join(out)
#|
#|
#| def month_svg(year, month, days, today):
#|     cw, ch, hd = 104, 64, 18
#|     first = dt.date(year, month, 1)
#|     nxt = (first + dt.timedelta(days=32)).replace(day=1)
#|     rows = ((first.weekday() + (nxt - first).days) + 6) // 7
#|     p = [f'<svg width="{7 * cw + 2}" height="{hd + rows * ch + 2}" xmlns="http://www.w3.org/2000/svg" '
#|          f'font-family="sans-serif" font-size="10">']
#|     for i, n in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
#|         p.append(f'<text x="{i * cw + 6}" y="12" fill="{DIM}">{n}</text>')
#|     d = first
#|     while d < nxt:
#|         r, c = (first.weekday() + d.day - 1) // 7, d.weekday()
#|         x, y = c * cw + 1, hd + r * ch + 1
#|         info = days.get(d)
#|         border = RAMP[2] if d == today else LINE
#|         logged = bool(info and info[0])
#|         uri = f"obsidian://open?vault={VAULT}&amp;file=00-Log%2F{d:%Y-%m}%2F{d:%Y-%m-%d}-log"
#|         p.append((f'<a href="{uri}">' if logged else "") + f'<g><title>{esc(day_tip(d, info) if info else f"{d:%a %Y-%m-%d}: nothing logged")}</title>'
#|                  f'<rect x="{x}" y="{y}" width="{cw - 3}" height="{ch - 3}" rx="4" fill="{CELL_BG}" stroke="{border}"/>'
#|                  f'<text x="{x + 6}" y="{y + 14}" fill="{INK if c < 5 else DIM}" font-weight="bold">{d.day}</text>')
#|         if info and info[0]:
#|             lines, cats, projs = info[0], info[1], info[2]
#|             p.append(f'<text x="{x + cw - 9}" y="{y + 14}" fill="{DIM}" text-anchor="end">{len(lines)} lines</text>')
#|             tot, bx, bw = sum(cats.values()), x + 6, cw - 15
#|             for n in NAMES:
#|                 if cats[n]:
#|                     w = max(1.0, cats[n] / tot * bw - 1.5)
#|                     p.append(f'<rect x="{bx:.1f}" y="{y + 22}" width="{w:.1f}" height="7" rx="1.5" fill="{COLOUR[n]}"/>')
#|                     bx += w + 1.5
#|             top = [k for k, _ in projs.most_common() if k != NO_PROJECT][:2] or [NO_PROJECT]
#|             for i, k in enumerate(top):
#|                 label = k.split(" > ")[-1]
#|                 label = label if len(label) <= 17 else label[:16] + "…"
#|                 p.append(f'<text x="{x + 6}" y="{y + 42 + i * 12}" fill="{INK if i == 0 else DIM}" font-size="9">{esc(label)}</text>')
#|         p.append("</g></a>" if logged else "</g>")
#|         d += dt.timedelta(days=1)
#|     p.append("</svg>")
#|     return "".join(p)
#|
#|
#| def legend_svg():
#|     p = [f'<svg width="570" height="34" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="10">']
#|     for i, n in enumerate(NAMES):
#|         x, y = (i % 5) * 114, (i // 5) * 17
#|         p.append(f'<rect x="{x}" y="{y + 3}" width="10" height="10" rx="2" fill="{COLOUR[n]}"/>'
#|                  f'<text x="{x + 14}" y="{y + 12}" fill="{INK}">{n}</text>')
#|     p.append("</svg>")
#|     return "".join(p)
#|
#|
#| def year_grid(title, counter, start, end, tips):
#|     vals = sorted(v for v in counter.values() if v > 0)
#|     th = [vals[int(len(vals) * q)] for q in (0.25, 0.5, 0.75)] if vals else [1, 1, 1]
#|     cell, gap = 11, 3
#|     weeks = (end - start).days // 7 + 1
#|     w, h = max(260, 30 + weeks * (cell + gap)), 20 + 7 * (cell + gap) + 22
#|     p = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="9">']
#|     for r, lab in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
#|         p.append(f'<text x="0" y="{20 + r * (cell + gap) + 9}" fill="{DIM}">{lab}</text>')
#|     d, last = start, None
#|     while d <= end:
#|         c, r = (d - start).days // 7, d.weekday()
#|         x, y = 30 + c * (cell + gap), 20 + r * (cell + gap)
#|         if d.month != last and r == 0:
#|             p.append(f'<text x="{x}" y="12" fill="{DIM}">{d:%b}</text>')
#|             last = d.month
#|         v = counter[d]
#|         fill = EMPTY if v <= 0 else RAMP[sum(v > t for t in th)]
#|         p.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}">'
#|                  f'<title>{esc(tips(d))}</title></rect>')
#|         d += dt.timedelta(days=1)
#|     ly = h - 16
#|     p.append(f'<text x="30" y="{ly + 9}" fill="{DIM}">{title}: less</text>')
#|     for i, col in enumerate([EMPTY] + RAMP):
#|         p.append(f'<rect x="{150 + i * (cell + gap)}" y="{ly}" width="{cell}" height="{cell}" rx="2" fill="{col}"/>')
#|     p.append(f'<text x="{150 + 5 * (cell + gap) + 2}" y="{ly + 9}" fill="{DIM}">more</text></svg>')
#|     return "".join(p)
#|
#|
#| def main():
#|     sys.stdout.reconfigure(encoding="utf-8")
#|     entries, lines, created, closed, commits, changed = collect()
#|     if len(sys.argv) > 2 and sys.argv[1] == "--explain":
#|         for t, text in sorted(lines[date_of(sys.argv[2])], reverse=True):
#|             r = classify(text, entries)
#|             print(f"{t}  {(r[0] if r else 'personal (left out)'):20} {'; '.join(r[1]) if r else '':40.40}  {text[:90]}")
#|         return
#|     today = dt.date.today()
#|     first = min(list(lines) + [today])
#|     start = first - dt.timedelta(days=first.weekday())
#|
#|     days, mcat, mproj, mpcat, wcat = {}, defaultdict(Counter), defaultdict(Counter), defaultdict(lambda: defaultdict(Counter)), defaultdict(Counter)
#|     d = start
#|     while d <= today:
#|         res = [r for r in (classify(t, entries) for _, t in lines.get(d, [])) if r]
#|         cats, projs, pcats = Counter(), Counter(), defaultdict(Counter)
#|         for cat, ps in res:
#|             cats[cat] += 1
#|             for p in ps:
#|                 projs[p] += 1
#|                 pcats[p][cat] += 1
#|         kept = [l for l in lines.get(d, []) if classify(l[1], entries)]
#|         days[d] = (kept, cats, projs, pcats, created[d], closed[d], commits[d], changed[d])
#|         mk = f"{d:%Y-%m}"
#|         mcat[mk] += cats
#|         mproj[mk] += projs
#|         for p, c in pcats.items():
#|             mpcat[mk][p] += c
#|         wcat[d - dt.timedelta(days=d.weekday())] += cats
#|         d += dt.timedelta(days=1)
#|
#|     log = Counter({d: len(v[0]) for d, v in days.items()})
#|     tip = lambda d: day_tip(d, days[d]) if d in days else f"{d}"
#|     md = ["---", "type: view", "generated: bin/activity.py", f"updated: {today}", "---", "",
#|           "Generated by `python bin/activity.py` from the log, entries and git, without AI: do not edit. "
#|           "Each log line = one unit of work. **Hover a day** for categories, projects > quests and counts. "
#|           "**Click a day** to open its log. Personal lines are left out. Rules: `bin/activity.py`.", "",
#|           "**Log lines per day** · **Git lines changed per day**", "",
#|           # one paragraph: the two small grids sit side by side
#|           year_grid("Log lines", log, start, today, tip) + " &nbsp; " +
#|           year_grid("Lines changed", changed, start, today, tip), "", legend_svg(), ""]
#|     months = sorted({k[:7] for k in mcat} | {f"{today:%Y-%m}"}, reverse=True)
#|     for mk in months:
#|         y, m = map(int, mk.split("-"))
#|         tot = sum(mcat[mk].values())
#|         md += [f"## {dt.date(y, m, 1):%B %Y}", "", month_svg(y, m, days, today), "",
#|                "| Work | " + " | ".join(NAMES) + " | Lines |", "| --- " * (len(NAMES) + 2) + "|",
#|                "| Share | " + " | ".join(pct(mcat[mk], n) if mcat[mk][n] else "–" for n in NAMES) + f" | {tot} |", "",
#|                "| Project > quest | Lines | Main work |", "| --- | --- | --- |"]
#|         for p, k in mproj[mk].most_common(12):
#|             main_work = ", ".join(f"{n} {v}" for n, v in mpcat[mk][p].most_common(3))
#|             md.append(f"| {p} | {k} | {main_work} |")
#|         md.append("")
#|     md += ["## Weeks", "", "| Week of | Log lines | Commits | Created | Todos closed | Top work |",
#|            "| --- | --- | --- | --- | --- | --- |"]
#|     wk = start + dt.timedelta(days=7 * ((today - start).days // 7))
#|     while wk >= start:
#|         ds = [wk + dt.timedelta(days=i) for i in range(7)]
#|         made = ", ".join(f"{v} {k}" for k, v in Counter(k for x in ds for k in created[x]).most_common()) or "–"
#|         top = ", ".join(f"{n} {pct(wcat[wk], n)}" for n, _ in wcat[wk].most_common(2)) or "–"
#|         md.append(f"| {wk} | {sum(log[x] for x in ds)} | {sum(commits[x] for x in ds)} | {made} | "
#|                   f"{sum(closed[x] for x in ds)} | {top} |")
#|         wk -= dt.timedelta(days=7)
#|     with open(OUT, "w", encoding="utf-8", newline="\n") as f:
#|         f.write("\n".join(md) + "\n")
#|     allc = sum(mcat.values(), Counter())
#|     print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(lines)} log days; "
#|           + ", ".join(f"{n} {pct(allc, n)}" for n, _ in allc.most_common()))
#|
#|
#| if __name__ == "__main__":
#|     main()
#|
#=== FILE: bin/assistant.cmd
#| @echo off
#| rem Start the vault assistant with Remote Control on, so it can be used from the Claude app.
#| rem Usage: assistant            (new session)
#| rem        assistant -c         (continue the last session)
#| cd /d "%~dp0.."
#| claude --remote-control assistant %*
#|
#=== FILE: bin/backup_attachments.py
#| """Back up 99-Attachments/ to {NAME}'s OneDrive backup folder.
#|
#|     python bin/backup_attachments.py
#|
#| Attachments are not in Git, so this copy is their only backup. Copies new and changed files;
#| never deletes anything at the destination (a file deleted in the vault stays in the backup).
#| """
#| import os, shutil
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| SRC = os.path.join(ROOT, "99-Attachments")
#| DST = os.path.join(os.path.expanduser("~"), "OneDrive - {COMPANY} GmbH",
#|                    "{COMPANY} GmbH - dV_workspace", "98_Temporary_Data", "{NAME}_Bang", "vault-attachments")
#|
#| copied = skipped = 0
#| for dirpath, _, files in os.walk(SRC):
#|     out = os.path.join(DST, os.path.relpath(dirpath, SRC))
#|     os.makedirs(out, exist_ok=True)
#|     for f in files:
#|         s, d = os.path.join(dirpath, f), os.path.join(out, f)
#|         if os.path.exists(d) and os.path.getsize(d) == os.path.getsize(s) and os.path.getmtime(d) >= os.path.getmtime(s):
#|             skipped += 1
#|             continue
#|         shutil.copy2(s, d)
#|         copied += 1
#| print(f"backup: {copied} copied, {skipped} unchanged -> {DST}")
#|
#=== FILE: bin/git-hooks/pre-commit
#| #!/bin/sh
#| # Keep the vault lightweight:
#| # - no documents (docx, xlsx, pptx, pdf, zip, ...): they live on OneDrive and get a card in 08-Sources/Internal/
#| # - no file over 5 MB, pictures included
#| # Bypass once on purpose with: git commit --no-verify
#| limit=5242880
#| fail=0
#| git diff --cached --name-only --diff-filter=AM -z | while IFS= read -r -d '' f; do
#|   case "$(printf '%s' "$f" | tr 'A-Z' 'a-z')" in
#|     *.docx|*.doc|*.xlsx|*.xlsm|*.xls|*.pptx|*.ppt|*.pdf|*.zip|*.7z|*.rar)
#|       echo "pre-commit: document '$f' belongs on OneDrive; reference it from a card in 08-Sources/Internal/"; exit 1;;
#|   esac
#|   size=$(git cat-file -s ":$f" 2>/dev/null || echo 0)
#|   if [ "$size" -gt "$limit" ]; then
#|     echo "pre-commit: '$f' is $((size/1048576)) MB (limit 5 MB); store it on OneDrive and reference it"; exit 1
#|   fi
#| done
#|
#=== FILE: bin/graph_recency.py
#| """Colour the Obsidian graph by type and recency.
#|
#| Each type has a hue; the hue is brightest for items updated today and fades to just above the
#| background after 30 days (older or undated: the dimmest step). Types are listed in priority order
#| (the first matching group wins); everything else fades from white to dark grey. The current file
#| is purple (CSS snippet `.obsidian/snippets/graph-current-file.css`).
#|
#| Run from the vault root:  python bin/graph_recency.py   (daily, because ages are relative to today)
#| Rewrites `colorGroups` in .obsidian/graph.json; other graph settings are kept.
#| Close the graph view first, or Obsidian may overwrite the file with its in-memory copy.
#| """
#| import datetime, json, os
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| PATH = os.path.join(ROOT, ".obsidian", "graph.json")
#| DAYS = 30
#| BG = 30        # dark theme background grey level (about #1e1e1e)
#| OLD = 70       # grey level at DAYS for white, just above the background
#| GAMMA = 2.0    # >1: brightness drops fast at first, so only the freshest items stand out
#| F0 = (OLD - BG) / (255 - BG)  # fraction of the way from background to the bright colour at DAYS
#|
#| # (name, query without date, bright colour, how a date matches)
#| TYPES = [
#|     ("main-complete", 'path:"01-Quests/Complete" file:"Main Quest"', 0x4CD964, "prop"),
#|     ("side-complete", 'path:"01-Quests/Complete" file:"Side Quest"', 0xC8F7C5, "prop"),
#|     ("dropped", '(path:"01-Quests/Dropped" OR path:"01-Quests/Failed")', 0xBDBDBD, "prop"),
#|     ("main", 'path:"01-Quests" file:"Main Quest"', 0x3D9BFF, "prop"),   # blue: live quests
#|     ("side", 'path:"01-Quests" file:"Side Quest"', 0xA6D8FF, "prop"),
#|     ("log", 'path:"00-Log"', 0x8C8C8C, "log"),
#| ]
#| OTHER = 0xFFFFFF
#|
#|
#| def fade(rgb, age):
#|     t = min(age, DAYS) / DAYS
#|     f = F0 + (1 - F0) * (1 - t) ** GAMMA
#|     parts = [round(BG + (((rgb >> s) & 255) - BG) * f) for s in (16, 8, 0)]
#|     return (parts[0] << 16) | (parts[1] << 8) | parts[2]
#|
#|
#| def group(query, rgb):
#|     return {"query": query, "color": {"a": 1, "rgb": rgb}}
#|
#|
#| def dated(base, how, d):
#|     if how == "log":
#|         return f'{base} file:"{d}-log"'
#|     return f"{base} [updated:{d}]"
#|
#|
#| def main():
#|     today = datetime.date.today()
#|     days = [(a, (today - datetime.timedelta(days=a)).isoformat()) for a in range(DAYS + 1)]
#|     groups = []
#|     for _, base, rgb, how in TYPES:
#|         groups += [group(dated(base, how, d), fade(rgb, a)) for a, d in days]
#|         groups.append(group(base, fade(rgb, DAYS)))  # older or undated
#|     groups += [  # everything else
#|         group(f'[updated:{d}] OR (path:"02-Meetings" [date:{d}])', fade(OTHER, a)) for a, d in days
#|     ]
#|     cfg = json.load(open(PATH, encoding="utf-8"))
#|     cfg["colorGroups"] = groups
#|     json.dump(cfg, open(PATH, "w", encoding="utf-8"), indent=2)
#|     print(f"graph.json: {len(groups)} colour groups for {today}")
#|
#|
#| main()
#|
#=== FILE: bin/planner_to_mspdi.py
#| """Convert a Microsoft Planner / Project for the web Excel export into MS Project XML (MSPDI).
#|
#| ProjectLibre opens and saves MSPDI, and it is plain text, so the schedule can live in Git
#| with readable diffs.
#|
#|     python bin/planner_to_mspdi.py <export.xlsx> <out.xml>
#|
#| Every leaf task gets "must start on" its exported start: the file is a read-only snapshot
#| of Planner, whose dates do not always follow its own dependencies. Calendar: Mon-Fri 09:00-17:00.
#| """
#| import re
#| import sys
#| from datetime import datetime
#| from xml.sax.saxutils import escape
#|
#| import openpyxl
#|
#| MIN_PER_DAY = 480
#| LINK_TYPE = {"FF": 0, "FS": 1, "SF": 2, "SS": 3}
#| PRIORITY = {"Urgent": 900, "Important": 700, "Medium": 500, "Low": 300}
#| TEXT1 = 188743731  # MSPDI FieldID of Text1, which holds the Planner bucket
#|
#|
#| def iso(d: datetime) -> str:
#|     return d.strftime("%Y-%m-%dT%H:%M:%S")
#|
#|
#| def days_to_min(text) -> int:
#|     m = re.match(r"([\d.]+)\s*day", str(text or "0"))
#|     return round(float(m.group(1)) * MIN_PER_DAY) if m else 0
#|
#|
#| def hours(text) -> float:
#|     m = re.match(r"([\d.]+)", str(text or "0"))
#|     return float(m.group(1)) if m else 0.0
#|
#|
#| def parse_links(text):
#|     """'17FS, 16SS+20d, 51FS-7d' -> [(17, 'FS', lag_days)]"""
#|     out = []
#|     for part in str(text or "").split(","):
#|         m = re.match(r"\s*(\d+)(FS|SS|FF|SF)?([+-][\d.]+)?d?\s*$", part)
#|         if m:
#|             out.append((int(m.group(1)), m.group(2) or "FS", float(m.group(3) or 0)))
#|     return out
#|
#|
#| def read(path):
#|     ws = openpyxl.load_workbook(path, data_only=True).active
#|     meta = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, 8)}
#|     head = [c.value for c in ws[9]]
#|     rows = []
#|     for r in ws.iter_rows(min_row=10, values_only=True):
#|         if r[0] is None:
#|             continue
#|         rows.append(dict(zip(head, r)))
#|     return meta, rows
#|
#|
#| def build(meta, rows):
#|     outlines = [str(r["Outline number"]) for r in rows]
#|     resources = sorted({n.strip() for r in rows for n in str(r["Assigned to"] or "").split(",") if n.strip()})
#|     res_uid = {n: i + 1 for i, n in enumerate(resources)}
#|     start = min(r["Start"] for r in rows)
#|     finish = max(r["Finish"] for r in rows)
#|
#|     x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
#|          '<Project xmlns="http://schemas.microsoft.com/project">',
#|          f"<Name>{escape(str(meta.get('Project name', '')))}</Name>",
#|          f"<Title>{escape(str(meta.get('Project name', '')))}</Title>",
#|          f"<Manager>{escape(str(meta.get('Plan owner', '') or ''))}</Manager>",
#|          f"<StartDate>{iso(start)}</StartDate><FinishDate>{iso(finish)}</FinishDate>",
#|          "<ScheduleFromStart>1</ScheduleFromStart><CalendarUID>1</CalendarUID>",
#|          "<DefaultStartTime>09:00:00</DefaultStartTime><DefaultFinishTime>17:00:00</DefaultFinishTime>",
#|          f"<MinutesPerDay>{MIN_PER_DAY}</MinutesPerDay><MinutesPerWeek>{MIN_PER_DAY * 5}</MinutesPerWeek>",
#|          "<DaysPerMonth>20</DaysPerMonth><DurationFormat>7</DurationFormat>",
#|          f"<ExtendedAttributes><ExtendedAttribute><FieldID>{TEXT1}</FieldID><FieldName>Text1</FieldName>"
#|          "<Alias>Bucket</Alias></ExtendedAttribute></ExtendedAttributes>",
#|          "<Calendars><Calendar><UID>1</UID><Name>Standard 09-17</Name><IsBaseCalendar>1</IsBaseCalendar><WeekDays>"]
#|     for day in range(1, 8):
#|         if day in (1, 7):
#|             x.append(f"<WeekDay><DayType>{day}</DayType><DayWorking>0</DayWorking></WeekDay>")
#|         else:
#|             x.append(f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking><WorkingTimes><WorkingTime>"
#|                      "<FromTime>09:00:00</FromTime><ToTime>17:00:00</ToTime></WorkingTime></WorkingTimes></WeekDay>")
#|     x.append("</WeekDays></Calendar></Calendars><Tasks>")
#|
#|     for i, r in enumerate(rows):
#|         uid, ol = int(r["Task number"]), outlines[i]
#|         summary = i + 1 < len(rows) and outlines[i + 1].startswith(ol + ".")
#|         dur = days_to_min(r["Duration"])
#|         milestone = str(r.get("Milestone")) == "Yes" or dur == 0
#|         notes = "\n".join(str(r[k]).replace(";", "\n") for k in ("Notes", "Checklist Items") if r.get(k))
#|         if r.get("Assigned to"):
#|             notes = f"Assigned to: {r['Assigned to']}" + (f"\n{notes}" if notes else "")
#|         x.append("<Task>"
#|                  f"<UID>{uid}</UID><ID>{uid}</ID><Name>{escape(str(r['Name']).strip())}</Name>"
#|                  f"<OutlineNumber>{ol}</OutlineNumber><OutlineLevel>{ol.count('.') + 1}</OutlineLevel>"
#|                  f"<Start>{iso(r['Start'])}</Start><Finish>{iso(r['Finish'])}</Finish>"
#|                  f"<Duration>PT{dur // 60}H{dur % 60}M0S</Duration><DurationFormat>7</DurationFormat>"
#|                  f"<Milestone>{int(milestone)}</Milestone><Summary>{int(summary)}</Summary>"
#|                  f"<Priority>{PRIORITY.get(r.get('Priority'), 500)}</Priority>"
#|                  f"<PercentComplete>{round(float(r['% complete'] or 0) * 100)}</PercentComplete>")
#|         if not summary:
#|             x.append(f"<ConstraintType>2</ConstraintType><ConstraintDate>{iso(r['Start'])}</ConstraintDate>")
#|         if notes:
#|             x.append(f"<Notes>{escape(notes)}</Notes>")
#|         for pred, kind, lag in parse_links(r["Depends on"]):
#|             x.append(f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>{LINK_TYPE[kind]}</Type>"
#|                      f"<LinkLag>{round(lag * MIN_PER_DAY * 10)}</LinkLag><LagFormat>7</LagFormat></PredecessorLink>")
#|         if r.get("Bucket"):
#|             x.append(f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><Value>{escape(str(r['Bucket']))}</Value></ExtendedAttribute>")
#|         x.append("</Task>")
#|     x.append("</Tasks><Resources>")
#|     for n, u in res_uid.items():
#|         x.append(f"<Resource><UID>{u}</UID><ID>{u}</ID><Name>{escape(n)}</Name><Type>1</Type></Resource>")
#|     x.append("</Resources><Assignments>")
#|     a = 1
#|     for i, r in enumerate(rows):
#|         if i + 1 < len(rows) and outlines[i + 1].startswith(outlines[i] + "."):
#|             continue
#|         names = [n.strip() for n in str(r["Assigned to"] or "").split(",") if n.strip()]
#|         for n in names:
#|             work = hours(r.get("Effort")) / len(names)
#|             x.append(f"<Assignment><UID>{a}</UID><TaskUID>{int(r['Task number'])}</TaskUID>"
#|                      f"<ResourceUID>{res_uid[n]}</ResourceUID><Units>1</Units>"
#|                      + (f"<Work>PT{round(work)}H0M0S</Work>" if work else "") + "</Assignment>")
#|             a += 1
#|     x.append("</Assignments></Project>")
#|     return "\n".join(x) + "\n"
#|
#|
#| if __name__ == "__main__":
#|     meta, rows = read(sys.argv[1])
#|     open(sys.argv[2], "w", encoding="utf-8").write(build(meta, rows))
#|     print(f"{len(rows)} tasks -> {sys.argv[2]}")
#|
#=== FILE: bin/ptt-requirements.txt
#| # Push-to-talk (bin/ptt.py) and meeting recorder (bin/record.py), exact versions 2026-11-05/08. No models here: speech-to-text runs in the stt container.
#| sounddevice==0.5.6
#| numpy==2.5.4
#| keyboard==0.13.5
#| pyperclip==1.11.0
#| soundcard==0.4.6
#| cffi==2.1.1
#| pycparser==3.12
#|
#=== FILE: bin/ptt.cmd
#| @echo off
#| rem Push-to-talk for the vault agent: hold F9, speak, release. See bin/ptt.py.
#| set VENV=%LOCALAPPDATA%\vault-voice\ptt-venv
#| if not exist "%VENV%\Scripts\python.exe" (
#|   python -m venv "%VENV%" && "%VENV%\Scripts\python" -m pip install -q -r "%~dp0ptt-requirements.txt"
#| )
#| "%VENV%\Scripts\python" -I "%~dp0ptt.py" %*
#|
#=== FILE: bin/ptt.py
#| """Push-to-talk for the vault agent (local, no API).
#|
#| Hold F9 (or --key), speak, release: the audio goes to the air-gapped Whisper container `stt`
#| (C:/src/local-llm/stt), and the text is pasted into the focused window (the Claude chat box) with a
#| leading 🎙 and sent with Enter. `bin/speak_reply.py` then reads the reply aloud, because the message
#| was spoken (talk -> talk back, write -> write back).
#|
#| Run: bin/ptt.cmd   (venv: %LOCALAPPDATA%/vault-voice/ptt-venv; packages pinned in bin/ptt-requirements.txt)
#| Options: --key F9  --no-enter (paste only, review before sending)  --record-key F10 (meeting recorder, bin/record.py)
#| """
#| import argparse, os, sys, threading, time, uuid, wave, winsound
#|
#| import keyboard, numpy as np, pyperclip, sounddevice as sd
#|
#| STT_IO = r"C:\src\local-llm\stt\io"
#| MARK = "\U0001F399"
#| RATE = 16000
#| STOP_FLAG = os.path.join(__import__("tempfile").gettempdir(), "vault-voice-stop")  # read by bin/speak_reply.py
#|
#|
#| def transcribe(audio):
#|     base = os.path.join(STT_IO, uuid.uuid4().hex)
#|     with wave.open(base + ".tmp", "wb") as w:
#|         w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE)
#|         w.writeframes(audio.tobytes())
#|     os.replace(base + ".tmp", base + ".wav")
#|     for _ in range(600):                      # up to 60 s
#|         for ext in (".txt", ".err"):
#|             if os.path.exists(base + ext):
#|                 text = open(base + ext, encoding="utf-8").read().strip()
#|                 os.remove(base + ext)
#|                 return text if ext == ".txt" else None
#|         time.sleep(0.1)
#|     return None                                # container not running
#|
#|
#| def main():
#|     ap = argparse.ArgumentParser()
#|     ap.add_argument("--key", default="F9")
#|     ap.add_argument("--no-enter", action="store_true")
#|     ap.add_argument("--record-key", default="F10")
#|     a = ap.parse_args()
#|     if not os.path.isdir(STT_IO):
#|         sys.exit(f"{STT_IO} missing: start the stt container (docker compose up -d in C:/src/local-llm/stt)")
#|
#|     chunks, rec = [], {"on": False}
#|     lock = threading.Lock()
#|
#|     def cb(data, frames, t, status):
#|         if rec["on"]:
#|             chunks.append(data.copy())
#|
#|     stream = sd.InputStream(samplerate=RATE, channels=1, dtype="int16", callback=cb)
#|     stream.start()
#|
#|     def press(_):
#|         if not rec["on"]:
#|             open(STOP_FLAG, "w").close()       # talking over the agent stops its speech at once
#|             chunks.clear(); rec["on"] = True
#|             winsound.Beep(880, 60)
#|
#|     def release(_):
#|         if not rec["on"]:
#|             return
#|         rec["on"] = False
#|         winsound.Beep(660, 60)
#|         audio = np.concatenate(chunks) if chunks else np.zeros(0, np.int16)
#|         if len(audio) < RATE * 0.4:            # shorter than 0.4 s: ignore
#|             return
#|         threading.Thread(target=send, args=(audio,), daemon=True).start()
#|
#|     def send(audio):
#|         with lock:
#|             text = transcribe(audio)
#|             if not text:
#|                 print("  (nothing recognised or stt not running)"); winsound.Beep(300, 200); return
#|             print(f"  {MARK} {text}")
#|             old = pyperclip.paste()
#|             pyperclip.copy(f"{MARK} {text}")
#|             keyboard.send("ctrl+v")
#|             time.sleep(0.15)
#|             if not a.no_enter:
#|                 keyboard.send("enter")
#|             time.sleep(0.3)
#|             pyperclip.copy(old)
#|
#|     keyboard.on_press_key(a.key, press, suppress=True)
#|     keyboard.on_release_key(a.key, release, suppress=True)
#|     record = os.path.join(os.path.dirname(os.path.abspath(__file__)), "record.py")
#|     keyboard.add_hotkey(a.record_key, lambda: __import__("subprocess").Popen([sys.executable, "-I", record, "toggle"]),
#|                         suppress=True)
#|     print(f"Push-to-talk ready: click into the Claude chat box, hold {a.key} and speak. "
#|           f"{a.record_key} starts/stops a meeting recording. Ctrl+C to quit.")
#|     keyboard.wait()
#|
#|
#| if __name__ == "__main__":
#|     main()
#|
#=== FILE: bin/record.cmd
#| @echo off
#| rem Meeting recorder toggle: start if idle, stop and transcribe if recording. See bin/record.py.
#| "%LOCALAPPDATA%\vault-voice\ptt-venv\Scripts\python.exe" -I "%~dp0record.py" toggle
#|
#=== FILE: bin/record.py
#| """Meeting recorder: toggle on, toggle off, get a transcript (local, no API).
#|
#| Records the default microphone AND what the laptop plays (WASAPI loopback of the default speaker, i.e.
#| the other people in a Teams/Zoom call), mixed to 16 kHz mono. On stop, the air-gapped Whisper container
#| `stt` transcribes it, the audio and transcript are saved in %LOCALAPPDATA%/vault-voice/recordings
#| (outside the vault and git), and an unprocessed line is added to today's vault log, so the next agent
#| session turns it into a meeting note (`meeting` skill).
#|
#| Run:   bin/record.cmd            toggle (start if idle, stop if recording)
#|        F10 in bin/ptt.py, or the Record button in "00 Voice" (Shell commands plugin)
#| Chunks are written to disk as they arrive, so a crash loses nothing recorded before it.
#| """
#| import datetime, os, subprocess, sys, tempfile, threading, time, uuid, wave, winsound
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| REC_DIR = os.path.join(os.environ["LOCALAPPDATA"], "vault-voice", "recordings")
#| STT_IO = r"C:\src\local-llm\stt\io"
#| PID = os.path.join(tempfile.gettempdir(), "vault-record.pid")
#| STOP = os.path.join(tempfile.gettempdir(), "vault-record.stop")
#| RATE, BLOCK = 16000, 1600            # 0.1 s blocks
#|
#|
#| def alive(pid):
#|     r = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True,
#|                        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
#|     return str(pid) in r.stdout
#|
#|
#| def toggle():
#|     if os.path.exists(PID):
#|         try:
#|             pid = int(open(PID).read())
#|         except ValueError:
#|             pid = 0
#|         if pid and alive(pid):
#|             open(STOP, "w").close()
#|             return
#|         os.remove(PID)
#|     pyw = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
#|     subprocess.Popen([pyw if os.path.exists(pyw) else sys.executable, "-I", os.path.abspath(__file__), "run"],
#|                      creationflags=getattr(subprocess, "DETACHED_PROCESS", 0) | getattr(subprocess, "CREATE_NO_WINDOW", 0))
#|
#|
#| def capture(device, raw_path, t0, stop, loopback):
#|     import numpy as np, soundcard as sc
#|     with open(raw_path, "wb") as f, device.recorder(samplerate=RATE, channels=1, blocksize=BLOCK) as r:
#|         while not stop.is_set():
#|             data = r.record(numframes=BLOCK)
#|             end = time.monotonic()
#|             pcm = (np.clip(data[:, 0] if data.ndim > 1 else data, -1, 1) * 32767).astype("<i2")
#|             offset = max(0, round((end - t0) * RATE) - len(pcm))   # place by wall clock: loopback is silent-gapped
#|             f.seek(offset * 2); f.write(pcm.tobytes())
#|
#|
#| def log_line(text):
#|     now = datetime.datetime.now()
#|     if os.environ.get("VAULT_RECORD_NOLOG"):                # tests: report beside the audio, not in the vault
#|         open(os.path.join(REC_DIR, "test-log.txt"), "a", encoding="utf-8").write(f"- {now:%H:%M} {text}\n")
#|         return
#|     path = os.path.join(ROOT, "00-Log", now.strftime("%Y-%m"), now.strftime("%Y-%m-%d") + "-log.md")
#|     os.makedirs(os.path.dirname(path), exist_ok=True)
#|     lines = open(path, encoding="utf-8").read().splitlines() if os.path.exists(path) else [f"# {now:%Y-%m-%d}", ""]
#|     i = next((k for k, l in enumerate(lines) if l.startswith("- ")), len(lines))
#|     lines.insert(i, f"- {now:%H:%M} {text}")
#|     open(path, "w", encoding="utf-8").write("\n".join(lines) + "\n")
#|
#|
#| def run():
#|     import numpy as np, soundcard as sc
#|     open(PID, "w").write(str(os.getpid()))
#|     if os.path.exists(STOP):
#|         os.remove(STOP)
#|     os.makedirs(REC_DIR, exist_ok=True)
#|     start = datetime.datetime.now()
#|     stem = os.path.join(REC_DIR, start.strftime("%Y-%m-%d %H%M"))
#|     spk = sc.get_microphone(sc.default_speaker().name, include_loopback=True)
#|     mic = sc.default_microphone()
#|     stop, t0 = threading.Event(), time.monotonic()
#|     threads = [threading.Thread(target=capture, args=(spk, stem + ".loop.raw", t0, stop, True), daemon=True),
#|                threading.Thread(target=capture, args=(mic, stem + ".mic.raw", t0, stop, False), daemon=True)]
#|     for t in threads:
#|         t.start()
#|     winsound.Beep(880, 80); winsound.Beep(1100, 80)
#|     while not os.path.exists(STOP):
#|         time.sleep(0.2)
#|     stop.set()
#|     for t in threads:
#|         t.join(timeout=3)
#|     os.remove(STOP); os.remove(PID)
#|     winsound.Beep(1100, 80); winsound.Beep(880, 80)
#|     end = datetime.datetime.now()
#|
#|     parts = [np.fromfile(stem + s, dtype="<i2").astype(np.int32) for s in (".mic.raw", ".loop.raw")
#|              if os.path.exists(stem + s)]
#|     n = max(len(p) for p in parts)
#|     mix = np.zeros(n, np.int32)
#|     for p in parts:
#|         mix[:len(p)] += p
#|     mix = np.clip(mix, -32768, 32767).astype("<i2")
#|     with wave.open(stem + ".wav", "wb") as w:
#|         w.setnchannels(1); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(mix.tobytes())
#|     for s in (".mic.raw", ".loop.raw"):
#|         if os.path.exists(stem + s):
#|             os.remove(stem + s)
#|
#|     minutes = max(1, round(n / RATE / 60))
#|     span = f"{start:%H:%M}–{end:%H:%M} ({minutes} min)"
#|     base = os.path.join(STT_IO, uuid.uuid4().hex)
#|     with open(stem + ".wav", "rb") as a, open(base + ".tmp", "wb") as b:
#|         b.write(a.read())
#|     os.replace(base + ".tmp", base + ".wav")
#|     deadline = time.time() + max(3600, n / RATE * 2)       # CPU transcribes about 4x real time
#|     while time.time() < deadline:
#|         for ext in (".txt", ".err"):
#|             if os.path.exists(base + ext):
#|                 text = open(base + ext, encoding="utf-8").read().strip()
#|                 os.remove(base + ext)
#|                 if ext == ".err":
#|                     log_line(f"Meeting recording {span}: transcription failed ({text}); audio {stem}.wav")
#|                     return
#|                 open(stem + ".txt", "w", encoding="utf-8").write(text + "\n")
#|                 log_line(f"Meeting recording {span}, transcript {stem}.txt (audio {stem}.wav)")
#|                 winsound.Beep(990, 150)
#|                 return
#|         time.sleep(1)
#|     log_line(f"Meeting recording {span}: no transcript (stt container not running?); audio {stem}.wav")
#|
#|
#| if __name__ == "__main__":
#|     run() if sys.argv[1:] == ["run"] else toggle()
#|
#=== FILE: bin/schedule_slips.py
#| """Milestone slip table across Planner schedule exports, as Markdown.
#|
#|     python bin/schedule_slips.py <export.xlsx> [<export.xlsx> ...]
#|
#| Rows are exports (oldest first), columns are milestones matched by name pattern;
#| each cell is the finish date. Last row: total slip in weeks, first export to last.
#| """
#| import os
#| import re
#| import sys
#|
#| from planner_to_mspdi import read
#|
#| MILESTONES = [  # (column, regex on the task name)
#|     ("M2 end of breadboard", r"^Milestone-2"),
#|     ("PDR", r"Design Review"),
#|     ("M3 MRR", r"^MIlestone-3|^Milestone-3"),
#|         ("M4 TRR", r"^Milestone-4"),
#|         ("M5 FKP", r"^Milestone-5"),
#| ]
#|
#|
#| def main(paths):
#|     snaps = sorted((m["Exported on"], os.path.basename(p), rows) for p in paths for m, rows in [read(p)])
#|     table = []
#|     for exported, _, rows in snaps:
#|         cells = []
#|         for _, pat in MILESTONES:
#|             hit = [r for r in rows if re.search(pat, str(r["Name"]).strip())]
#|             cells.append(hit[-1]["Finish"].date() if hit else None)
#|         table.append((exported.date(), cells))
#|     print("| Export | " + " | ".join(c for c, _ in MILESTONES) + " |")
#|     print("|---|" + "---|" * len(MILESTONES))
#|     for d, cells in table:
#|         print(f"| {d} | " + " | ".join(str(c) if c else "–" for c in cells) + " |")
#|     slips = []
#|     for i in range(len(MILESTONES)):
#|         col = [cells[i] for _, cells in table if cells[i]]
#|         slips.append(f"+{(col[-1] - col[0]).days / 7:.0f} wk" if len(col) > 1 else "–")
#|     print("| **Slip** | " + " | ".join(slips) + " |")
#|
#|
#| if __name__ == "__main__":
#|     main(sys.argv[1:])
#|
#=== FILE: bin/speak_reply.py
#| """Stop hook: read the assistant's last reply aloud with a local voice (no API, no internet).
#|
#| Engine: Kokoro (neural) in the air-gapped Docker container `tts` (C:/src/local-llm/tts, no network),
#| else the Windows voice (System.Speech). Never a native, networked install.
#|
#| Talk -> talk back, write -> write back: only replies to spoken messages are read aloud.
#| A spoken message starts with VOICE_MARK, added by the push-to-talk tool. On only while `.claude/voice-on` exists.
#| Speaks the reply's first ~600 characters with markdown, links and code stripped.
#| Optional: put a voice name on the first line of `.claude/voice-on`: a Kokoro voice (e.g. "bf_emma", "af_heart",
#| "bm_george") or a Windows voice (e.g. "Microsoft Hazel Desktop", forces System.Speech).
#| Stop at once: playback ends as soon as STOP_FLAG appears. `bin/speak_stop.py` sets it on every
#| new message (UserPromptSubmit hook) and `bin/ptt.py` sets it when F9 is pressed. A message that is only "stop" gets no speech.
#| """
#| import json, os, re, subprocess, sys, tempfile, time
#|
#| TTS_IO = r"C:\src\local-llm\tts\io"   # exchange folder of the `tts` container
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| FLAG = os.path.join(ROOT, ".claude", "voice-on")
#| MAX = 600
#| VOICE_MARK = "🎙"   # microphone emoji at the start of a message = it was spoken
#| STOP_FLAG = os.path.join(tempfile.gettempdir(), "vault-voice-stop")
#|
#|
#| def stopped():
#|     return os.path.exists(STOP_FLAG)
#|
#|
#| def play(wav):
#|     """Play a WAV, but end at once when STOP_FLAG appears."""
#|     import wave, winsound
#|     with wave.open(wav) as w:
#|         secs = w.getnframes() / w.getframerate()
#|     if stopped():
#|         return
#|     winsound.PlaySound(wav, winsound.SND_FILENAME | winsound.SND_ASYNC)
#|     end = time.time() + secs + 0.2
#|     while time.time() < end:
#|         if stopped():
#|             winsound.PlaySound(None, 0)
#|             return
#|         time.sleep(0.05)
#|
#|
#| def last_reply(path):
#|     """Return (reply text, text of the user message it answers)."""
#|     texts, asked = [], ""
#|     with open(path, encoding="utf-8") as f:
#|         for line in f:
#|             try:
#|                 e = json.loads(line)
#|             except ValueError:
#|                 continue
#|             msg = e.get("message") or {}
#|             content = msg.get("content")
#|             if e.get("type") == "user":
#|                 # a real user turn (not a tool result) starts a new reply
#|                 if isinstance(content, str) or (isinstance(content, list) and any(
#|                         isinstance(c, dict) and c.get("type") == "text" for c in content)):
#|                     texts = []
#|                     asked = content if isinstance(content, str) else " ".join(
#|                         c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text")
#|             elif e.get("type") == "assistant" and isinstance(content, list):
#|                 texts += [c.get("text", "") for c in content if isinstance(c, dict) and c.get("type") == "text"]
#|     return "\n".join(t for t in texts if t.strip()), asked
#|
#|
#| def clean(t):
#|     t = re.sub(r"```.*?```", " ", t, flags=re.S)           # code blocks
#|     t = re.sub(r"`([^`]*)`", r"\1", t)                      # inline code
#|     t = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", t)          # markdown links -> text
#|     t = re.sub(r"\[\[([^\]|]+\|)?([^\]]+)\]\]", r"\2", t)   # wikilinks -> text
#|     t = re.sub(r"^\s*\|.*\|\s*$", " ", t, flags=re.M)       # tables
#|     t = re.sub(r"[*_#>]+", "", t)
#|     t = re.sub(r"^\s*[-•]\s+", "", t, flags=re.M)
#|     t = re.sub(r"\s+", " ", t).strip()
#|     if len(t) > MAX:
#|         cut = t.rfind(". ", 0, MAX)
#|         t = t[: cut + 1 if cut > 200 else MAX]
#|     return t
#|
#|
#| def kokoro(text, voice):
#|     """Speak with Kokoro in the air-gapped `tts` container ([[Local LLM]] rules); False if it is not running."""
#|     import uuid
#|     if not os.path.isdir(TTS_IO):
#|         return False
#|     base = os.path.join(TTS_IO, uuid.uuid4().hex)
#|     with open(base + ".tmp", "w", encoding="utf-8") as f:
#|         f.write(voice + "\n" + text)
#|     os.replace(base + ".tmp", base + ".txt")
#|     for _ in range(300):                      # up to 60 s
#|         if os.path.exists(base + ".wav"):
#|             time.sleep(0.1)
#|             play(base + ".wav")
#|             os.remove(base + ".wav")
#|             return True
#|         if os.path.exists(base + ".err"):
#|             os.remove(base + ".err")
#|             return False
#|         time.sleep(0.2)
#|     if os.path.exists(base + ".txt"):         # container not running
#|         os.remove(base + ".txt")
#|     return False
#|
#|
#| def windows_voice(text, voice):
#|     fd, tmp = tempfile.mkstemp(suffix=".txt")
#|     with os.fdopen(fd, "w", encoding="utf-8") as f:
#|         f.write(text)
#|     sel = f"$s.SelectVoice('{voice}');" if voice else ""
#|     ps = ("Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
#|           f"{sel} $s.Speak([IO.File]::ReadAllText('{tmp}')); Remove-Item '{tmp}'")
#|     p = subprocess.Popen(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps])
#|     while p.poll() is None:
#|         if stopped():
#|             p.kill()
#|             return
#|         time.sleep(0.05)
#|
#|
#| def main():
#|     if not os.path.exists(FLAG):
#|         return 0
#|     data = json.load(sys.stdin)
#|     path = data.get("transcript_path")
#|     if not path or not os.path.exists(path):
#|         return 0
#|     reply, asked = last_reply(path)
#|     if not asked.lstrip().startswith(VOICE_MARK):
#|         return 0
#|     if re.sub(r"[^a-z]", "", asked.lower()) == "stop":
#|         return 0
#|     try:
#|         os.remove(STOP_FLAG)                   # set by the message this reply answers, not a new stop
#|     except OSError:
#|         pass
#|     opts = [l.strip() for l in open(FLAG, encoding="utf-8")]
#|     text = clean(reply)
#|     if not text:
#|         return 0
#|     voice = opts[0] if opts else ""
#|     if not voice.startswith("Microsoft") and kokoro(text, voice or "bf_emma"):
#|         return 0
#|     windows_voice(text, voice if voice.startswith("Microsoft") else "")
#|     return 0
#|
#|
#| if __name__ == "__main__":
#|     sys.exit(main())
#|
#=== FILE: bin/speak_stop.py
#| """UserPromptSubmit hook: any new message (typed or spoken, "stop" included) ends speech at once.
#| Sets the stop flag that `bin/speak_reply.py` polls while playing."""
#| import os, tempfile
#|
#| open(os.path.join(tempfile.gettempdir(), "vault-voice-stop"), "w").close()
#|
#=== FILE: bin/subgraph.py
#| """Print the neighbourhood of a vault entry, or the shortest link path between two.
#|
#|     python bin/subgraph.py ISS-0003                 # 2 hops (default)
#|     python bin/subgraph.py ISS-0003 --hops 3
#|     python bin/subgraph.py ISS-0003 --to TST-0003   # shortest path
#|
#| Graph = every [[wikilink]] in a note's frontmatter or body (links are undirected here).
#| Read-only. Run from anywhere; folders 00-Log and Templates are skipped, and the hubs INDEX and me are ignored.
#| """
#| import io, os, re, sys
#| from collections import deque
#|
#| sys.stdout.reconfigure(encoding="utf-8")
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| SKIP = {"00-Log", "Templates", ".obsidian", ".git", "bin", ".claude"}
#| HUBS = {"INDEX", "me"}  # hubs link to everything and would shortcut every path
#| LINK = re.compile(r"\[\[([^\]|#]+)")
#|
#|
#| def load():
#|     notes = {}  # stem -> (path, text)
#|     for d, dirs, files in os.walk(ROOT):
#|         dirs[:] = [x for x in dirs if x not in SKIP]
#|         for f in files:
#|             if f.endswith(".md"):
#|                 p = os.path.join(d, f)
#|                 notes[f[:-3]] = (p, io.open(p, encoding="utf-8").read())
#|     return notes
#|
#|
#| def summary(text):
#|     m = re.match(r"---\n(.*?)\n---", text, re.S)
#|     fm = {}
#|     for line in (m.group(1).splitlines() if m else []):
#|         k, _, v = line.partition(":")
#|         fm[k.strip()] = v.strip().strip('"')
#|     bits = [fm.get(k) for k in ("status", "priority") if fm.get(k)]
#|     return (fm.get("title") or fm.get("name") or ""), ",".join(bits)
#|
#|
#| def main(argv):
#|     if not argv:
#|         print(__doc__); return 1
#|     start = argv[0]
#|     hops = int(argv[argv.index("--hops") + 1]) if "--hops" in argv else 2
#|     to = argv[argv.index("--to") + 1] if "--to" in argv else None
#|     notes = load()
#|     adj = {k: set() for k in notes}
#|     for k, (_, t) in notes.items():
#|         for l in set(LINK.findall(t)):
#|             l = l.strip()
#|             if l in notes and l != k and l not in HUBS and k not in HUBS:
#|                 adj[k].add(l); adj[l].add(k)
#|     if start not in notes:
#|         print(f"not found: {start}"); return 1
#|     dist, prev, q = {start: 0}, {}, deque([start])
#|     while q:
#|         n = q.popleft()
#|         if to is None and dist[n] >= hops:
#|             continue
#|         for m in sorted(adj[n]):
#|             if m not in dist:
#|                 dist[m], prev[m] = dist[n] + 1, n
#|                 q.append(m)
#|     def line(k):
#|         t, st = summary(notes[k][1])
#|         return f"{k} [{st}] {t}" if st else f"{k} {t}"
#|     if to:
#|         if to not in dist:
#|             print(f"no path from {start} to {to}"); return 0
#|         path, n = [to], to
#|         while n != start:
#|             n = prev[n]; path.append(n)
#|         for k in reversed(path):
#|             print("  " + line(k))
#|         return 0
#|     for h in range(hops + 1):
#|         for k in sorted(x for x in dist if dist[x] == h):
#|             print(f"{'  ' * h}{h}: {line(k)}")
#|     return 0
#|
#|
#| if __name__ == "__main__":
#|     sys.exit(main(sys.argv[1:]))
#|
#=== FILE: bin/vault_check.py
#| """Check the vault for broken wikilinks and for people named only by first name.
#|
#|     python bin/vault_check.py          # report only
#|
#| Resolves links like a click in Obsidian: by file name only (any folder). Aliases do not resolve on click.
#| """
#| import glob, io, os, re
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| os.chdir(ROOT)
#| SKIP = (".git", ".obsidian", ".claude", "Misc")
#|
#| files = [p.replace("\\", "/") for p in glob.glob("**/*", recursive=True)
#|          if os.path.isfile(p) and not p.replace("\\", "/").startswith(SKIP)]
#| names = set()
#| for p in files:
#|     base = os.path.basename(p)
#|     names.add(os.path.splitext(base)[0].lower()); names.add(base.lower())
#| for p in glob.glob("Misc/**/*", recursive=True):
#|     names.add(os.path.splitext(os.path.basename(p))[0].lower()); names.add(os.path.basename(p).lower())
#|
#| broken = {}
#| for p in files:
#|     if not p.endswith(".md"): continue
#|     # Stop at "\" too: links inside tables escape the alias pipe as [[REQ-01-010\|t4_rov-010]].
#|     for m in re.finditer(r"!?\[\[([^\]|#\\]+)", io.open(p, encoding="utf-8").read()):
#|         t = m.group(1).strip()
#|         if t.lower() not in names and os.path.basename(t).lower() not in names:
#|             broken.setdefault(t, set()).add(p)
#|
#| print("== Broken links")
#| for t, ps in sorted(broken.items()):
#|     print(f"[[{t}]]  in: " + "; ".join(sorted(ps)))
#| print(f"{len(broken)} broken targets")
#|
#| # people: full names from the glossary.md tables (were in me.md until 2026-12-23)
#| me = io.open("glossary.md", encoding="utf-8").read()
#| full = set()
#| for row in re.findall(r"^\|\s*([^|]+?)\s*\|", me, re.M):
#|     n = re.sub(r"\(.*?\)", "", row).strip()
#|     if len(n.split()) >= 2 and n[0].isupper() and n not in ("Name", "Shorthand", "Who", "Value", "Item"):
#|         full.add(n)
#| first = {}
#| for n in full:
#|     first.setdefault(n.split()[0], set()).add(n)
#| print("\n== First name only, full name known")
#| hits = 0
#| for p in files:
#|     if not p.endswith(".md") or p.startswith("00-Log/") or p in ("me.md", "glossary.md"): continue
#|     s = io.open(p, encoding="utf-8").read()
#|     body = s.split("\n---", 2)[-1] if s.startswith("---") else s
#|     for fn, fulls in first.items():
#|         if len(fulls) != 1: continue
#|         fulln = next(iter(fulls))
#|         if re.search(rf"\b{re.escape(fn)}\b(?!\s+{re.escape(fulln.split()[1])})", body) and fulln not in body:
#|             print(f"{p}: '{fn}' -> {fulln}"); hits += 1
#| print(f"{hits} files")
#|
#| # Markdown links [x](path) to local files that do not exist: Obsidian creates the file on click
#| # (e.g. a formula "[(Cd)o/(Cd)f](Ao/Af)" made an empty Ao/Af.md). Put formulas in `code`.
#| print("\n== Markdown links to missing local files")
#| mdl = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)")
#| code = re.compile(r"`[^`\n]*`")
#| bad = 0
#| for p in files:
#|     if not p.endswith(".md"): continue
#|     for i, l in enumerate(io.open(p, encoding="utf-8").read().splitlines(), 1):
#|         for m in mdl.finditer(code.sub("", l)):
#|             t = m.group(1)
#|             if re.match(r"(https?:|mailto:|file:|#|obsidian:)", t): continue
#|             t = t.split("#")[0].replace("%20", " ")
#|             cand = [os.path.normpath(os.path.join(os.path.dirname(p), t)), os.path.normpath(t)]
#|             if not any(os.path.exists(c) or os.path.exists(c + ".md") for c in cand):
#|                 print(f"{p}:{i}: ({m.group(1)})"); bad += 1
#| print(f"{bad} links")
#|
#| # empty notes (accidental clicks / quick-switcher creations)
#| print("\n== Empty notes")
#| empty = [p for p in files if p.endswith(".md") and os.path.getsize(p) == 0]
#| for p in empty: print(p)
#| print(f"{len(empty)} files")
#|
#| # frontmatter must parse as YAML, or Obsidian shows it as raw text.
#| # Typical cause: a Windows path in double quotes ("C:\Users..." -> \U is an escape). Use single quotes.
#| print("\n== Frontmatter that does not parse")
#| try:
#|     import yaml
#|     nbad = 0
#|     for p in files:
#|         if not p.endswith(".md") or p.startswith("Templates/"): continue
#|         s = io.open(p, encoding="utf-8").read()
#|         if not s.startswith("---"): continue
#|         try:
#|             yaml.safe_load(s[3:s.find("\n---", 3)])
#|         except Exception as e:
#|             nbad += 1
#|             print(f"{p}: {str(e).splitlines()[0]}")
#|     print(f"{nbad} files")
#| except ImportError:
#|     print("skipped (pip install pyyaml)")
#|
#| # a table needs a blank line (or a heading) above it, or it renders as raw pipes
#| print("\n== Tables glued to the text above")
#| ntab = 0
#| for p in files:
#|     if not p.endswith(".md") or p.startswith(("00-Log/", "Misc/")): continue
#|     L = io.open(p, encoding="utf-8").read().splitlines(); code = False
#|     for i, l in enumerate(L):
#|         if l.strip().startswith("```"): code = not code
#|         if code or i == 0 or i + 1 >= len(L): continue
#|         if l.strip().startswith("|") and re.match(r"^[|]?\s*:?-{3,}", L[i + 1].strip()):
#|             prev = L[i - 1].strip()
#|             if prev and not prev.startswith(("|", "#")) and prev != "---":
#|                 ntab += 1; print(f"{p}:{i + 1}")
#| print(f"{ntab} tables")
#|
#=== FILE: bin/voice_start.py
#| """Start voice at session start (SessionStart hook, async). Only while `.claude/voice-on` exists.
#|
#| 1. Starts Docker Desktop if its engine is not running, and waits for it (up to 3 min).
#| 2. `docker compose up -d` for the air-gapped containers `tts` (Kokoro) and `stt` (Whisper).
#| 3. Opens push-to-talk (`bin/ptt.cmd`) in its own minimised window, unless it is already running.
#| Log: %TEMP%/vault-voice-start.log
#| """
#| import os, subprocess, sys, tempfile, time
#|
#| ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| FLAG = os.path.join(ROOT, ".claude", "voice-on")
#| DOCKER_DESKTOP = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "DockerDesktop", "Docker Desktop.exe")
#| COMPOSE = [r"C:\src\local-llm\tts\compose.yaml", r"C:\src\local-llm\stt\compose.yaml"]
#| LOG = os.path.join(tempfile.gettempdir(), "vault-voice-start.log")
#| NOWIN = getattr(subprocess, "CREATE_NO_WINDOW", 0)
#|
#|
#| def log(msg):
#|     with open(LOG, "a", encoding="utf-8") as f:
#|         f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
#|
#|
#| def run(cmd, timeout=60):
#|     try:
#|         return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, creationflags=NOWIN)
#|     except Exception as e:
#|         log(f"{cmd[0]}: {e}")
#|         return None
#|
#|
#| def docker_up():
#|     r = run(["docker", "info", "--format", "{{.ServerVersion}}"], 20)
#|     return r is not None and r.returncode == 0
#|
#|
#| def ptt_running():
#|     ps = "Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.CommandLine -like '*ptt.py*' } | Measure-Object | % Count"
#|     r = run(["powershell", "-NoProfile", "-Command", ps], 30)
#|     return r is not None and r.stdout.strip() not in ("", "0")
#|
#|
#| def main():
#|     if not os.path.exists(FLAG):
#|         return
#|     if not docker_up():
#|         if not os.path.exists(DOCKER_DESKTOP):
#|             log(f"Docker Desktop not found at {DOCKER_DESKTOP}")
#|             return
#|         log("starting Docker Desktop")
#|         subprocess.Popen([DOCKER_DESKTOP], creationflags=NOWIN)
#|         for _ in range(36):
#|             time.sleep(5)
#|             if docker_up():
#|                 break
#|         else:
#|             log("Docker engine not up after 3 min")
#|             return
#|     for f in COMPOSE:
#|         r = run(["docker", "compose", "-f", f, "up", "-d"], 120)
#|         log(f"compose {f}: " + ("ok" if r and r.returncode == 0 else (r.stderr.strip() if r else "failed")))
#|     if ptt_running():
#|         log("push-to-talk already running")
#|     else:
#|         si = subprocess.STARTUPINFO()
#|         si.dwFlags |= subprocess.STARTF_USESHOWWINDOW
#|         si.wShowWindow = 7  # SW_SHOWMINNOACTIVE: minimised, keeps focus in the chat
#|         subprocess.Popen(["cmd", "/c", "title Push-to-talk && " + os.path.join(ROOT, "bin", "ptt.cmd")],
#|                          creationflags=subprocess.CREATE_NEW_CONSOLE, startupinfo=si)
#|         log("push-to-talk started")
#|
#|
#| if __name__ == "__main__":
#|     try:
#|         main()
#|     except Exception as e:
#|         log(f"error: {e}")
#|     sys.exit(0)
#|
#=== FILE: bin/voice_toggle.py
#| """Voice on/off: creates or removes `.claude/voice-on` (spoken replies, auto-start at session start).
#| The voice name on line 1 is kept in `.claude/voice-off` while off. Beeps high for on, low for off."""
#| import os, winsound
#|
#| D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), ".claude")
#| ON, OFF = os.path.join(D, "voice-on"), os.path.join(D, "voice-off")
#| if os.path.exists(ON):
#|     os.replace(ON, OFF)
#|     winsound.Beep(500, 150)
#| else:
#|     if os.path.exists(OFF):
#|         os.replace(OFF, ON)
#|     else:
#|         open(ON, "w").write("bf_emma\n")
#|     winsound.Beep(1000, 150)
#|
#=== FILE: bin/zotero_add.py
#| """Add a reference to Zotero (the source of truth), then sync the vault.
#|
#|     python bin/zotero_add.py 10.1016/j.triboint.2022.107849     # by DOI
#|     python bin/zotero_add.py path/to/entry.bib                    # BibTeX or RIS file
#|     python bin/zotero_add.py path/to/paper.pdf                    # PDF: stored in Zotero, metadata retrieved by Zotero
#|     python bin/zotero_add.py --dry-run 10.1234/abcd               # show what would be sent
#|     python bin/zotero_add.py paper.pdf --meta item.json           # PDF + metadata in one step (no recognition)
#|     python bin/zotero_add.py paper.pdf --doi 10.1016/j.x.2005.1   # PDF + metadata from doi.org
#|     python bin/zotero_add.py doc.pdf --meta item.json --collection Conf   # into a named collection
#|
#| --meta / --doi create a complete item (parent + PDF attachment) through the connector's saveItems:
#| the PDF is served once from a temporary 127.0.0.1 server and Zotero downloads it as the child
#| attachment. Use them when Zotero cannot recognise a PDF (standards, minutes, catalogues), so no
#| JavaScript has to be run in Zotero. item.json holds Zotero item fields, e.g.
#|     {"itemType": "report", "title": "...", "creators": [{"lastName": "ECSS Secretariat", "fieldMode": 1,
#|      "creatorType": "author"}], "date": "2015-05-01", "institution": "ESA", "reportNumber": "..."}
#|
#| A PDF goes into Zotero's own storage (never the vault) as a standalone attachment; Zotero then
#| retrieves its metadata (DOI/title lookup) and makes it a child of a new parent item. The vault card
#| gets the metadata only, through zotero_sync.py.
#|
#| Uses Zotero desktop's local connector (http://127.0.0.1:23119), so Zotero must be running.
#| The item lands in the library's currently selected collection. DOI metadata comes from doi.org.
#| """
#| import json, time, uuid, os, subprocess, sys, urllib.request
#|
#| CONNECTOR = "http://127.0.0.1:23119/connector"
#| HERE = os.path.dirname(os.path.abspath(__file__))
#|
#|
#| def fetch_bibtex(doi):
#|     req = urllib.request.Request(f"https://doi.org/{doi}", headers={"Accept": "application/x-bibtex; charset=utf-8"})
#|     with urllib.request.urlopen(req, timeout=20) as r:
#|         return r.read().decode("utf-8")
#|
#|
#| def add_pdf(path):
#|     """Upload a PDF to Zotero storage and wait for Zotero's metadata retrieval."""
#|     session = uuid.uuid4().hex
#|     meta = {"sessionID": session, "title": os.path.basename(path), "url": "file:///" + os.path.abspath(path).replace(os.sep, "/")}
#|     req = urllib.request.Request(f"{CONNECTOR}/saveStandaloneAttachment", data=open(path, "rb").read(), method="POST",
#|                                  headers={"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
#|     with urllib.request.urlopen(req, timeout=120) as r:
#|         body = r.read().decode("utf-8")
#|         print("Zotero:", r.status, body[:300])
#|     if not json.loads(body or "{}").get("canRecognize"):
#|         print("Zotero could not retrieve metadata: the PDF is stored as a standalone attachment; add metadata in Zotero.")
#|         return
#|     req = urllib.request.Request(f"{CONNECTOR}/getRecognizedItem", data=json.dumps({"sessionID": session}).encode(),
#|                                  method="POST", headers={"Content-Type": "application/json"})
#|     with urllib.request.urlopen(req, timeout=120) as r:  # Zotero answers when recognition has finished
#|         out = r.read().decode("utf-8")
#|         print("Recognised:", out[:300] if out else "nothing (standalone attachment; add metadata in Zotero)")
#|
#|
#| def doi_item(doi):
#|     """Zotero item fields from doi.org CSL JSON."""
#|     req = urllib.request.Request(f"https://doi.org/{doi}", headers={"Accept": "application/vnd.citationstyles.csl+json"})
#|     with urllib.request.urlopen(req, timeout=20) as r:
#|         c = json.loads(r.read().decode("utf-8"))
#|     types = {"article-journal": "journalArticle", "book": "book", "chapter": "bookSection", "paper-conference": "conferencePaper",
#|              "report": "report", "thesis": "thesis"}
#|     parts = (c.get("issued") or c.get("published-print") or {}).get("date-parts", [[None]])[0]
#|     item = {"itemType": types.get(c.get("type"), "journalArticle"),
#|             "title": c.get("title", ""), "DOI": c.get("DOI", doi),
#|             "creators": [{"firstName": a.get("given", ""), "lastName": a.get("family", a.get("literal", "")), "creatorType": "author"}
#|                          for a in c.get("author", [])],
#|             "date": "-".join(str(p) for p in parts if p), "url": c.get("URL", "")}
#|     for k_csl, k_z in [("container-title", "publicationTitle"), ("volume", "volume"), ("issue", "issue"), ("page", "pages"),
#|                        ("publisher", "publisher"), ("ISSN", "ISSN")]:
#|         v = c.get(k_csl)
#|         if v:
#|             item[k_z] = v[0] if isinstance(v, list) else str(v)
#|     if item["itemType"] != "journalArticle":
#|         item.pop("publicationTitle", None)
#|     return item
#|
#|
#| def collection_target(name):
#|     """Connector target ID ("C4") of the collection with this name."""
#|     req = urllib.request.Request(f"{CONNECTOR}/getSelectedCollection", data=b"{}", method="POST",
#|                                  headers={"Content-Type": "application/json"})
#|     with urllib.request.urlopen(req, timeout=10) as r:
#|         targets = json.load(r).get("targets", [])
#|     ids = [t["id"] for t in targets if t["name"] == name]
#|     if not ids:
#|         sys.exit(f"No Zotero collection named {name!r}")
#|     return ids[0]
#|
#|
#| def add_pdf_with_meta(path, item, target=None):
#|     """Create the parent item (saveItems), then push the PDF as its child (saveAttachment), as the
#|     Zotero 7 browser connector does."""
#|     url = "file:///" + os.path.abspath(path).replace(os.sep, "/")
#|     session, item_id, att_id = uuid.uuid4().hex, uuid.uuid4().hex[:8], uuid.uuid4().hex[:8]
#|     item = dict(item, id=item_id,
#|                 attachments=[{"id": att_id, "title": "Full Text PDF", "url": url, "mimeType": "application/pdf"}])
#|     body = json.dumps({"sessionID": session, "uri": url, "items": [item]}).encode("utf-8")
#|     req = urllib.request.Request(f"{CONNECTOR}/saveItems", data=body, method="POST", headers={"Content-Type": "application/json"})
#|     with urllib.request.urlopen(req, timeout=60) as r:
#|         print("Zotero item:", r.status)
#|     meta = {"id": att_id, "parentItemID": item_id, "title": "Full Text PDF", "url": url, "sessionID": session}
#|     req = urllib.request.Request(f"{CONNECTOR}/saveAttachment", data=open(path, "rb").read(), method="POST",
#|                                  headers={"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
#|     with urllib.request.urlopen(req, timeout=120) as r:
#|         print("Zotero attachment:", r.status)
#|     if target:  # move the session's item into the collection, as the connector's target picker does
#|         body = json.dumps({"sessionID": session, "target": target}).encode("utf-8")
#|         req = urllib.request.Request(f"{CONNECTOR}/updateSession", data=body, method="POST",
#|                                      headers={"Content-Type": "application/json"})
#|         with urllib.request.urlopen(req, timeout=30) as r:
#|             print("Zotero collection:", target, r.status)
#|
#|
#| def main(argv):
#|     dry = "--dry-run" in argv
#|     args = [a for a in argv if a != "--dry-run"]
#|     coll = None
#|     if "--collection" in args:
#|         i = args.index("--collection")
#|         coll = args[i + 1]
#|         del args[i:i + 2]
#|     if not args:
#|         print(__doc__); return 1
#|     if "--meta" in args or "--doi" in args:
#|         flag = "--meta" if "--meta" in args else "--doi"
#|         i = args.index(flag)
#|         val = args[i + 1]
#|         pdf = [a for a in args if a.lower().endswith(".pdf")][0]
#|         item = json.load(open(val, encoding="utf-8")) if flag == "--meta" else doi_item(val)
#|         if dry:
#|             print(json.dumps(item, indent=1)); return 0
#|         urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
#|         add_pdf_with_meta(pdf, item, collection_target(coll) if coll else None)
#|         subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
#|         return 0
#|     arg = args[0]
#|     if arg.lower().endswith(".pdf"):
#|         if dry:
#|             print("would upload", arg, os.path.getsize(arg), "bytes"); return 0
#|         urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
#|         add_pdf(arg)
#|         subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
#|         return 0
#|     data = open(arg, encoding="utf-8").read() if os.path.isfile(arg) else fetch_bibtex(arg.removeprefix("https://doi.org/"))
#|     if dry:
#|         print(data); return 0
#|     urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)  # fails clearly if Zotero is not running
#|     # unique session id: without one Zotero reuses a null session and answers 409 Conflict after the first import
#|     req = urllib.request.Request(f"{CONNECTOR}/import?session={uuid.uuid4().hex}", data=data.encode("utf-8"), method="POST",
#|                                  headers={"Content-Type": "text/plain; charset=utf-8"})
#|     with urllib.request.urlopen(req, timeout=30) as r:
#|         print("Zotero:", r.status, r.read().decode("utf-8")[:300])
#|     subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
#|     return 0
#|
#|
#| if __name__ == "__main__":
#|     sys.exit(main(sys.argv[1:]))
#|
#=== FILE: bin/zotero_add_pdfs.py
#| """Add PDF files to Zotero (the source of truth) through Zotero desktop's local connector.
#|
#|     python bin/zotero_add_pdfs.py "<folder or file>" [--limit N] [--dry-run] [--collection NAME]
#|
#| Each PDF is saved as an attachment, then Zotero's own "Retrieve Metadata" recognizer runs and
#| makes a parent item with authors, title and date when it can. Items land in the collection that is
#| selected in Zotero. Zotero must be running. Files already in Zotero (same file name) are skipped.
#| Afterwards run `python bin/zotero_sync.py`.
#| """
#| import json, os, pathlib, sqlite3, shutil, sys, tempfile, time, urllib.request, uuid
#|
#| CONNECTOR = "http://127.0.0.1:23119/connector"
#| LEDGER = pathlib.Path(__file__).with_name("zotero_imported.txt")  # source files already sent to Zotero
#| sys.stdout.reconfigure(encoding="utf-8", errors="replace")
#| ZDIR = os.path.join(os.path.expanduser("~"), "Zotero")
#|
#|
#| def existing_names():
#|     tmp = tempfile.mkdtemp()
#|     for f in os.listdir(ZDIR):
#|         if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
#|             shutil.copy2(os.path.join(ZDIR, f), tmp)
#|     con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
#|     names = {(p or "").split("storage:", 1)[-1].lower() for (p,) in con.execute("select path from itemAttachments")}
#|     con.close(); shutil.rmtree(tmp, ignore_errors=True)
#|     return names
#|
#|
#| def collection_id(name):
#|     tmp = tempfile.mkdtemp()
#|     for f in os.listdir(ZDIR):
#|         if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
#|             shutil.copy2(os.path.join(ZDIR, f), tmp)
#|     con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
#|     rows = con.execute("select collectionID from collections where lower(collectionName)=lower(?)", (name,)).fetchall()
#|     con.close(); shutil.rmtree(tmp, ignore_errors=True)
#|     if len(rows) != 1:
#|         raise SystemExit(f"collection {name!r}: {len(rows)} matches, need exactly 1")
#|     return rows[0][0]
#|
#|
#| def post(path, data, headers, timeout=120):
#|     req = urllib.request.Request(f"{CONNECTOR}/{path}", data=data, method="POST", headers=headers)
#|     with urllib.request.urlopen(req, timeout=timeout) as r:
#|         body = r.read().decode("utf-8")
#|         return r.status, (json.loads(body) if body.strip().startswith(("{", "[")) else body)
#|
#|
#| def add(pdf: pathlib.Path, target=None):
#|     session = uuid.uuid4().hex
#|     meta = {"sessionID": session, "title": pdf.stem, "url": pdf.resolve().as_uri(), "contentType": "application/pdf"}
#|     status, res = post("saveStandaloneAttachment", pdf.read_bytes(),
#|                        {"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
#|     if target:  # move the new item into the named collection
#|         post("updateSession", json.dumps({"sessionID": session, "target": target}).encode(),
#|              {"Content-Type": "application/json"})
#|     title = None
#|     if isinstance(res, dict) and res.get("canRecognize"):
#|         try:
#|             _, rec = post("getRecognizedItem", json.dumps({"sessionID": session}).encode(),
#|                           {"Content-Type": "application/json"})
#|             title = rec.get("title") if isinstance(rec, dict) else None
#|         except Exception as e:  # recognition is best effort
#|             title = f"(not recognized: {e})"
#|     return status, title
#|
#|
#| def main(argv):
#|     dry = "--dry-run" in argv
#|     limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
#|     coll = argv[argv.index("--collection") + 1] if "--collection" in argv else None
#|     argv = [a for a in argv if a != coll]
#|     target = pathlib.Path([a for a in argv if not a.startswith("--") and not a.isdigit()][0])
#|     pdfs = sorted(target.rglob("*.pdf")) + sorted(target.rglob("*.PDF")) if target.is_dir() else [target]
#|     pdfs = list(dict.fromkeys(pdfs))
#|     urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
#|     ztarget = f"C{collection_id(coll)}" if coll else None
#|     have = existing_names()
#|     done = set(LEDGER.read_text(encoding="utf-8").splitlines()) if LEDGER.exists() else set()
#|     new = [p for p in pdfs if p.name.lower() not in have and str(p.resolve()) not in done]
#|     todo = new[:limit]
#|     print(f"{len(pdfs)} PDFs, {len(pdfs) - len(new)} already in Zotero or the ledger, adding {len(todo)}")
#|     for i, p in enumerate(todo, 1):
#|         if dry:
#|             print("would add", p); continue
#|         try:
#|             status, title = add(p, ztarget)
#|             with LEDGER.open("a", encoding="utf-8") as f:
#|                 f.write(str(p.resolve()) + chr(10))
#|             print(f"[{i}/{len(todo)}] {status} {p.name} -> {title or 'attachment only (no metadata found)'}")
#|         except Exception as e:
#|             print(f"[{i}/{len(todo)}] FAILED {p.name}: {e}")
#|         time.sleep(0.5)
#|     return 0
#|
#|
#| if __name__ == "__main__":
#|     sys.exit(main(sys.argv[1:]))
#|
#=== FILE: bin/zotero_sync.py
#| """One-way sync Zotero -> vault. Zotero is the single source of truth for literature.
#|
#| For every Zotero item: create or update `08-Sources/Zotero/<Author> <Year> - <Short title>.md`.
#| The script owns the frontmatter and the `## Reference` section (IEEE style).
#| Everything below `## Cited values` belongs to the vault and is never overwritten.
#| Also writes `08-Sources/Zotero/Zotero index.md`, grouped by collection.
#|
#| Run from anywhere:  python bin/zotero_sync.py
#| Reads a copy of zotero.sqlite, so it works while Zotero is open.
#| """
#| import glob, io, os, re, shutil, sqlite3, tempfile, datetime
#|
#| VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
#| ZDIR = os.path.join(os.path.expanduser("~"), "Zotero")
#| SRC = os.path.join(VAULT, "08-Sources", "Zotero")  # hand-written cards live in 08-Sources/Internal/
#| TODAY = datetime.date.today().isoformat()
#| MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
#| ORD = {"1": "1st", "2": "2nd", "3": "3rd"}
#|
#|
#| def load():
#|     tmp = tempfile.mkdtemp()
#|     for f in os.listdir(ZDIR):
#|         if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
#|             shutil.copy2(os.path.join(ZDIR, f), tmp)
#|     con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
#|     items = []
#|     q = ("select i.itemID, i.key, t.typeName, i.dateModified from items i join itemTypes t using(itemTypeID) "
#|          "where t.typeName not in ('attachment','note','annotation') and i.itemID not in (select itemID from deletedItems)")
#|     for iid, key, typ, mod in con.execute(q):
#|         f = dict(con.execute("select f.fieldName, v.value from itemData d join itemDataValues v using(valueID) "
#|                              "join fields f using(fieldID) where d.itemID=?", (iid,)))
#|         cr = con.execute("select c.lastName, c.firstName, ct.creatorType from itemCreators ic join creators c using(creatorID) "
#|                          "join creatorTypes ct using(creatorTypeID) where ic.itemID=? order by ic.orderIndex", (iid,)).fetchall()
#|         att = con.execute("select i.key, ia.path from itemAttachments ia join items i on i.itemID=ia.itemID "
#|                           "where ia.parentItemID=? and i.itemID not in (select itemID from deletedItems)", (iid,)).fetchall()
#|         col = [r[0] for r in con.execute("select c.collectionName from collectionItems ci join collections c using(collectionID) "
#|                                          "where ci.itemID=?", (iid,))]
#|         items.append(dict(key=key, type=typ, f=f, cr=cr, att=att, col=col, mod=mod))
#|     con.close(); shutil.rmtree(tmp, ignore_errors=True)
#|     return items
#|
#|
#| def initials(first):
#|     parts = re.split(r"([\s-])", first.strip())
#|     out = ""
#|     for p in parts:
#|         if p in (" ", ""): out += " " if p == " " and out and not out.endswith(" ") else ""
#|         elif p == "-": out = out.rstrip() + "-"
#|         else: out += (p[0] + "." if not p.endswith(".") or len(p) > 2 else p)
#|     return out.strip()
#|
#|
#| def name(last, first):
#|     return f"{initials(first)} {last}".strip() if first else last
#|
#|
#| def names(lst):
#|     n = [name(l, f) for l, f in lst]
#|     if len(n) > 6: return n[0] + " et al."
#|     if len(n) <= 2: return " and ".join(n)
#|     return ", ".join(n[:-1]) + ", and " + n[-1]
#|
#|
#| def year_month(d):
#|     d = (d or "").split(" ")[0]
#|     m = re.match(r"(\d{4})-(\d{2})", d)
#|     if not m: return None, None
#|     y, mo = m.group(1), int(m.group(2))
#|     return y, (MONTHS[mo - 1] if 1 <= mo <= 12 else None)
#|
#|
#| def edition(e):
#|     if not e: return ""
#|     m = re.match(r"(\d+)", e)
#|     if m:
#|         n = m.group(1); return f"{ORD.get(n, n + 'th')} ed."
#|     words = {"second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th"}
#|     for w, v in words.items():
#|         if w in e.lower(): return f"{v} ed."
#|     return e
#|
#|
#| def pages(p):
#|     if not p: return ""
#|     p = p.replace("-", "–")
#|     return f"pp. {p}" if "–" in p else f"Art. no. {p}"
#|
#|
#| def ieee(it):
#|     f, typ = it["f"], it["type"]
#|     auth = [(l, fi) for l, fi, ct in it["cr"] if ct in ("author", "presenter")]
#|     eds = [(l, fi) for l, fi, ct in it["cr"] if ct == "editor"]
#|     y, mo = year_month(f.get("date"))
#|     yr = y or "n.d."
#|     title = f.get("title", "Untitled")
#|     doi = f", doi: {f['DOI']}." if f.get("DOI") else "."
#|     pub = ": ".join(x for x in [f.get("place"), f.get("publisher")] if x)
#|     if typ == "book":
#|         who = names(auth) if auth else names(eds) + (", Eds." if len(eds) > 1 else ", Ed.")
#|         ed = edition(f.get("edition"))
#|         series = f" ({f['series']}{' ' + f['seriesNumber'] if f.get('seriesNumber') else ''})" if f.get("series") else ""
#|         s = f"{who}, *{title}*{', ' + ed if ed else ''}{series}".rstrip(".") + f". {pub + ', ' if pub else ''}{yr}"
#|         return s + doi
#|     if typ == "bookSection":
#|         s = f"{names(auth)}, \"{title},\" in *{f.get('bookTitle', '')}*"
#|         if eds: s += f", {names(eds)}, {'Eds.' if len(eds) > 1 else 'Ed.'}"
#|         s += f". {pub}, {yr}" if pub else f", {yr}"
#|         if f.get("pages"): s += f", {pages(f['pages'])}"
#|         return s + doi
#|     if typ == "journalArticle" and f.get("publicationTitle"):
#|         parts = [f"{names(auth)}, \"{title},\" *{f['publicationTitle']}*"]
#|         if f.get("volume"): parts.append(f"vol. {f['volume']}")
#|         if f.get("issue"): parts.append(f"no. {f['issue']}")
#|         if f.get("pages"): parts.append(pages(f["pages"]))
#|         parts.append(f"{mo + ' ' if mo else ''}{yr}")
#|         return ", ".join(parts) + doi
#|     if typ == "report":
#|         parts = [f"{names(auth)}, \"{title},\" {f.get('institution', '')}".rstrip(", ")]
#|         if f.get("place"): parts.append(f["place"])
#|         rep = " ".join(x for x in [f.get("reportType"), f.get("reportNumber")] if x)
#|         if rep: parts.append(rep)
#|         parts.append(f"{mo + ' ' if mo else ''}{yr}")
#|         return ", ".join(parts) + doi
#|     if typ == "conferencePaper" and f.get("proceedingsTitle"):
#|         parts = [f"{names(auth)}, \"{title},\" in *{f['proceedingsTitle']}*"]
#|         if f.get("place"): parts.append(f["place"])
#|         parts.append(f"{mo + ' ' if mo else ''}{yr}")
#|         if f.get("pages"): parts.append(pages(f["pages"]))
#|         return ", ".join(parts) + doi
#|     if typ == "standard":  # IEEE: Title, Standard number, Organization, Place, Date.
#|         parts = [f"*{title}*"]
#|         if f.get("number"): parts.append(f["number"])
#|         org = f.get("organization") or f.get("publisher")
#|         if org: parts.append(org)
#|         if f.get("place"): parts.append(f["place"])
#|         parts.append(f"{mo + ' ' if mo else ''}{yr}")
#|         return ", ".join(parts) + doi
#|     # papers/reports without journal metadata in Zotero
#|     who = names(auth) if auth else "Unknown author"
#|     return f"{who}, \"{title},\" {yr}" + ("" if yr.endswith(".") else ".") + " (Publication details not in Zotero.)"
#|
#|
#| def card_name(it):
#|     f = it["f"]
#|     people = [l for l, fi, ct in it["cr"] if ct == "author"] or [l for l, fi, ct in it["cr"]]
#|     who = (people[0] if people else f.get("organization") or "Unknown").split(",")[0]
#|     y, _ = year_month(f.get("date"))
#|     short = f.get("shortTitle") or f.get("title", "Untitled")
#|     short = re.split(r"[:?]|\.(?=\s+[A-Z]|$)", short)[0].strip()  # "No. 222" and "e.g. x" stay whole
#|     raw = f"{who} {y or 'n.d.'} - {short}"
#|     return re.sub(r'[\\/:*?"<>|#^\[\]]', "", raw)[:110].strip()
#|
#|
#| def pdf_path(it):
#|     for akey, p in it["att"]:
#|         if p and p.startswith("storage:"):
#|             return os.path.join(ZDIR, "storage", akey, p[len("storage:"):])
#|     return None
#|
#|
#| def frontmatter(it, dupes, aliases=()):
#|     f = it["f"]
#|     lines = ["---", "type: source", f"title: \"{f.get('title', '').replace(chr(34), chr(39))}\""]
#|     if aliases: lines.append("aliases: [" + ", ".join(f'"{a}"' for a in aliases) + "]")
#|     lines += [f"revision: \"{f.get('edition') or f.get('date', '').split(' ')[-1] or 'unknown'}\"",
#|              f"location: \"zotero://select/library/items/{it['key']}\"",
#|              f"zotero_key: {it['key']}"]
#|     if dupes: lines.append(f"zotero_duplicates: [{', '.join(dupes)}]")
#|     pdf = pdf_path(it)
#|     if pdf: lines.append("pdf: '" + pdf.replace("'", "''") + "'")  # single quotes: Windows backslashes stay literal
#|     if f.get("DOI"): lines.append(f"doi: \"{f['DOI']}\"")
#|     if f.get("ISBN"): lines.append(f"isbn: \"{f['ISBN'].split(' ')[0]}\"")
#|     tags = ["zotero"] + [re.sub(r"\W+", "-", c.lower()).strip("-") for c in it["col"]]
#|     lines += [f"tags: [{', '.join(tags)}]", f"updated: {TODAY}", "---", ""]
#|     return "\n".join(lines)
#|
#|
#| def main():
#|     items = load()
#|     # merge duplicates (same title + creators)
#|     groups = {}
#|     for it in items:
#|         sig = (it["f"].get("title", "").lower(), tuple((l or "").lower() for l, fi, ct in it["cr"]))
#|         groups.setdefault(sig, []).append(it)
#|     existing = {}
#|     for p in glob.glob(os.path.join(VAULT, "08-Sources", "**", "*.md"), recursive=True):  # find cards wherever they sit
#|         m = re.search(r"^zotero_key: (\w+)", io.open(p, encoding="utf-8").read(), re.M)
#|         if m: existing[m.group(1)] = p
#|     made, updated, index = 0, 0, {}
#|     for grp in groups.values():
#|         grp.sort(key=lambda x: (not x["col"], x["key"]))
#|         it, dupes = grp[0], [g["key"] for g in grp[1:]]
#|         ref = ieee(it)
#|         path = existing.get(it["key"]) or next((existing[d] for d in dupes if d in existing), None)
#|         aliases = []
#|         if path:  # rename the card when its derived name changed; the old name stays an alias so links keep working
#|             txt = io.open(path, encoding="utf-8").read()
#|             m = re.search(r"^aliases: \[(.*)\]$", txt, re.M)
#|             if m: aliases = [q or u.strip() for q, u in re.findall(r'"([^"]*)"|([^,"]+)', m.group(1)) if (q or u.strip())]  # quoted names may hold commas
#|             else:  # block list, as Obsidian writes it after a property edit
#|                 m = re.search(r"^aliases:\s*\n((?:\s+- .*\n)+)", txt, re.M)
#|                 if m: aliases = [a.strip()[2:].strip().strip('"\'') for a in m.group(1).splitlines() if a.strip()]
#|             want = os.path.join(SRC, card_name(it) + ".md")
#|             old = os.path.splitext(os.path.basename(path))[0]
#|             if os.path.normcase(want) != os.path.normcase(path) and not os.path.exists(want):
#|                 os.rename(path, want); path = want
#|                 if old not in aliases: aliases.append(old)
#|         head = frontmatter(it, dupes, aliases) + f"## Reference\n{ref}\n"
#|         if dupes: head += f"\nDuplicate in Zotero: {', '.join(dupes)} (same title and authors). Merge them in Zotero.\n"
#|         if path:
#|             body = io.open(path, encoding="utf-8").read()
#|             tail = body[body.index("## Cited values"):] if "## Cited values" in body else "## Cited values\n| Value | Where (page/section) | Used by |\n|---|---|---|\n"
#|             new = head + "\n" + tail
#|             if new != body:
#|                 io.open(path, "w", encoding="utf-8", newline="\n").write(new); updated += 1
#|         else:
#|             path = os.path.join(SRC, card_name(it) + ".md")
#|             if os.path.exists(path):  # name taken by another item's card (e.g. another version of the same document): never overwrite it
#|                 path = os.path.join(SRC, f"{card_name(it)} ({(it['f'].get('date') or '')[:10] or it['key']}).md")
#|                 if os.path.exists(path): path = os.path.join(SRC, f"{card_name(it)} ({it['key']}).md")
#|             io.open(path, "w", encoding="utf-8", newline="\n").write(
#|                 head + "\n## Cited values\n| Value | Where (page/section) | Used by |\n|---|---|---|\n"); made += 1
#|         for c in (it["col"] or ["Unfiled"]):
#|             index.setdefault(c, []).append((os.path.splitext(os.path.basename(path))[0], ref))
#|     out = [f"# Zotero index", "", f"_Generated {TODAY} by `bin/zotero_sync.py` from `{ZDIR}`. Zotero is the source of truth; do not edit by hand._", "",
#|            f"{len(groups)} items. Open a card for the PDF link and cited values.", ""]
#|     for c in sorted(index, key=lambda x: (x == "Unfiled", x)):
#|         out.append(f"## {c}")
#|         for n, r in sorted(index[c]):
#|             out.append(f"- [[{n}]]: {r}")
#|         out.append("")
#|     io.open(os.path.join(SRC, "Zotero index.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
#|     print(f"{len(groups)} items: {made} cards created, {updated} updated; index written")
#|
#|
#| if __name__ == "__main__":
#|     main()
#|
#=== FILE: glossary.md
#| # Glossary: shorthand and dictation
#|
#| Shorthand, abbreviations and recurring speech-to-text mis-hearings.
#| Grep a word; don't read the whole file. Add new mis-hearings here.
#|
#| ## Dictation
#| - "<heard>" → <meant>
#|
#| ## Shorthand
#| | Shorthand | Means |
#| |---|---|
#|
#=== FILE: me-rules.md
#| # {NAME}'s working rules by topic
#|
#| Task-specific rules. Grep the topic you need; don't read the whole file. Always-on rules go in [[me]].
#|
#| ## Documents for others (Word, PDF, PowerPoint, shared pages)
#|
#| ## Calculations, equations, plots
#|
#| ## Sources, PDFs, live data
#|
#| ## 3DEXPERIENCE and PLM portal
#|
#| ## Code
#|
#| ## Vault format and Git
#|
#| ## Tests
#|
#| ## Files and folders
#|
#| ## Office chores
#|
#| ## Working principle
#|
#| ## Voice
#|
#=== FILE: me.md
#| # About {NAME}
#|
#| Always-on context, loaded every session. Keep under 60 lines. Task-specific rules go in [[me-rules]].
#| Setup: not done (the assistant fills this file in at the first session, then writes `Setup: done`)
#|
#| ## Role
#| - <role, team, company>
#|
#| ## Current focus
#| - <projects that matter now, as links>
#|
#| ## Always
#| - <preferences that apply to every reply: language, length, units, tone>
#|
#| ## Look up, don't load
#| - People: grep [[people]]. Shorthand and dictation mis-hearings: grep [[glossary]]. Rules by topic: grep [[me-rules]].
#|
#=== FILE: people.md
#| # People
#|
#| {NAME}'s contacts and the {COMPANY} company directory. Read on demand, not every session: grep it for a name (`grep -i "<name>" people.md`).
#|
#| ## Contacts
#| | Name | Role / relation | Notes |
#| |---|---|---|
#|
