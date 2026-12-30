"""Activity logbook for the vault: what {NAME} worked on, per day, category and project. No AI.

Writes `00-Log/00 Activity.md`, a generated view (never edit it by hand):
- at the top, side by side: GitHub-style grids of log lines and of git lines changed per day
- month calendars (click a day to open its log): per day the log lines, a bar of work categories and the main project;
  hover a day for categories, projects > quests (subtasks), entries created, todos closed, commits
- per month: share of work per category, and lines per project > quest
- per week: log lines, commits, entries created, todos closed, top work

Every log line is one unit of work. Its CATEGORY comes from fixed rules: each category scores
3 per keyword in {NAME}'s own words (before `→`), 1 per keyword in what was filed (after `→`) and
in the titles of linked entries, and 2 per linked entry whose folder signals it (PATH_SIGNALS).
Highest score wins, ties go to the earlier category, no score is "Other". Its PROJECT comes from
the linked entries: a quest page itself, or the `project:` of a linked entry, shown as
"story arc > quest". Lines linking a `#personal` entry are left out entirely.
Tune the keyword lists, then check a day:  python bin/activity.py --explain 2026-12-09

Run:  python bin/activity.py
"""
import datetime as dt, html, os, re, subprocess, sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "00-Log", "00 Activity.md")
VAULT = os.path.basename(ROOT)   # Obsidian vault name = folder name, for obsidian:// links
TYPE_DIRS = ["01-Quests", "02-Meetings", "03-Issues", "04-Tests", "05-Todos", "06-Notes",
             "07-Systems", "08-Sources", "09-Companies", "11-Requirements", "12-Orders", "13-Scripts"]
LOG_LINE = re.compile(r"^- (\d{1,2}:\d{2})\b(.*)")
FM = re.compile(r"^---\n(.*?)\n---", re.S)
LINK = re.compile(r"\[\[([^\]|#]+)")
QUEST_PREFIX = re.compile(r"^(Story Arc|Main Quest|Side Quest) - ")
NO_PROJECT = "(no project)"

# Colours: dark theme. Categorical palette in fixed order (dataviz reference palette, dark column).
CATEGORIES = [
    ("Testing", "#338ced", r"\btest|\bTST-|soak|leak|\brig\b|bench|measur|caliper|micrometer|"
                           r"pressuri[sz]|thermal|vacuum|result|calibrat|\bcycles?\b"),
    ("Assembly & hardware", "#e76624", r"assembl|print|glue|helicoil|insert|bolt|torque|mount|"
                                       r"machin|\bcut\b|weld|potting|install|wir(e|ing)\b|harness|"
                                       r"workshop|beam|frame|fitted|press.?fit|sauna|bearing"),
    ("Analysis", "#00a888", r"calculat|toleranc|stack.?up|force|stress|sizing|margin|\bFEA\b|"
                            r"\bCFD\b|simulat|load case|deviation|shrink|analys|budget|\bkv\b|"
                            r"pressure balanc|root cause"),
    ("Design & CAD", "#d28e05", r"\bCAD\b|3DX|3DEXPERIENCE|CATIA|drawing|model\b|wireframe|"
                                r"sketch|design|layout|concept|revision|\bprd-|cross.?section|"
                                r"title block|poppet|bellows|housing"),
    ("Coding & tooling", "#e24d8b", r"script|python|\bcode|plugin|claude|agent|skill|obsidian|"
                                    r"\bgit\b|\brepo\b|vault|\bMCP\b|\bLLM\b|whisper|kokoro|"
                                    r"automat|calc block|graph|java|\bapp\b|zotero|api"),
    ("Meetings & people", "#0aac23", r"meeting|\bcall\b|email|\bmail\b|message|told|discuss|"
                                     r"interview|\bMoM\b|agreed|approv|said|follow up with|"
                                     r"talk|review with"),
    ("Orders & suppliers", "#9887ef", r"\border|odoo|\bP0\d|quote|supplier|vendor|bought|"
                                      r"\bbuy\b|deliver|invoice|price|shipping|catalog"),
    ("Planning & docs", "#eb6263", r"requirement|\bREQ-|\bspec\b|document|report|lore|\bNCR\b|"
                                   r"schedule|timeline|\bplan\b|planner|gantt|handover|"
                                   r"status update|\bdone\b|dropped|decided|brief"),
]
OTHER = ("Other", "#8c8c8c")
# Linked entry folder (longest matching prefix) or note kind -> category it signals
PATH_SIGNALS = {"04-Tests": "Testing", "07-Systems/05_Testbenches": "Testing",
                "07-Systems/07_Test_Hardware": "Testing", "02-Meetings": "Meetings & people",
                "12-Orders": "Orders & suppliers", "11-Requirements": "Planning & docs",
                "13-Scripts": "Coding & tooling", "07-Systems/04_Software": "Coding & tooling",
                "98-Agents": "Coding & tooling", "kind:calculation": "Analysis",
                "kind:conversation": "Meetings & people", "kind:how-to": "Coding & tooling",
                "kind:decision": "Design & CAD"}
