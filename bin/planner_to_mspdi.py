"""Convert a Microsoft Planner / Project for the web Excel export into MS Project XML (MSPDI).

ProjectLibre opens and saves MSPDI, and it is plain text, so the schedule can live in Git
with readable diffs.

    python bin/planner_to_mspdi.py <export.xlsx> <out.xml>

Every leaf task gets "must start on" its exported start: the file is a read-only snapshot
of Planner, whose dates do not always follow its own dependencies. Calendar: Mon-Fri 09:00-17:00.
"""
import re
import sys
from datetime import datetime
from xml.sax.saxutils import escape

import openpyxl

MIN_PER_DAY = 480
LINK_TYPE = {"FF": 0, "FS": 1, "SF": 2, "SS": 3}
PRIORITY = {"Urgent": 900, "Important": 700, "Medium": 500, "Low": 300}
TEXT1 = 188743731  # MSPDI FieldID of Text1, which holds the Planner bucket


def iso(d: datetime) -> str:
    return d.strftime("%Y-%m-%dT%H:%M:%S")


def days_to_min(text) -> int:
    m = re.match(r"([\d.]+)\s*day", str(text or "0"))
    return round(float(m.group(1)) * MIN_PER_DAY) if m else 0


def hours(text) -> float:
    m = re.match(r"([\d.]+)", str(text or "0"))
    return float(m.group(1)) if m else 0.0


def parse_links(text):
    """'17FS, 16SS+20d, 51FS-7d' -> [(17, 'FS', lag_days)]"""
    out = []
    for part in str(text or "").split(","):
        m = re.match(r"\s*(\d+)(FS|SS|FF|SF)?([+-][\d.]+)?d?\s*$", part)
        if m:
            out.append((int(m.group(1)), m.group(2) or "FS", float(m.group(3) or 0)))
    return out


def read(path):
    ws = openpyxl.load_workbook(path, data_only=True).active
    meta = {ws.cell(r, 1).value: ws.cell(r, 2).value for r in range(1, 8)}
    head = [c.value for c in ws[9]]
    rows = []
    for r in ws.iter_rows(min_row=10, values_only=True):
        if r[0] is None:
            continue
        rows.append(dict(zip(head, r)))
    return meta, rows


