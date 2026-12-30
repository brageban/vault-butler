---
name: meeting
description: Create or extend a meeting note from fragments {NAME} sends before, during or after a meeting. Extracts decisions, action items (as TODO entries) and open questions, and links the note to its project and people.
argument-hint: "[topic or notes]"
---

# Meeting notes

Input: $ARGUMENTS

1. **Find or create** `02-Meetings/YYYY-MM/YYYY-MM-DD <topic>.md` from `Templates/meeting.md`. The `title:` property starts with the date: `title: "YYYY-MM-DD <meeting title>"`. If a note for this meeting already exists today, append to it. {NAME} often sends notes in bursts during a meeting.
2. **Attendees** as `Name (Org)`. Resolve first names by grepping `people.md`, and add new people there.
3. **Keep {NAME}'s notes** under *Notes*, cleaned up for a stranger: expand shorthand, keep the structure, never drop content.
4. **Extract**:
   - **Decisions**: also add them to the project page's *Decisions*.
   - **Action items**: create a `TODO` entry for each (owner, due date if stated) and list them as `- [ ] [[TODO-xxxx]] owner, task, due`. Items owned by other people get `waiting_on: <name>`.
   - **Open questions**: if any belongs to an issue, link it there.
5. **Ask after the meeting, not during it.** While fragments keep coming, only capture. When {NAME} signals the meeting is over (or in the next session), ask at most one line about unclear owners or dates.
6. Log the raw fragments to `00-Log/` as usual, with the marker `→ [[YYYY-MM-DD <topic>]]`.
7. Commit: `meeting: <date> <topic>`.

Older meeting notes without frontmatter: don't rewrite them unless {NAME} asks, but link to them when they're relevant.