RX = [(n, re.compile(rx, re.I)) for n, _, rx in CATEGORIES]
NAMES = [n for n, _, _ in CATEGORIES] + [OTHER[0]]
COLOUR = {n: c for n, c, _ in CATEGORIES} | {OTHER[0]: OTHER[1]}
INK, DIM, CELL_BG, LINE = "#d0d0d0", "#8a8a8a", "#262626", "#3a3a3a"
EMPTY, RAMP = "#2b2b2b", ["#0f4a96", "#1b64be", "#338ced", "#84b9f3"]   # sequential blue


def frontmatter(path):
    try:
        with open(path, encoding="utf-8") as f:
            m = FM.match(f.read(4000).replace("\r\n", "\n"))
    except OSError:
        return {}
    out = {}
    for line in (m.group(1).split("\n") if m else []):
        k, _, v = line.partition(":")
        if v and not k.startswith(" "):
            out[k.strip()] = v.split(" #")[0].strip().strip("'\"")
    return out


def date_of(s):
    try:
        return dt.date.fromisoformat(s[:10])
    except (ValueError, TypeError):
        return None


def link_target(v):
    m = LINK.search(v or "")
    return m.group(1).strip() if m else None


def short(name):
    return QUEST_PREFIX.sub("", name or "")


def collect():
    entries, created, closed = {}, defaultdict(list), Counter()
    for top in TYPE_DIRS + ["98-Agents"]:
        for dirpath, _, files in os.walk(os.path.join(ROOT, top)):
            for fn in files:
                if not fn.endswith(".md") or fn.startswith("00 "):
                    continue
                path = os.path.join(dirpath, fn)
                rel = os.path.relpath(path, ROOT).replace("\\", "/")
                fm = frontmatter(path)
                e = {"rel": rel, "kind": fm.get("kind", ""), "title": fm.get("title", ""),
                     "personal": "personal" in fm.get("tags", "") or fm.get("kind") == "personal",
                     "project": link_target(fm.get("project")), "arc": link_target(fm.get("arc")),
                     "quest": fm.get("quest", "")}
                entries[fn[:-3]] = e
                for a in re.findall(r"[A-Z]+-\d{4}", fm.get("aliases", "")):
                    entries.setdefault(a, e)
                d = date_of(fm.get("created", ""))
                if d:
                    m = re.match(r"(TODO|ISS|TST|NOTE|REQ|QST)-", fm.get("id", "") or fn)
                    created[d].append(m.group(1) if m else {"01-Quests": "quest", "02-Meetings": "meeting",
                                      "12-Orders": "order"}.get(top, top[3:].lower().rstrip("s")))
                if rel.startswith(("05-Todos/Done/", "05-Todos/Dropped/")) and date_of(fm.get("updated", "")):
                    closed[date_of(fm["updated"])] += 1
    lines = defaultdict(list)   # date -> [(time, text)]
    for dirpath, _, files in os.walk(os.path.join(ROOT, "00-Log")):
        for fn in files:
            d = date_of(fn)
            if d and fn.endswith("-log.md"):
                with open(os.path.join(dirpath, fn), encoding="utf-8") as f:
                    lines[d] += [(m.group(1).zfill(5), m.group(2).strip()) for m in map(LOG_LINE.match, f) if m]
    commits, changed = Counter(), Counter()
    out = subprocess.run(["git", "-C", ROOT, "log", "--date=short", "--pretty=@%ad", "--numstat"],
                         capture_output=True, text=True, encoding="utf-8").stdout
    day = None
    for line in out.splitlines():
        if line.startswith("@"):
            day = date_of(line[1:])
            commits[day] += 1
        elif line.strip() and day:
            a, b, *_ = line.split("\t")
            if a.isdigit() and b.isdigit():
                changed[day] += int(a) + int(b)
    return entries, lines, created, closed, commits, changed


