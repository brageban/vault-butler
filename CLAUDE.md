# Vault conventions

This Obsidian vault is {NAME}'s engineering knowledge base: projects, meetings, issues, tests, todos, notes and sketches. It is written so any engineer or agent can get full context without asking {NAME}.

Every agent working here follows these conventions. The personal assistant's behaviour lives in `.claude/agents/assistant.md`, and its procedures in `.claude/skills/`.

## Source of truth
There are two layers:
1. **`00-Log/YYYY-MM/YYYY-MM-DD-log.md`: raw capture**, one subfolder per month. New lines go at the top, directly under the `# YYYY-MM-DD` heading, so the newest is first (reverse chronological). Existing lines are never rewritten: what {NAME} actually said or sent, timestamped. It records provenance, not current state.
2. **Entries (every other folder): the source of truth for current state.** They are updated in place. Every fact in an entry cites its origin, either a log line ``, a meeting, or a source document.

`INDEX.md` and the open-items lists on system and project pages are generated views. Never edit them by hand as primary data.

Log line format:
```
- 14:32 rig2 soak failed again 84C @12min, prob fan → [[TST-0012]] [[ISS-0004]] [[TODO-0031]]
```
A line with no `→` has not been processed yet. {NAME} may add lines by hand (at the top), and they are processed in the next session.

