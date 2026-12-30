"""One-way sync Zotero -> vault. Zotero is the single source of truth for literature.

For every Zotero item: create or update `08-Sources/Zotero/<Author> <Year> - <Short title>.md`.
The script owns the frontmatter and the `## Reference` section (IEEE style).
Everything below `## Cited values` belongs to the vault and is never overwritten.
Also writes `08-Sources/Zotero/Zotero index.md`, grouped by collection.

Run from anywhere:  python bin/zotero_sync.py
Reads a copy of zotero.sqlite, so it works while Zotero is open.
"""
import glob, io, os, re, shutil, sqlite3, tempfile, datetime

VAULT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZDIR = os.path.join(os.path.expanduser("~"), "Zotero")
SRC = os.path.join(VAULT, "08-Sources", "Zotero")  # hand-written cards live in 08-Sources/Internal/
TODAY = datetime.date.today().isoformat()
MONTHS = ["Jan.", "Feb.", "Mar.", "Apr.", "May", "Jun.", "Jul.", "Aug.", "Sep.", "Oct.", "Nov.", "Dec."]
ORD = {"1": "1st", "2": "2nd", "3": "3rd"}


def load():
    tmp = tempfile.mkdtemp()
    for f in os.listdir(ZDIR):
        if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
            shutil.copy2(os.path.join(ZDIR, f), tmp)
    con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
    items = []
    q = ("select i.itemID, i.key, t.typeName, i.dateModified from items i join itemTypes t using(itemTypeID) "
         "where t.typeName not in ('attachment','note','annotation') and i.itemID not in (select itemID from deletedItems)")
    for iid, key, typ, mod in con.execute(q):
        f = dict(con.execute("select f.fieldName, v.value from itemData d join itemDataValues v using(valueID) "
                             "join fields f using(fieldID) where d.itemID=?", (iid,)))
        cr = con.execute("select c.lastName, c.firstName, ct.creatorType from itemCreators ic join creators c using(creatorID) "
                         "join creatorTypes ct using(creatorTypeID) where ic.itemID=? order by ic.orderIndex", (iid,)).fetchall()
        att = con.execute("select i.key, ia.path from itemAttachments ia join items i on i.itemID=ia.itemID "
                          "where ia.parentItemID=? and i.itemID not in (select itemID from deletedItems)", (iid,)).fetchall()
        col = [r[0] for r in con.execute("select c.collectionName from collectionItems ci join collections c using(collectionID) "
                                         "where ci.itemID=?", (iid,))]
        items.append(dict(key=key, type=typ, f=f, cr=cr, att=att, col=col, mod=mod))
    con.close(); shutil.rmtree(tmp, ignore_errors=True)
    return items


def initials(first):
    parts = re.split(r"([\s-])", first.strip())
    out = ""
    for p in parts:
        if p in (" ", ""): out += " " if p == " " and out and not out.endswith(" ") else ""
        elif p == "-": out = out.rstrip() + "-"
        else: out += (p[0] + "." if not p.endswith(".") or len(p) > 2 else p)
    return out.strip()


def name(last, first):
    return f"{initials(first)} {last}".strip() if first else last


def names(lst):
    n = [name(l, f) for l, f in lst]
    if len(n) > 6: return n[0] + " et al."
    if len(n) <= 2: return " and ".join(n)
    return ", ".join(n[:-1]) + ", and " + n[-1]


def year_month(d):
    d = (d or "").split(" ")[0]
    m = re.match(r"(\d{4})-(\d{2})", d)
    if not m: return None, None
    y, mo = m.group(1), int(m.group(2))
    return y, (MONTHS[mo - 1] if 1 <= mo <= 12 else None)


def edition(e):
    if not e: return ""
    m = re.match(r"(\d+)", e)
    if m:
        n = m.group(1); return f"{ORD.get(n, n + 'th')} ed."
    words = {"second": "2nd", "third": "3rd", "fourth": "4th", "fifth": "5th"}
    for w, v in words.items():
        if w in e.lower(): return f"{v} ed."
    return e


def pages(p):
    if not p: return ""
    p = p.replace("-", "–")
    return f"pp. {p}" if "–" in p else f"Art. no. {p}"