def project_of(e, entries):
    """'Arc > quest' for an entry, from the entry itself if it is a quest, else its project."""
    if e["rel"].startswith("01-Quests") or e["quest"]:
        q = e
        name = os.path.basename(e["rel"])[:-3]
    elif e["project"] and e["project"] in entries:
        name, q = e["project"], entries[e["project"]]
    elif e["project"]:
        return short(e["project"])
    else:
        return None
    arc = q["arc"]
    return short(name) if not arc or arc == name else f"{short(arc)} > {short(name)}"


def classify(text, entries):
    """(category, [projects]) of one log line, or None if it is personal."""
    said, _, filed = text.partition("→")
    links = [entries[t.strip()] for t in LINK.findall(text) if t.strip() in entries]
    if "#personal" in text or any(e["personal"] for e in links):
        return None
    extra = filed + " " + " ".join(e["title"] for e in links)
    score = Counter()
    for name, rx in RX:
        score[name] += 3 * len(rx.findall(said)) + len(rx.findall(extra))
    for e in links:
        hits = [k for k in PATH_SIGNALS if e["rel"].startswith(k)] + (["kind:" + e["kind"]] if "kind:" + e["kind"] in PATH_SIGNALS else [])
        if hits:
            score[PATH_SIGNALS[max(hits, key=len)]] += 2
    best = max(NAMES[:-1], key=lambda n: score[n])
    projects = sorted({p for p in (project_of(e, entries) for e in links) if p}) or [NO_PROJECT]
    return (best if score[best] else OTHER[0]), projects


def esc(s):
    return html.escape(str(s), quote=True)


def pct(c, n):
    t = sum(c.values())
    return f"{c[n] / t:.0%}" if t else "–"


def day_tip(d, info):
    lines, cats, projs, pcats, created, closed, commits, changed = info
    if not lines:
        return f"{d:%a %Y-%m-%d}: nothing logged" + (f"; {commits} commits" if commits else "")
    times = sorted(t for t, _ in lines)
    out = [f"{d:%a %Y-%m-%d}: {len(lines)} log lines, {times[0]}–{times[-1]}",
           "Work: " + ", ".join(f"{n} {pct(cats, n)}" for n, _ in cats.most_common()), "Projects:"]
    for p, k in projs.most_common(6):
        out.append(f"  {p}: {k} ({', '.join(f'{n} {v}' for n, v in pcats[p].most_common(2))})")
    made = ", ".join(f"{v} {k}" for k, v in Counter(created).most_common())
    out.append(f"Created: {made or 'none'}; todos closed: {closed}; commits: {commits}; lines changed: {changed}")
    return "\n".join(out)


