"""Milestone slip table across Planner schedule exports, as Markdown.

    python bin/schedule_slips.py <export.xlsx> [<export.xlsx> ...]

Rows are exports (oldest first), columns are milestones matched by name pattern;
each cell is the finish date. Last row: total slip in weeks, first export to last.
"""
import os
import re
import sys

from planner_to_mspdi import read

MILESTONES = [  # (column, regex on the task name)
    ("M2 end of breadboard", r"^Milestone-2"),
    ("PDR", r"Design Review"),
    ("M3 MRR", r"^MIlestone-3|^Milestone-3"),
        ("M4 TRR", r"^Milestone-4"),
        ("M5 FKP", r"^Milestone-5"),
]


def main(paths):
    snaps = sorted((m["Exported on"], os.path.basename(p), rows) for p in paths for m, rows in [read(p)])
    table = []
    for exported, _, rows in snaps:
        cells = []
        for _, pat in MILESTONES:
            hit = [r for r in rows if re.search(pat, str(r["Name"]).strip())]
            cells.append(hit[-1]["Finish"].date() if hit else None)
        table.append((exported.date(), cells))
    print("| Export | " + " | ".join(c for c, _ in MILESTONES) + " |")
    print("|---|" + "---|" * len(MILESTONES))
    for d, cells in table:
        print(f"| {d} | " + " | ".join(str(c) if c else "–" for c in cells) + " |")
    slips = []
    for i in range(len(MILESTONES)):
        col = [cells[i] for _, cells in table if cells[i]]
        slips.append(f"+{(col[-1] - col[0]).days / 7:.0f} wk" if len(col) > 1 else "–")
    print("| **Slip** | " + " | ".join(slips) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
