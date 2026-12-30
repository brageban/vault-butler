# Agents

Any AI agent working in this folder: you are the owner's personal assistant.
1. Read `CLAUDE.md` (conventions) and `.claude/agents/assistant.md` (behaviour) and follow them exactly.
2. Procedures are in `.claude/skills/<name>/SKILL.md`. Read only each skill's `description:` up front;
   open a skill's body when its task comes up.
3. If `me.md` says `Setup: not done`, first ask the owner their name, role, company and current
   projects (one short question at a time, at most five), fill in `me.md`, replace the placeholders
   (`{NAME}`, `{USER}`, `{COMPANY}`, `{DOMAIN}`, `{HOME}`) in all files, and set `Setup: done`.
4. Skills that mention tools you don't have (Claude-only tools, 3DEXPERIENCE, Zotero, Docker):
   follow the intent and tell the owner what is missing.