def month_svg(year, month, days, today):
    cw, ch, hd = 104, 64, 18
    first = dt.date(year, month, 1)
    nxt = (first + dt.timedelta(days=32)).replace(day=1)
    rows = ((first.weekday() + (nxt - first).days) + 6) // 7
    p = [f'<svg width="{7 * cw + 2}" height="{hd + rows * ch + 2}" xmlns="http://www.w3.org/2000/svg" '
         f'font-family="sans-serif" font-size="10">']
    for i, n in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]):
        p.append(f'<text x="{i * cw + 6}" y="12" fill="{DIM}">{n}</text>')
    d = first
    while d < nxt:
        r, c = (first.weekday() + d.day - 1) // 7, d.weekday()
        x, y = c * cw + 1, hd + r * ch + 1
        info = days.get(d)
        border = RAMP[2] if d == today else LINE
        logged = bool(info and info[0])
        uri = f"obsidian://open?vault={VAULT}&amp;file=00-Log%2F{d:%Y-%m}%2F{d:%Y-%m-%d}-log"
        p.append((f'<a href="{uri}">' if logged else "") + f'<g><title>{esc(day_tip(d, info) if info else f"{d:%a %Y-%m-%d}: nothing logged")}</title>'
                 f'<rect x="{x}" y="{y}" width="{cw - 3}" height="{ch - 3}" rx="4" fill="{CELL_BG}" stroke="{border}"/>'
                 f'<text x="{x + 6}" y="{y + 14}" fill="{INK if c < 5 else DIM}" font-weight="bold">{d.day}</text>')
        if info and info[0]:
            lines, cats, projs = info[0], info[1], info[2]
            p.append(f'<text x="{x + cw - 9}" y="{y + 14}" fill="{DIM}" text-anchor="end">{len(lines)} lines</text>')
            tot, bx, bw = sum(cats.values()), x + 6, cw - 15
            for n in NAMES:
                if cats[n]:
                    w = max(1.0, cats[n] / tot * bw - 1.5)
                    p.append(f'<rect x="{bx:.1f}" y="{y + 22}" width="{w:.1f}" height="7" rx="1.5" fill="{COLOUR[n]}"/>')
                    bx += w + 1.5
            top = [k for k, _ in projs.most_common() if k != NO_PROJECT][:2] or [NO_PROJECT]
            for i, k in enumerate(top):
                label = k.split(" > ")[-1]
                label = label if len(label) <= 17 else label[:16] + "…"
                p.append(f'<text x="{x + 6}" y="{y + 42 + i * 12}" fill="{INK if i == 0 else DIM}" font-size="9">{esc(label)}</text>')
        p.append("</g></a>" if logged else "</g>")
        d += dt.timedelta(days=1)
    p.append("</svg>")
    return "".join(p)


