"""Colour the Obsidian graph by type and recency.

Each type has a hue; the hue is brightest for items updated today and fades to just above the
background after 30 days (older or undated: the dimmest step). Types are listed in priority order
(the first matching group wins); everything else fades from white to dark grey. The current file
is purple (CSS snippet `.obsidian/snippets/graph-current-file.css`).

Run from the vault root:  python bin/graph_recency.py   (daily, because ages are relative to today)
Rewrites `colorGroups` in .obsidian/graph.json; other graph settings are kept.
Close the graph view first, or Obsidian may overwrite the file with its in-memory copy.
"""
import datetime, json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(ROOT, ".obsidian", "graph.json")
DAYS = 30
BG = 30        # dark theme background grey level (about #1e1e1e)
OLD = 70       # grey level at DAYS for white, just above the background
GAMMA = 2.0    # >1: brightness drops fast at first, so only the freshest items stand out
F0 = (OLD - BG) / (255 - BG)  # fraction of the way from background to the bright colour at DAYS

# (name, query without date, bright colour, how a date matches)
TYPES = [
    ("main-complete", 'path:"01-Quests/Complete" file:"Main Quest"', 0x4CD964, "prop"),
    ("side-complete", 'path:"01-Quests/Complete" file:"Side Quest"', 0xC8F7C5, "prop"),
    ("dropped", '(path:"01-Quests/Dropped" OR path:"01-Quests/Failed")', 0xBDBDBD, "prop"),
    ("main", 'path:"01-Quests" file:"Main Quest"', 0x3D9BFF, "prop"),   # blue: live quests
    ("side", 'path:"01-Quests" file:"Side Quest"', 0xA6D8FF, "prop"),
    ("log", 'path:"00-Log"', 0x8C8C8C, "log"),
]
OTHER = 0xFFFFFF


def fade(rgb, age):
    t = min(age, DAYS) / DAYS
    f = F0 + (1 - F0) * (1 - t) ** GAMMA
    parts = [round(BG + (((rgb >> s) & 255) - BG) * f) for s in (16, 8, 0)]
    return (parts[0] << 16) | (parts[1] << 8) | parts[2]


def group(query, rgb):
    return {"query": query, "color": {"a": 1, "rgb": rgb}}


def dated(base, how, d):
    if how == "log":
        return f'{base} file:"{d}-log"'
    return f"{base} [updated:{d}]"


def main():
    today = datetime.date.today()
    days = [(a, (today - datetime.timedelta(days=a)).isoformat()) for a in range(DAYS + 1)]
    groups = []
    for _, base, rgb, how in TYPES:
        groups += [group(dated(base, how, d), fade(rgb, a)) for a, d in days]
        groups.append(group(base, fade(rgb, DAYS)))  # older or undated
    groups += [  # everything else
        group(f'[updated:{d}] OR (path:"02-Meetings" [date:{d}])', fade(OTHER, a)) for a, d in days
    ]
    cfg = json.load(open(PATH, encoding="utf-8"))
    cfg["colorGroups"] = groups
    json.dump(cfg, open(PATH, "w", encoding="utf-8"), indent=2)
    print(f"graph.json: {len(groups)} colour groups for {today}")


main()
