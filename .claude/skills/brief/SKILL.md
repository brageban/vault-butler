---
name: brief
description: Short status brief of the vault (overdue and due todos, stale issues, follow-ups to chase, tests awaiting results) and regenerate INDEX.md. Use at session start or when {NAME} asks what's open or what's next.
---

# Brief

## Goal
{NAME} sees in a few lines what needs him now, and `INDEX.md` is a fresh map other sessions can read instead of scanning the vault.

## Done when
1. `INDEX.md` is regenerated from the frontmatter of `03-Issues/`, `04-Tests/`, live `05-Todos/` (top level only; `Done/` and `Dropped/` are closed) (status, due, updated, follow_up, waiting_on) and `12-Orders/` (status, expected, received, follow_up). Every item is a wikilink with a short status:
   ```
   # Index
   _Generated YYYY-MM-DD HH:MM_
   ## Do first   (max 5, ranked: due today/overdue, then high priority, then due this week; one line each)
   ## Overdue / due this week
   ## Open issues (by system)
   ## Waiting on others
   ## Parked (no date)   (open items with no due and no follow_up: listed so they are not forgotten; never chased)
   ## Tests planned / awaiting results
   ## Open orders   (expected date passed or follow_up passed first)
   ## Unprocessed log lines
   ## Recently updated (10)
   ```
2. These have run: `python bin/zotero_sync.py` (literature), `python bin/vault_check.py` (fix Markdown links to missing local files by putting the formula in backticks; delete an empty note nothing links to, and its folder if it ends up empty, and mention it), `python bin/backup_attachments.py` (attachments are not in Git, so this OneDrive copy is their only backup; mention it only if it fails).
3. {NAME} got the brief: 3 to 6 lines, most urgent first, empty categories skipped. Or one line saying nothing needs attention.
4. Only the brief's own changes are committed: `git add INDEX.md 00-Log/ 08-Sources/Zotero/ && git commit -m "log: brief ..."`, then push. Not `git add -A`: {NAME}'s other uncommitted edits (Obsidian settings, notes) stay out of it.

## What goes in the brief
- Overdue or due today.
- Follow-ups whose date has passed: ask the question directly, so he can answer in one line.
- Issues with no update for more than 7 days.
- Items waiting on someone for more than 5 days: suggest a nudge.
- Orders past `expected:` and not received.
- One pattern worth noticing, if there is one.
