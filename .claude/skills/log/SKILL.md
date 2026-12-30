---
name: log
description: Turn {NAME}'s raw input (typed fragments or unprocessed 00-Log lines) into vault entries such as issues, todos, test results, notes and system/project updates, with backlinks and citations. Use for any new information {NAME} gives that isn't a meeting or a sketch.
argument-hint: "[what happened]"
---

# Log input into the vault

Input: $ARGUMENTS (or unprocessed lines in `00-Log/`)

## Goal
Every fact in {NAME}'s input ends up in the right entry, cited and linked, so another engineer can act on it without asking him. The log keeps what he said; the entries hold the current state.

## Done when
- The input is a line at the top of `00-Log/<YYYY-MM>/<today>-log.md`, under the `# YYYY-MM-DD` heading (create the file or month folder if missing), `- HH:MM <verbatim>`, time from `date +%H:%M`. Lines already in the log are not added again.
- Each item in it (one message often holds a test result, an issue update and a new todo) is in an entry made from `Templates/` per `CLAUDE.md`: next free ID, `aliases: [ID]`, quoted wikilinks in properties, citation `(log YYYY-MM-DD HH:MM)`.
- Links run both ways: the other entry's `links:`, the issue's investigation log, the system page and project page (Open items, History newest first).
- The log line ends with ` → [[ID]] [[ID]]`.
- `INDEX.md` is regenerated (layout in the `brief` skill) and `python bin/graph_recency.py` has run (graph colours by age).
- The change is committed as `log: <IDs> <short summary>`, and {NAME} gets one or two lines: what was filed, a notable observation, the open question if any.

## How to judge
- **Resolve before asking.** Grep aliases, titles, system names, `people.md` and `glossary.md` (shorthand) for "again", "the fan", "Tuesday's run". {NAME} gives fragments on purpose; asking what the vault already says wastes his time.
- **Update over create.** A repeated failure goes onto the open issue's investigation log, not a new issue, because duplicates split the history.
- **Fill from the record**: system configuration, the previous result on the same system, spec limits from `08-Sources/`, the project.
- **Gaps**: ask only what changes the conclusion or is needed to reproduce or act, in one plain-text line. Everything else is `unknown`, so filing never waits on him.
- **Prerequisites** go in `depends_on:` of the dependent item.
- **Closing a todo** (`done`/`dropped`): `git mv` it to `05-Todos/Done/YYYY-MM/` or `Dropped/YYYY-MM/` (month closed), remove it from Open items, tick it in its meeting note, add a History line.
- **New literature** (paper, book, DOI): `python bin/zotero_add.py <DOI or file>`, which also writes its card; mark the log line `→ [[<card name>]]`.

| Signal | Type |
|---|---|
| Something is wrong or unexpected | issue, or an update to an open one |
| "need to", "should", "order", "ask X" | todo (`waiting_on:` when it depends on a person) |
| Measured values, pass/fail, a run | test |
| "decided", "learned", "note that", an idea | note |
| Changed configuration, part swap, firmware | system page History, plus a note if significant |

## Test results
Values carry their conditions. Compare with the limit (cite its source) and with the previous run on the same system. Without a recorded limit the status is `inconclusive (no limit recorded)` and you ask for the limit, because pass or fail without a limit is a guess.