def build(meta, rows):
    outlines = [str(r["Outline number"]) for r in rows]
    resources = sorted({n.strip() for r in rows for n in str(r["Assigned to"] or "").split(",") if n.strip()})
    res_uid = {n: i + 1 for i, n in enumerate(resources)}
    start = min(r["Start"] for r in rows)
    finish = max(r["Finish"] for r in rows)

    x = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<Project xmlns="http://schemas.microsoft.com/project">',
         f"<Name>{escape(str(meta.get('Project name', '')))}</Name>",
         f"<Title>{escape(str(meta.get('Project name', '')))}</Title>",
         f"<Manager>{escape(str(meta.get('Plan owner', '') or ''))}</Manager>",
         f"<StartDate>{iso(start)}</StartDate><FinishDate>{iso(finish)}</FinishDate>",
         "<ScheduleFromStart>1</ScheduleFromStart><CalendarUID>1</CalendarUID>",
         "<DefaultStartTime>09:00:00</DefaultStartTime><DefaultFinishTime>17:00:00</DefaultFinishTime>",
         f"<MinutesPerDay>{MIN_PER_DAY}</MinutesPerDay><MinutesPerWeek>{MIN_PER_DAY * 5}</MinutesPerWeek>",
         "<DaysPerMonth>20</DaysPerMonth><DurationFormat>7</DurationFormat>",
         f"<ExtendedAttributes><ExtendedAttribute><FieldID>{TEXT1}</FieldID><FieldName>Text1</FieldName>"
         "<Alias>Bucket</Alias></ExtendedAttribute></ExtendedAttributes>",
         "<Calendars><Calendar><UID>1</UID><Name>Standard 09-17</Name><IsBaseCalendar>1</IsBaseCalendar><WeekDays>"]
    for day in range(1, 8):
        if day in (1, 7):
            x.append(f"<WeekDay><DayType>{day}</DayType><DayWorking>0</DayWorking></WeekDay>")
        else:
            x.append(f"<WeekDay><DayType>{day}</DayType><DayWorking>1</DayWorking><WorkingTimes><WorkingTime>"
                     "<FromTime>09:00:00</FromTime><ToTime>17:00:00</ToTime></WorkingTime></WorkingTimes></WeekDay>")
    x.append("</WeekDays></Calendar></Calendars><Tasks>")

    for i, r in enumerate(rows):
        uid, ol = int(r["Task number"]), outlines[i]
        summary = i + 1 < len(rows) and outlines[i + 1].startswith(ol + ".")
        dur = days_to_min(r["Duration"])
        milestone = str(r.get("Milestone")) == "Yes" or dur == 0
        notes = "\n".join(str(r[k]).replace(";", "\n") for k in ("Notes", "Checklist Items") if r.get(k))
        if r.get("Assigned to"):
            notes = f"Assigned to: {r['Assigned to']}" + (f"\n{notes}" if notes else "")
        x.append("<Task>"
                 f"<UID>{uid}</UID><ID>{uid}</ID><Name>{escape(str(r['Name']).strip())}</Name>"
                 f"<OutlineNumber>{ol}</OutlineNumber><OutlineLevel>{ol.count('.') + 1}</OutlineLevel>"
                 f"<Start>{iso(r['Start'])}</Start><Finish>{iso(r['Finish'])}</Finish>"
                 f"<Duration>PT{dur // 60}H{dur % 60}M0S</Duration><DurationFormat>7</DurationFormat>"
                 f"<Milestone>{int(milestone)}</Milestone><Summary>{int(summary)}</Summary>"
                 f"<Priority>{PRIORITY.get(r.get('Priority'), 500)}</Priority>"
                 f"<PercentComplete>{round(float(r['% complete'] or 0) * 100)}</PercentComplete>")
        if not summary:
            x.append(f"<ConstraintType>2</ConstraintType><ConstraintDate>{iso(r['Start'])}</ConstraintDate>")
        if notes:
            x.append(f"<Notes>{escape(notes)}</Notes>")
        for pred, kind, lag in parse_links(r["Depends on"]):
            x.append(f"<PredecessorLink><PredecessorUID>{pred}</PredecessorUID><Type>{LINK_TYPE[kind]}</Type>"
                     f"<LinkLag>{round(lag * MIN_PER_DAY * 10)}</LinkLag><LagFormat>7</LagFormat></PredecessorLink>")
        if r.get("Bucket"):
            x.append(f"<ExtendedAttribute><FieldID>{TEXT1}</FieldID><Value>{escape(str(r['Bucket']))}</Value></ExtendedAttribute>")
        x.append("</Task>")
    x.append("</Tasks><Resources>")
    for n, u in res_uid.items():
        x.append(f"<Resource><UID>{u}</UID><ID>{u}</ID><Name>{escape(n)}</Name><Type>1</Type></Resource>")
    x.append("</Resources><Assignments>")
    a = 1
    for i, r in enumerate(rows):
        if i + 1 < len(rows) and outlines[i + 1].startswith(outlines[i] + "."):
            continue
        names = [n.strip() for n in str(r["Assigned to"] or "").split(",") if n.strip()]
        for n in names:
            work = hours(r.get("Effort")) / len(names)
            x.append(f"<Assignment><UID>{a}</UID><TaskUID>{int(r['Task number'])}</TaskUID>"
                     f"<ResourceUID>{res_uid[n]}</ResourceUID><Units>1</Units>"
                     + (f"<Work>PT{round(work)}H0M0S</Work>" if work else "") + "</Assignment>")
            a += 1
    x.append("</Assignments></Project>")
    return "\n".join(x) + "\n"


if __name__ == "__main__":
    meta, rows = read(sys.argv[1])
    open(sys.argv[2], "w", encoding="utf-8").write(build(meta, rows))
    print(f"{len(rows)} tasks -> {sys.argv[2]}")