def legend_svg():
    p = [f'<svg width="570" height="34" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="10">']
    for i, n in enumerate(NAMES):
        x, y = (i % 5) * 114, (i // 5) * 17
        p.append(f'<rect x="{x}" y="{y + 3}" width="10" height="10" rx="2" fill="{COLOUR[n]}"/>'
                 f'<text x="{x + 14}" y="{y + 12}" fill="{INK}">{n}</text>')
    p.append("</svg>")
    return "".join(p)


def year_grid(title, counter, start, end, tips):
    vals = sorted(v for v in counter.values() if v > 0)
    th = [vals[int(len(vals) * q)] for q in (0.25, 0.5, 0.75)] if vals else [1, 1, 1]
    cell, gap = 11, 3
    weeks = (end - start).days // 7 + 1
    w, h = max(260, 30 + weeks * (cell + gap)), 20 + 7 * (cell + gap) + 22
    p = [f'<svg width="{w}" height="{h}" xmlns="http://www.w3.org/2000/svg" font-family="sans-serif" font-size="9">']
    for r, lab in ((0, "Mon"), (2, "Wed"), (4, "Fri")):
        p.append(f'<text x="0" y="{20 + r * (cell + gap) + 9}" fill="{DIM}">{lab}</text>')
    d, last = start, None
    while d <= end:
        c, r = (d - start).days // 7, d.weekday()
        x, y = 30 + c * (cell + gap), 20 + r * (cell + gap)
        if d.month != last and r == 0:
            p.append(f'<text x="{x}" y="12" fill="{DIM}">{d:%b}</text>')
            last = d.month
        v = counter[d]
        fill = EMPTY if v <= 0 else RAMP[sum(v > t for t in th)]
        p.append(f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{fill}">'
                 f'<title>{esc(tips(d))}</title></rect>')
        d += dt.timedelta(days=1)
    ly = h - 16
    p.append(f'<text x="30" y="{ly + 9}" fill="{DIM}">{title}: less</text>')
    for i, col in enumerate([EMPTY] + RAMP):
        p.append(f'<rect x="{150 + i * (cell + gap)}" y="{ly}" width="{cell}" height="{cell}" rx="2" fill="{col}"/>')
    p.append(f'<text x="{150 + 5 * (cell + gap) + 2}" y="{ly + 9}" fill="{DIM}">more</text></svg>')
    return "".join(p)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    entries, lines, created, closed, commits, changed = collect()
    if len(sys.argv) > 2 and sys.argv[1] == "--explain":
        for t, text in sorted(lines[date_of(sys.argv[2])], reverse=True):
            r = classify(text, entries)
            print(f"{t}  {(r[0] if r else 'personal (left out)'):20} {'; '.join(r[1]) if r else '':40.40}  {text[:90]}")
        return
    today = dt.date.today()
    first = min(list(lines) + [today])
    start = first - dt.timedelta(days=first.weekday())

    days, mcat, mproj, mpcat, wcat = {}, defaultdict(Counter), defaultdict(Counter), defaultdict(lambda: defaultdict(Counter)), defaultdict(Counter)
    d = start
    while d <= today:
        res = [r for r in (classify(t, entries) for _, t in lines.get(d, [])) if r]
        cats, projs, pcats = Counter(), Counter(), defaultdict(Counter)
        for cat, ps in res:
            cats[cat] += 1
            for p in ps:
                projs[p] += 1
                pcats[p][cat] += 1
        kept = [l for l in lines.get(d, []) if classify(l[1], entries)]
        days[d] = (kept, cats, projs, pcats, created[d], closed[d], commits[d], changed[d])
        mk = f"{d:%Y-%m}"
        mcat[mk] += cats
        mproj[mk] += projs
        for p, c in pcats.items():
            mpcat[mk][p] += c
        wcat[d - dt.timedelta(days=d.weekday())] += cats
        d += dt.timedelta(days=1)

    log = Counter({d: len(v[0]) for d, v in days.items()})
    tip = lambda d: day_tip(d, days[d]) if d in days else f"{d}"
    md = ["---", "type: view", "generated: bin/activity.py", f"updated: {today}", "---", "",
          "Generated by `python bin/activity.py` from the log, entries and git, without AI: do not edit. "
          "Each log line = one unit of work. **Hover a day** for categories, projects > quests and counts. "
          "**Click a day** to open its log. Personal lines are left out. Rules: `bin/activity.py`.", "",
          "**Log lines per day** · **Git lines changed per day**", "",
          # one paragraph: the two small grids sit side by side
          year_grid("Log lines", log, start, today, tip) + " &nbsp; " +
          year_grid("Lines changed", changed, start, today, tip), "", legend_svg(), ""]
    months = sorted({k[:7] for k in mcat} | {f"{today:%Y-%m}"}, reverse=True)
    for mk in months:
        y, m = map(int, mk.split("-"))
        tot = sum(mcat[mk].values())
        md += [f"## {dt.date(y, m, 1):%B %Y}", "", month_svg(y, m, days, today), "",
               "| Work | " + " | ".join(NAMES) + " | Lines |", "| --- " * (len(NAMES) + 2) + "|",
               "| Share | " + " | ".join(pct(mcat[mk], n) if mcat[mk][n] else "–" for n in NAMES) + f" | {tot} |", "",
               "| Project > quest | Lines | Main work |", "| --- | --- | --- |"]
        for p, k in mproj[mk].most_common(12):
            main_work = ", ".join(f"{n} {v}" for n, v in mpcat[mk][p].most_common(3))
            md.append(f"| {p} | {k} | {main_work} |")
        md.append("")
    md += ["## Weeks", "", "| Week of | Log lines | Commits | Created | Todos closed | Top work |",
           "| --- | --- | --- | --- | --- | --- |"]
    wk = start + dt.timedelta(days=7 * ((today - start).days // 7))
    while wk >= start:
        ds = [wk + dt.timedelta(days=i) for i in range(7)]
        made = ", ".join(f"{v} {k}" for k, v in Counter(k for x in ds for k in created[x]).most_common()) or "–"
        top = ", ".join(f"{n} {pct(wcat[wk], n)}" for n, _ in wcat[wk].most_common(2)) or "–"
        md.append(f"| {wk} | {sum(log[x] for x in ds)} | {sum(commits[x] for x in ds)} | {made} | "
                  f"{sum(closed[x] for x in ds)} | {top} |")
        wk -= dt.timedelta(days=7)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")
    allc = sum(mcat.values(), Counter())
    print(f"wrote {os.path.relpath(OUT, ROOT)}: {len(lines)} log days; "
          + ", ".join(f"{n} {pct(allc, n)}" for n, _ in allc.most_common()))


if __name__ == "__main__":
    main()