def ieee(it):
    f, typ = it["f"], it["type"]
    auth = [(l, fi) for l, fi, ct in it["cr"] if ct in ("author", "presenter")]
    eds = [(l, fi) for l, fi, ct in it["cr"] if ct == "editor"]
    y, mo = year_month(f.get("date"))
    yr = y or "n.d."
    title = f.get("title", "Untitled")
    doi = f", doi: {f['DOI']}." if f.get("DOI") else "."
    pub = ": ".join(x for x in [f.get("place"), f.get("publisher")] if x)
    if typ == "book":
        who = names(auth) if auth else names(eds) + (", Eds." if len(eds) > 1 else ", Ed.")
        ed = edition(f.get("edition"))
        series = f" ({f['series']}{' ' + f['seriesNumber'] if f.get('seriesNumber') else ''})" if f.get("series") else ""
        s = f"{who}, *{title}*{', ' + ed if ed else ''}{series}".rstrip(".") + f". {pub + ', ' if pub else ''}{yr}"
        return s + doi
    if typ == "bookSection":
        s = f"{names(auth)}, \"{title},\" in *{f.get('bookTitle', '')}*"
        if eds: s += f", {names(eds)}, {'Eds.' if len(eds) > 1 else 'Ed.'}"
        s += f". {pub}, {yr}" if pub else f", {yr}"
        if f.get("pages"): s += f", {pages(f['pages'])}"
        return s + doi
    if typ == "journalArticle" and f.get("publicationTitle"):
        parts = [f"{names(auth)}, \"{title},\" *{f['publicationTitle']}*"]
        if f.get("volume"): parts.append(f"vol. {f['volume']}")
        if f.get("issue"): parts.append(f"no. {f['issue']}")
        if f.get("pages"): parts.append(pages(f["pages"]))
        parts.append(f"{mo + ' ' if mo else ''}{yr}")
        return ", ".join(parts) + doi
    if typ == "report":
        parts = [f"{names(auth)}, \"{title},\" {f.get('institution', '')}".rstrip(", ")]
        if f.get("place"): parts.append(f["place"])
        rep = " ".join(x for x in [f.get("reportType"), f.get("reportNumber")] if x)
        if rep: parts.append(rep)
        parts.append(f"{mo + ' ' if mo else ''}{yr}")
        return ", ".join(parts) + doi
    if typ == "conferencePaper" and f.get("proceedingsTitle"):
        parts = [f"{names(auth)}, \"{title},\" in *{f['proceedingsTitle']}*"]
        if f.get("place"): parts.append(f["place"])
        parts.append(f"{mo + ' ' if mo else ''}{yr}")
        if f.get("pages"): parts.append(pages(f["pages"]))
        return ", ".join(parts) + doi
    if typ == "standard":  # IEEE: Title, Standard number, Organization, Place, Date.
        parts = [f"*{title}*"]
        if f.get("number"): parts.append(f["number"])
        org = f.get("organization") or f.get("publisher")
        if org: parts.append(org)
        if f.get("place"): parts.append(f["place"])
        parts.append(f"{mo + ' ' if mo else ''}{yr}")
        return ", ".join(parts) + doi
    # papers/reports without journal metadata in Zotero
    who = names(auth) if auth else "Unknown author"
    return f"{who}, \"{title},\" {yr}" + ("" if yr.endswith(".") else ".") + " (Publication details not in Zotero.)"


def card_name(it):
    f = it["f"]
    people = [l for l, fi, ct in it["cr"] if ct == "author"] or [l for l, fi, ct in it["cr"]]
    who = (people[0] if people else f.get("organization") or "Unknown").split(",")[0]
    y, _ = year_month(f.get("date"))
    short = f.get("shortTitle") or f.get("title", "Untitled")
    short = re.split(r"[:?]|\.(?=\s+[A-Z]|$)", short)[0].strip()  # "No. 222" and "e.g. x" stay whole
    raw = f"{who} {y or 'n.d.'} - {short}"
    return re.sub(r'[\\/:*?"<>|#^\[\]]', "", raw)[:110].strip()


def pdf_path(it):
    for akey, p in it["att"]:
        if p and p.startswith("storage:"):
            return os.path.join(ZDIR, "storage", akey, p[len("storage:"):])
    return None


def frontmatter(it, dupes, aliases=()):
    f = it["f"]
    lines = ["---", "type: source", f"title: \"{f.get('title', '').replace(chr(34), chr(39))}\""]
    if aliases: lines.append("aliases: [" + ", ".join(f'"{a}"' for a in aliases) + "]")
    lines += [f"revision: \"{f.get('edition') or f.get('date', '').split(' ')[-1] or 'unknown'}\"",
             f"location: \"zotero://select/library/items/{it['key']}\"",
             f"zotero_key: {it['key']}"]
    if dupes: lines.append(f"zotero_duplicates: [{', '.join(dupes)}]")
    pdf = pdf_path(it)
    if pdf: lines.append("pdf: '" + pdf.replace("'", "''") + "'")  # single quotes: Windows backslashes stay literal
    if f.get("DOI"): lines.append(f"doi: \"{f['DOI']}\"")
    if f.get("ISBN"): lines.append(f"isbn: \"{f['ISBN'].split(' ')[0]}\"")
    tags = ["zotero"] + [re.sub(r"\W+", "-", c.lower()).strip("-") for c in it["col"]]
    lines += [f"tags: [{', '.join(tags)}]", f"updated: {TODAY}", "---", ""]
    return "\n".join(lines)