## Where things go
| Folder | Contents | File name |
| --- | --- | --- |
| `00-Log/` | Daily raw capture (see above), in month subfolders `YYYY-MM/` | `YYYY-MM/YYYY-MM-DD-log.md` |
| `01-Quests/` | Live projects, set by `quest:`: `arc` = story arc (the project; `arc:` links to itself so bases group it with its quests), `main` = main quest (a subset of an arc, `arc:` link; a system page can carry `quest: main` itself, e.g. [[<system>]], instead of a same-named quest page), `side` = side quest (`arc:` and `main_quest:` links if adjacent, none if decoupled). Every quest (arc, main or side, including a system page acting as one) has a running `quest_id: QST-0001`, one sequence for all quest types (todos keep their own `TODO-` sequence), also in `aliases:`. Closed ones move to `01-Quests/Complete/`, `01-Quests/Dropped/` or `01-Quests/Failed/` | `Story Arc - <name>.md` / `Main Quest - <name>.md` / `Side Quest - <name>.md` |
| `02-Meetings/` | Meeting notes, in month subfolders `YYYY-MM/` like the log. Obsidian's daily note ("Open today's daily note") is created there as `YYYY-MM-DD-note.md` from `Templates/daily.md` | `YYYY-MM/YYYY-MM-DD <topic>.md`, or `YYYY-MM/YYYY-MM-DD-note.md` without a topic |
| `03-Issues/` | Problems being tracked | `ISS-0001.md` |
| `04-Tests/` | Test plans and results, in month subfolders `YYYY-MM/` by `created:` | `YYYY-MM/TST-0001.md` |
| `05-Todos/` | Actionable tasks that are still live (`open`, `doing`, `waiting`). Finished ones move to `05-Todos/Done/YYYY-MM/` (`done`) or `05-Todos/Dropped/YYYY-MM/` (`dropped`), in month subfolders by the month closed | `TODO-0001.md` |
| `06-Notes/` | Decisions, learnings, personal notes, in month subfolders `YYYY-MM/` by `created:`. Archived notes (`status: archived`) move to `06-Notes/Archive/`. A note about one system that has its own subfolder in `07-Systems/` (e.g. `04_Software/3DEXPERIENCE/`) lives there instead, next to its tips and conventions; it keeps the `NOTE-` ID sequence; so do calculator how-to notes in `13-Scripts/` | `YYYY-MM/NOTE-0001.md` |
| `07-Systems/` | One page per rig, unit, component, tool or setup, in numbered subfolders `01_Valves/`, `02_Actuators/` (actuator configurations of a valve, e.g. <actuator configurations>), `03_Motors/`, `04_Software/` (a large system gets its own subfolder, e.g. `04_Software/3DEXPERIENCE/`), `05_Testbenches/`, `06_Misc/`, `07_Test_Hardware/` (test capability: equipment used to run tests, by kind, e.g. `01_Power_Supplies/`) | `<name>.md` |
| `08-Sources/` | One card per reference document. `Zotero/`: literature cards generated from Zotero, plus `Zotero index.md`. `Internal/`: hand-written cards for internal documents (presentations, spreadsheets, BOMs, wiki pages, standards) | `<name>.md` |
| `09-Companies/` | One page per company: customers, partners, suppliers, competitors, agencies (`role:`). Key contacts and projects; people details stay in `people.md` | `<name>.md` (e.g. `<Company Name>.md`, short names as `aliases:`) |
| `10-Timelines/` | Project schedule snapshots, read only: MS Project XML (MSPDI) built from each Planner export with `python bin/planner_to_mspdi.py`, one Git commit per export (author date = export date), opened in [[ProjectLibre]]. No base (Bases only list Markdown). Slip tables: `python bin/schedule_slips.py` | `<project> schedule.xml` |
| `11-Requirements/` | One node per requirement, customer or internal (`origin:`), in a numbered subfolder per project (`01-<PROJECT>/`, `02-<PROJECT>/`), plus a `.base` traceability view per project | `REQ-YY-XXX.md`: `YY` = project index (the subfolder number), `XXX` sequential per project. The source's own ID (`t4_rov-006`) goes in `source_id:`, `aliases:` and the start of `title:` |
| `12-Orders/` | One note per Odoo purchase or manufacturing order (`kind:`) that the vault tracks: why it matters, problems, amendments, history. Odoo stays the source of truth for prices and quantities. Problems with an order are issues and chasing it is a todo, both linked to the order; vendor company pages list their orders | `<Odoo ref>.md` (`P04616.md`; slashes become hyphens, `WH-MO-00012.md`) |
| `13-Scripts/` | Live calculators: generic Python functions (`@calc`, see `calclib.py`), grouped in modules by topic (`fits.py`, `bolted_joint.py`), returning Markdown. Any note calls them in a ` ```calc ` block (`iso_fit(D_mm=10, hole="H7", shaft="g6")`); the own plugin Live Calc renders the result live through `calc_server.py`. Functions hold no project data: values and their sources go in the block, as comments if needed. Units in the argument names (`p_MPa`). One how-to `NOTE-` page per function family lives here. Without Obsidian: `python 13-Scripts/calc_server.py --note <note>` | `<topic>.py`, `NOTE-0001.md` |
| `98-Agents/` | The assistant's own tooling: local models and their rules ([[Local LLM]], [[Kokoro]], [[Whisper]]). Not {COMPANY} systems | `<name>.md` |
| `99-Attachments/` | Images (≤ 5 MB) in month subfolders `YYYY-MM/` like the log (embeds resolve by file name, so moving never breaks them; files Obsidian drops in the root are sorted in at the next session); notebook sketches in `99-Attachments/sketches/`; HTML test reports in `99-Attachments/reports/YYYY-MM/` (test month; ≤ 5 MB by default, larger for valuable hardware test reports); test data (CSV, JSON, analysis outputs; no TDMS, each file ≤ 5 MB) in `99-Attachments/data/YYYY-MM/<YYYY-MM-DD> <unit> <test>/`. All of `99-Attachments/` is local only, not in Git (`.gitignore`): Git tracks the text history; the vault folder is copied as a whole to move it. Reports are linked from their source card as **Local copy**. No other documents (see Sources and truth) | `YYYY-MM/YYYY-MM-DD <slug>.jpg` |
| `Templates/` | Templates for every type above | |
| `Misc/` | Older free-form notes. Leave them as they are unless asked. | |

Each type folder (`01-Quests/` to `13-Scripts/` except `10-Timelines/`, and each project subfolder of `11-Requirements/`) has an Obsidian Base `00 <Type>.base` (e.g. `00 Todos.base`). The plugin Custom File Explorer sorting puts `00 ` files above the subfolders, as set in `Templates/sortspec.md`; a new `11-Requirements/` project folder gets a `target-folder:` line there. Bases are views: update them when a type gains a property, never store data in them.

`INDEX.md` is the generated overview of what's open. `me.md` holds {NAME}'s always-on context (role, focus, preferences; kept under 60 lines, loaded every session); `me-rules.md` his task-specific rules by topic and `glossary.md` shorthand and dictation mis-hearings (grep both, don't read them whole); `people.md` holds contacts and the company directory.

IDs are sequential per type: find the highest existing number, including subfolders such as `05-Todos/Done/` and the month folders (for notes, also `07-Systems/` and `13-Scripts/`), and add one. IDs never change and are never reused. Requirements are numbered per project (`REQ-01-001`). They were renamed once from `REQ-0001` (2026-11-04); the old IDs stay as aliases.

## Frontmatter
Every entry uses its template's YAML frontmatter, which Obsidian shows as properties. Rules:
- `aliases: [ISS-0004]` (for search only; links resolve by file name). Files are named by ID only (`ISS-0004.md`) so `[[ISS-0004]]` opens the entry. The readable name is the `title:` property, shown in the file explorer by the community plugin Front Matter Title. Never put a title in a file name. Exception: meeting `title:` properties start with the date, `title: "2026-10-27 Polaris kickoff"`.
- Links in properties are quoted wikilinks: `links: ["[[TST-0012]]", "[[rig-2]]"]`.
- Dates are ISO (`2026-10-21`). `updated:` is set on every edit.
- Valve system pages (`07-Systems/01_Valves/`) carry `icon: cog`: Extended Graph draws it as a gear inside the graph node.
- Notes carry `kind:` and their `title:` starts with it, capitalised (`title: "Calculation: Tube wall thickness vs MEOP"`):
  - `calculation`: sizing, stress, flow or tolerance numbers worked out from inputs
  - `knowledge`: what a book, article, talk or observation says
  - `decision`: a choice made, with the options and why
  - `requirement`: what something must meet, and how it is read
  - `idea`: a concept not yet pursued
  - `how-to`: how to use a tool, setup or procedure
  - `overview`: a map of documents, deliverables or work
  - `conversation`: outcome of a chat, email or call
  - `lessons-learned`: what went wrong or right, to reuse
  - `personal`: private (also tagged `#personal`)
