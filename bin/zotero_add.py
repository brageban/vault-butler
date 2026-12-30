"""Add a reference to Zotero (the source of truth), then sync the vault.

    python bin/zotero_add.py 10.1016/j.triboint.2022.107849     # by DOI
    python bin/zotero_add.py path/to/entry.bib                    # BibTeX or RIS file
    python bin/zotero_add.py path/to/paper.pdf                    # PDF: stored in Zotero, metadata retrieved by Zotero
    python bin/zotero_add.py --dry-run 10.1234/abcd               # show what would be sent
    python bin/zotero_add.py paper.pdf --meta item.json           # PDF + metadata in one step (no recognition)
    python bin/zotero_add.py paper.pdf --doi 10.1016/j.x.2005.1   # PDF + metadata from doi.org
    python bin/zotero_add.py doc.pdf --meta item.json --collection Conf   # into a named collection

--meta / --doi create a complete item (parent + PDF attachment) through the connector's saveItems:
the PDF is served once from a temporary 127.0.0.1 server and Zotero downloads it as the child
attachment. Use them when Zotero cannot recognise a PDF (standards, minutes, catalogues), so no
JavaScript has to be run in Zotero. item.json holds Zotero item fields, e.g.
    {"itemType": "report", "title": "...", "creators": [{"lastName": "ECSS Secretariat", "fieldMode": 1,
     "creatorType": "author"}], "date": "2015-05-01", "institution": "ESA", "reportNumber": "..."}

A PDF goes into Zotero's own storage (never the vault) as a standalone attachment; Zotero then
retrieves its metadata (DOI/title lookup) and makes it a child of a new parent item. The vault card
gets the metadata only, through zotero_sync.py.

Uses Zotero desktop's local connector (http://127.0.0.1:23119), so Zotero must be running.
The item lands in the library's currently selected collection. DOI metadata comes from doi.org.
"""
import json, time, uuid, os, subprocess, sys, urllib.request

CONNECTOR = "http://127.0.0.1:23119/connector"
HERE = os.path.dirname(os.path.abspath(__file__))


