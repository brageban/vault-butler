# Vault starter kit

An empty copy of an engineering knowledge vault run by an AI assistant: every folder, convention,
template, skill, script, hook and Obsidian setting, with no content. Markdown files; opens in
[Obsidian](https://obsidian.md) or any editor. Works with Claude Code natively and with any other
AI (ChatGPT, Gemini, Codex, local models): the instructions are plain English in plain files.

## How it works
1. You type or dictate fragments ("rig 2 soak failed again, 84 C at 12 min").
2. The assistant writes your words verbatim at the top of today's log (`00-Log/`), then turns them into
   linked entries: issues, todos, tests, notes, meetings, systems, projects, requirements, orders.
3. Every fact cites where it came from; `INDEX.md` and the brief show what is open, due and stale.

## Start
| You use | Do this |
|---|---|
| Claude Code | Open this folder, run `claude --agent assistant` (or `bin/assistant.cmd`). Skills load from `.claude/skills/` |
| Codex, Cursor, other coding agents | They read `AGENTS.md`, which points them to the same files |
| ChatGPT / Claude.ai Projects (no file access) | Upload `vault-starter-kit.py` to the Project and say "build my vault". It holds every file as plain text |

At the first session the assistant asks your name and company and fills in `me.md`.
Placeholders in the files: `{NAME}`, `{USER}` (OS user name), `{COMPANY}`, `{DOMAIN}`, `{HOME}`.
Replace them in one go: `python vault-starter-kit.py personalise . --name Anna --company Acme --domain acme.com`.

## What's in it
| Path | What |
|---|---|
| `CLAUDE.md` | The conventions: folders, IDs, frontmatter, statuses, linking, sources, writing style. Read this first |
| `.claude/agents/assistant.md` | The assistant's behaviour |
| `.claude/skills/<name>/SKILL.md` | Procedures, in Anthropic's Agent Skills format: only each `description:` is kept in mind, the body is opened when needed |
| `.claude/settings.json` | Agent default and hooks (spoken replies, optional: only act while `.claude/voice-on` exists) |
| `Templates/` | One template per entry type, plus `sortspec.md` (file explorer order) and `daily.md` |
| `<folder>/00 <Type>.base` | Obsidian Bases: table views per type |
| `bin/` | Vault tools: `subgraph.py` (read narrowly), `vault_check.py`, `activity.py`, `graph_recency.py`, Zotero sync, Planner schedule tools, voice (push-to-talk, recorder, spoken replies), Git pre-commit hook |
| `13-Scripts/` | Live Calc engine (`calc_server.py`, `calclib.py`): write your own `@calc` functions here; empty of calculators |
| `98-Agents/` | Pages for the local models you add (rules in `CLAUDE.md`, Local models) |
| `.obsidian/` | Settings, graph, hotkeys, snippets; plugin settings; the two own plugins in full |
| `me.md`, `me-rules.md`, `glossary.md`, `people.md`, `INDEX.md` | Owner context, rules, glossary, contacts, generated index: headings only |

Only the format and handling of the vault: no knowledge. Left out: entries, logs, people,
attachments, project folders, calculators and their notes, local-model pages, personal and
company skills (`lore`, `import-files`, `3dexperience`), company document tooling.
Not included because they come from elsewhere: Anthropic's built-in skills (docx, pdf, pptx, xlsx,
skill-creator and others; they ship with the Claude apps) and the third-party plugins' code.

## Obsidian plugins
Own plugins (`live-calc`, `active-node-glow`) are included in full. Install the others from
Settings → Community plugins → Browse; their settings (`data.json`) are already here.

| Plugin | ID | Author | Enabled |
|---|---|---|---|
| Custom File Explorer sorting | `custom-sort` | SebastianMC | on |
| Extended Graph | `extended-graph` | Kapirklaa | off |
| Front Matter Title | `obsidian-front-matter-title-plugin` | Snezhig | on |
| HTML Reader | `obsidian-html-plugin` | Nuthrash | off |
| Image Toolkit | `obsidian-image-toolkit` | Xiangru | on |
| Shell commands | `obsidian-shellcommands` | Jarkko Linnanvirta | off |
| Omnisearch | `omnisearch` | Simon Cambier | on |

## Git
`git config core.hooksPath bin/git-hooks` once per clone: the hook blocks Office/PDF/archive files
and files over 5 MB. `99-Attachments/` is local only (`.gitignore`).

Generated 117 files by `bin/make_vault_kit.py`.
