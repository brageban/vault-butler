---
id: REQ-YY-000            # YY = project index (11-Requirements subfolder), XXX sequential per project
aliases: []             # [REQ-YY-XXX, <source_id>]
source_id:              # the source's own ID (t4_rov-006); a vault ID (USDV-01) if the source numbers none
type: requirement
status: proposed        # proposed | approved | changed | disputed | rejected | removed
origin:                 # customer | internal
form:                   # written | oral
customer:               # "[[company]]" or internal ({COMPANY})
owner:                  # named person who stated it (can be questioned)
title:                  # "<source_id> <source title>"
project:
systems: []
section:                # source section or requirement type
source:                 # link to the source card
page:
tbd: false              # true if the text has TBD/TBC
compliance: unknown     # {COMPANY} assessment
verification_dev:       # T test, A analysis, I inspection, RoD review of design
verification_qual:
verification_acc:
verified_by: []         # tests and analyses that close it: ["[[TST-0001]]"]
traced_from: []         # notes, meetings, todos that use it
created:
updated:
tags: [requirement]
---

> verbatim requirement text

<source card link> p.X

## Notes
- overrides (MoM), comments

## History
- YYYY-MM-DD: what changed (source, page)