- Statuses:
  - issue: `open | investigating | blocked | resolved | wontfix`
  - project: `active | paused | complete | dropped | failed`. A project set to `complete`, `dropped` or `failed` moves to the matching subfolder of `01-Quests/` (`git mv`).
  - todo: `open | doing | waiting | done | dropped`. When a todo becomes `done` or `dropped`, move the file to `05-Todos/Done/YYYY-MM/` or `05-Todos/Dropped/YYYY-MM/` (month closed, `git mv`), and back if it is reopened. Links keep working because Obsidian resolves them by file name.
  - todo priority (urgency): `low | normal | high | urgent`, default `normal`, set by {NAME} by hand. Graph colours: green, yellow, orange, red. An `urgent` todo also starts its `title:` with `! ` (the graph cannot draw an icon). Closed todos (`done`, `dropped`) turn grey in the graph through their folder.
  - test: `planned | pass | fail | inconclusive`
  - order: `draft | confirmed | in-production | received | done | cancelled`

## Linking
- Every entry links to its project (`project:`) and the systems involved (`systems:`).
- Projects link the companies involved in `companies:` and the customer in `customer:` (a company link, or `internal ({COMPANY})`). Company pages list their projects.
- Links go in both directions: when TST-0012 references ISS-0004, add TST-0012 to ISS-0004's `links:` and to its investigation log.
- System and project pages keep an **Open items** list and a dated **History** that point at entries. History is newest first: add new lines at the top of the list.
- Meeting action items become `TODO` entries, linked from the meeting note.
- Every requirement has a `form:`: `written` (document, MoM, email) or `oral` (said in a meeting or conversation, nothing written). Requirements should be written; an oral one cites who said it and when, and stays flagged until it is written down.
- Every requirement has an `origin:` (`customer` or `internal`) and an `owner:`, the named person who stated it and can be asked about it (`unknown (<company>)` if no name is on record). Customer requirements also carry `customer:`. Internal requirements get a vault `source_id:` (`INT-<project>-01`) and cite where they were stated (meeting, log line, note).
- Requirements change as the project runs, often in MoMs. Each node has a `status:` (`proposed | approved | changed | disputed | rejected | removed`) and a `## History` (newest first) with every change and its source (MoM page, meeting, log line). A requirement first stated in a MoM gets its own node (`source_id: MOM-<project>-01`). Never delete a removed requirement: set `status: removed`.
- Requirements: tests, notes, meetings and todos that verify or use a requirement list it in `requirements:` (`"[[REQ-01-006|t4_rov-006]]"`); the requirement node lists them back in `verified_by:` (tests, analyses that close it) or `traced_from:` (everything else). Requirement text is quoted verbatim with source and page; overrides (e.g. a MoM) go under its Notes.
- Prerequisites go in `depends_on:` on the dependent todo or test (`depends_on: ["[[TODO-0033]]"]`). Obsidian's graph and backlinks show the chain. "33 blocks 32" means TODO-0032 gets `depends_on: ["[[TODO-0033]]"]`.

