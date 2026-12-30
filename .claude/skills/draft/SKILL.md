---
name: draft
description: Draft text for other people from the vault record, such as status updates, handover notes, issue summaries, test reports and meeting recaps, citing entry IDs. Use when {NAME} asks to write up, summarise, hand over or report something.
argument-hint: "[what, for whom]"
---

# Draft for others

Request: $ARGUMENTS

1. Collect the relevant entries: follow links from the project or system, and filter by date range if one is given.
2. Write for the audience: a colleague, a manager, a customer such as ESA, or an agent. State the current status first, then the evidence.
3. Cite entry IDs (and sources for values) so readers can dig deeper. Use plain text IDs, not wikilinks, when the draft leaves the vault.
4. Exclude `#personal` notes. For external audiences (customers), flag anything that may be internal-only and ask before including it.
5. Say plainly what is unknown or unresolved.
6. Put the draft in chat. Save it as a `NOTE` only if {NAME} asks.
7. **Word documents for {COMPANY}** (ICDs, specifications, reports, plans): never hand-build the layout. Write a Markdown spec (YAML front matter + body) and run `python bin/dv_docx.py <spec.md> <out.docx>`; it fills the {COMPANY} house template ([[{COMPANY} Word template]]): header, cover table, change log, signatures, title/abstract, acronyms, definitions, contents, numbered headings and `Grid Table 4 Accent 1` tables. Save the spec next to the `.docx` on OneDrive so the document can be regenerated. **{NAME} edits the Word file directly; never discard those edits**: generate straight to the final path; if the script stops with a diff, read it, carry every change into the spec (text, names, layout such as figure grids), then rerun with `--force`. Each regeneration is a new file with the next version number (`_iss.0.1`, `_iss.0.2` …, also in `file_name:`); pass the previous version with `--prev` so its edits are checked; never overwrite it. The same rule applies to PowerPoint or any other generated file: read his changes and update the intermediate before regenerating. Then open it in Word (PowerShell COM) to update the contents table and export a PDF; render pages and check them before handing over.