def fetch_bibtex(doi):
    req = urllib.request.Request(f"https://doi.org/{doi}", headers={"Accept": "application/x-bibtex; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read().decode("utf-8")


def add_pdf(path):
    """Upload a PDF to Zotero storage and wait for Zotero's metadata retrieval."""
    session = uuid.uuid4().hex
    meta = {"sessionID": session, "title": os.path.basename(path), "url": "file:///" + os.path.abspath(path).replace(os.sep, "/")}
    req = urllib.request.Request(f"{CONNECTOR}/saveStandaloneAttachment", data=open(path, "rb").read(), method="POST",
                                 headers={"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
    with urllib.request.urlopen(req, timeout=120) as r:
        body = r.read().decode("utf-8")
        print("Zotero:", r.status, body[:300])
    if not json.loads(body or "{}").get("canRecognize"):
        print("Zotero could not retrieve metadata: the PDF is stored as a standalone attachment; add metadata in Zotero.")
        return
    req = urllib.request.Request(f"{CONNECTOR}/getRecognizedItem", data=json.dumps({"sessionID": session}).encode(),
                                 method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:  # Zotero answers when recognition has finished
        out = r.read().decode("utf-8")
        print("Recognised:", out[:300] if out else "nothing (standalone attachment; add metadata in Zotero)")


def doi_item(doi):
    """Zotero item fields from doi.org CSL JSON."""
    req = urllib.request.Request(f"https://doi.org/{doi}", headers={"Accept": "application/vnd.citationstyles.csl+json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        c = json.loads(r.read().decode("utf-8"))
    types = {"article-journal": "journalArticle", "book": "book", "chapter": "bookSection", "paper-conference": "conferencePaper",
             "report": "report", "thesis": "thesis"}
    parts = (c.get("issued") or c.get("published-print") or {}).get("date-parts", [[None]])[0]
    item = {"itemType": types.get(c.get("type"), "journalArticle"),
            "title": c.get("title", ""), "DOI": c.get("DOI", doi),
            "creators": [{"firstName": a.get("given", ""), "lastName": a.get("family", a.get("literal", "")), "creatorType": "author"}
                         for a in c.get("author", [])],
            "date": "-".join(str(p) for p in parts if p), "url": c.get("URL", "")}
    for k_csl, k_z in [("container-title", "publicationTitle"), ("volume", "volume"), ("issue", "issue"), ("page", "pages"),
                       ("publisher", "publisher"), ("ISSN", "ISSN")]:
        v = c.get(k_csl)
        if v:
            item[k_z] = v[0] if isinstance(v, list) else str(v)
    if item["itemType"] != "journalArticle":
        item.pop("publicationTitle", None)
    return item


def collection_target(name):
    """Connector target ID ("C4") of the collection with this name."""
    req = urllib.request.Request(f"{CONNECTOR}/getSelectedCollection", data=b"{}", method="POST",
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=10) as r:
        targets = json.load(r).get("targets", [])
    ids = [t["id"] for t in targets if t["name"] == name]
    if not ids:
        sys.exit(f"No Zotero collection named {name!r}")
    return ids[0]


def add_pdf_with_meta(path, item, target=None):
    """Create the parent item (saveItems), then push the PDF as its child (saveAttachment), as the
    Zotero 7 browser connector does."""
    url = "file:///" + os.path.abspath(path).replace(os.sep, "/")
    session, item_id, att_id = uuid.uuid4().hex, uuid.uuid4().hex[:8], uuid.uuid4().hex[:8]
    item = dict(item, id=item_id,
                attachments=[{"id": att_id, "title": "Full Text PDF", "url": url, "mimeType": "application/pdf"}])
    body = json.dumps({"sessionID": session, "uri": url, "items": [item]}).encode("utf-8")
    req = urllib.request.Request(f"{CONNECTOR}/saveItems", data=body, method="POST", headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        print("Zotero item:", r.status)
    meta = {"id": att_id, "parentItemID": item_id, "title": "Full Text PDF", "url": url, "sessionID": session}
    req = urllib.request.Request(f"{CONNECTOR}/saveAttachment", data=open(path, "rb").read(), method="POST",
                                 headers={"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
    with urllib.request.urlopen(req, timeout=120) as r:
        print("Zotero attachment:", r.status)
    if target:  # move the session's item into the collection, as the connector's target picker does
        body = json.dumps({"sessionID": session, "target": target}).encode("utf-8")
        req = urllib.request.Request(f"{CONNECTOR}/updateSession", data=body, method="POST",
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=30) as r:
            print("Zotero collection:", target, r.status)


def main(argv):
    dry = "--dry-run" in argv
    args = [a for a in argv if a != "--dry-run"]
    coll = None
    if "--collection" in args:
        i = args.index("--collection")
        coll = args[i + 1]
        del args[i:i + 2]
    if not args:
        print(__doc__); return 1
    if "--meta" in args or "--doi" in args:
        flag = "--meta" if "--meta" in args else "--doi"
        i = args.index(flag)
        val = args[i + 1]
        pdf = [a for a in args if a.lower().endswith(".pdf")][0]
        item = json.load(open(val, encoding="utf-8")) if flag == "--meta" else doi_item(val)
        if dry:
            print(json.dumps(item, indent=1)); return 0
        urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
        add_pdf_with_meta(pdf, item, collection_target(coll) if coll else None)
        subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
        return 0
    arg = args[0]
    if arg.lower().endswith(".pdf"):
        if dry:
            print("would upload", arg, os.path.getsize(arg), "bytes"); return 0
        urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
        add_pdf(arg)
        subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
        return 0
    data = open(arg, encoding="utf-8").read() if os.path.isfile(arg) else fetch_bibtex(arg.removeprefix("https://doi.org/"))
    if dry:
        print(data); return 0
    urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)  # fails clearly if Zotero is not running
    # unique session id: without one Zotero reuses a null session and answers 409 Conflict after the first import
    req = urllib.request.Request(f"{CONNECTOR}/import?session={uuid.uuid4().hex}", data=data.encode("utf-8"), method="POST",
                                 headers={"Content-Type": "text/plain; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=30) as r:
        print("Zotero:", r.status, r.read().decode("utf-8")[:300])
    subprocess.run([sys.executable, os.path.join(HERE, "zotero_sync.py")], check=True)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