## Sources and truth
- Never invent values, dates, names or sources.
- Inferred values are marked `(inferred: <reason>)`. Values nobody has recorded are written as `unknown`.
- Cite as `[[source-name]] p.4` or `[[source-name]] §3.2`. Source cards list each cited value with its page.
- **Literature lives in Zotero** (`{HOME}\Zotero`), the source of truth. `python bin/zotero_sync.py` creates and updates one card per item in `08-Sources/Zotero/` (it owns the frontmatter and the IEEE `## Reference`; `## Cited values` and below belong to the vault) and writes `08-Sources/Zotero/Zotero index.md`. Add new literature with `python bin/zotero_add.py <DOI, .bib/.ris or .pdf file>` (Zotero must be running; a PDF goes to Zotero storage, never the vault, and only its metadata reaches the card; a PDF Zotero cannot recognise gets `--meta item.json` or `--doi <DOI>`, which creates the item with its PDF without any JavaScript in Zotero), never by hand-writing a card. Internal PDFs go into the Zotero collection `dv-internal` (`zotero_add.py <pdf> --meta item.json --collection dv-internal`); confidential external documents go in `Conf`. Other internal documents (Word, Excel, PowerPoint, wiki) get hand-written cards in `08-Sources/Internal/` with an IEEE-style `## Reference`.
- **`08-Sources/` holds references that dictate decisions** (literature, specifications, drawings, standards). Orders and other transactions go to `12-Orders/`, not Sources.
- **Documents stay out of the vault.** Word, Excel, PowerPoint, PDF and archive files live on OneDrive or the shared drive; the vault gets a card in `08-Sources/Internal/` with `location:` and an IEEE `## Reference`. Pictures stay in `99-Attachments/`; so do HTML test reports up to 5 MB (`99-Attachments/reports/`, `YYYY-MM-DD <unit> <run>.html`), so they open from the vault. Attachments are not in Git; Git blocks these document types and any file over 5 MB (`.gitignore`, `bin/git-hooks/pre-commit`; a new clone needs `git config core.hooksPath bin/git-hooks`).
- **Read PDFs with MarkItDown** (Microsoft, `markitdown <file>.pdf > out.md`, output to the scratchpad, never into the vault).
- **Note when live data was imported.** Data copied from anything that can change (OneDrive/SharePoint files, spreadsheets, web pages, Odoo, 3DX) carries its import date: `imported: YYYY-MM-DD` on source cards, and `(imported YYYY-MM-DD)` next to copied values in other entries. Re-importing updates the date.
- Sketches are embedded with `![[...]]` and transcribed: dimensions, labels and intent in text, so they can be searched.

## Writing style
- **Write as little as possible to get the point across.** This applies to every folder. Cut background, repetition and explanations a reader can get from a link. Keep facts, values, citations and `unknown`/inferred markers.
- Write entry bodies for a stranger: full names on first mention, no private shorthand (look up shorthand in `glossary.md`). Spell out every abbreviation on first use in an entry.
- SI units with conditions: `84 °C @ 12 min, ambient 22 °C`. 24-hour times.
- Formulas go in backticks (`r = (Ao/Af) ...`). Bare `[...](...)` is a Markdown link: clicking it creates an empty note.
- Short sections, tables for parameters and results, bullet lists for logs.

## Code in the vault
Scripts in `bin/` and `13-Scripts/`: reuse an existing function or module before writing a new one, and never add a dependency for a few lines.

## Personal vs. work
Notes tagged `#personal` are {NAME}'s private notes. Keep them out of summaries and drafts meant for other people.

## Local models
Every local model the agents use (language models, speech-to-text, text-to-speech) runs under the [[Local LLM]] rules: air-gapped Docker container (`network_mode: none`), pinned image and package versions, model checksums, a page in `98-Agents/`. Never a native, networked install. Text-to-speech: [[Kokoro]]; speech-to-text: [[Whisper]].