def main():
    items = load()
    # merge duplicates (same title + creators)
    groups = {}
    for it in items:
        sig = (it["f"].get("title", "").lower(), tuple((l or "").lower() for l, fi, ct in it["cr"]))
        groups.setdefault(sig, []).append(it)
    existing = {}
    for p in glob.glob(os.path.join(VAULT, "08-Sources", "**", "*.md"), recursive=True):  # find cards wherever they sit
        m = re.search(r"^zotero_key: (\w+)", io.open(p, encoding="utf-8").read(), re.M)
        if m: existing[m.group(1)] = p
    made, updated, index = 0, 0, {}
    for grp in groups.values():
        grp.sort(key=lambda x: (not x["col"], x["key"]))
        it, dupes = grp[0], [g["key"] for g in grp[1:]]
        ref = ieee(it)
        path = existing.get(it["key"]) or next((existing[d] for d in dupes if d in existing), None)
        aliases = []
        if path:  # rename the card when its derived name changed; the old name stays an alias so links keep working
            txt = io.open(path, encoding="utf-8").read()
            m = re.search(r"^aliases: \[(.*)\]$", txt, re.M)
            if m: aliases = [q or u.strip() for q, u in re.findall(r'"([^"]*)"|([^,"]+)', m.group(1)) if (q or u.strip())]  # quoted names may hold commas
            else:  # block list, as Obsidian writes it after a property edit
                m = re.search(r"^aliases:\s*\n((?:\s+- .*\n)+)", txt, re.M)
                if m: aliases = [a.strip()[2:].strip().strip('"\'') for a in m.group(1).splitlines() if a.strip()]
            want = os.path.join(SRC, card_name(it) + ".md")
            old = os.path.splitext(os.path.basename(path))[0]
            if os.path.normcase(want) != os.path.normcase(path) and not os.path.exists(want):
                os.rename(path, want); path = want
                if old not in aliases: aliases.append(old)
        head = frontmatter(it, dupes, aliases) + f"## Reference\n{ref}\n"
        if dupes: head += f"\nDuplicate in Zotero: {', '.join(dupes)} (same title and authors). Merge them in Zotero.\n"
        if path:
            body = io.open(path, encoding="utf-8").read()
            tail = body[body.index("## Cited values"):] if "## Cited values" in body else "## Cited values\n| Value | Where (page/section) | Used by |\n|---|---|---|\n"
            new = head + "\n" + tail
            if new != body:
                io.open(path, "w", encoding="utf-8", newline="\n").write(new); updated += 1
        else:
            path = os.path.join(SRC, card_name(it) + ".md")
            if os.path.exists(path):  # name taken by another item's card (e.g. another version of the same document): never overwrite it
                path = os.path.join(SRC, f"{card_name(it)} ({(it['f'].get('date') or '')[:10] or it['key']}).md")
                if os.path.exists(path): path = os.path.join(SRC, f"{card_name(it)} ({it['key']}).md")
            io.open(path, "w", encoding="utf-8", newline="\n").write(
                head + "\n## Cited values\n| Value | Where (page/section) | Used by |\n|---|---|---|\n"); made += 1
        for c in (it["col"] or ["Unfiled"]):
            index.setdefault(c, []).append((os.path.splitext(os.path.basename(path))[0], ref))
    out = [f"# Zotero index", "", f"_Generated {TODAY} by `bin/zotero_sync.py` from `{ZDIR}`. Zotero is the source of truth; do not edit by hand._", "",
           f"{len(groups)} items. Open a card for the PDF link and cited values.", ""]
    for c in sorted(index, key=lambda x: (x == "Unfiled", x)):
        out.append(f"## {c}")
        for n, r in sorted(index[c]):
            out.append(f"- [[{n}]]: {r}")
        out.append("")
    io.open(os.path.join(SRC, "Zotero index.md"), "w", encoding="utf-8", newline="\n").write("\n".join(out))
    print(f"{len(groups)} items: {made} cards created, {updated} updated; index written")


if __name__ == "__main__":
    main()
