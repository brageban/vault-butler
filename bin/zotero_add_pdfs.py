"""Add PDF files to Zotero (the source of truth) through Zotero desktop's local connector.

    python bin/zotero_add_pdfs.py "<folder or file>" [--limit N] [--dry-run] [--collection NAME]

Each PDF is saved as an attachment, then Zotero's own "Retrieve Metadata" recognizer runs and
makes a parent item with authors, title and date when it can. Items land in the collection that is
selected in Zotero. Zotero must be running. Files already in Zotero (same file name) are skipped.
Afterwards run `python bin/zotero_sync.py`.
"""
import json, os, pathlib, sqlite3, shutil, sys, tempfile, time, urllib.request, uuid

CONNECTOR = "http://127.0.0.1:23119/connector"
LEDGER = pathlib.Path(__file__).with_name("zotero_imported.txt")  # source files already sent to Zotero
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ZDIR = os.path.join(os.path.expanduser("~"), "Zotero")


def existing_names():
    tmp = tempfile.mkdtemp()
    for f in os.listdir(ZDIR):
        if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
            shutil.copy2(os.path.join(ZDIR, f), tmp)
    con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
    names = {(p or "").split("storage:", 1)[-1].lower() for (p,) in con.execute("select path from itemAttachments")}
    con.close(); shutil.rmtree(tmp, ignore_errors=True)
    return names


def collection_id(name):
    tmp = tempfile.mkdtemp()
    for f in os.listdir(ZDIR):
        if f.startswith("zotero.sqlite") and not f.endswith(".bak"):
            shutil.copy2(os.path.join(ZDIR, f), tmp)
    con = sqlite3.connect(os.path.join(tmp, "zotero.sqlite"))
    rows = con.execute("select collectionID from collections where lower(collectionName)=lower(?)", (name,)).fetchall()
    con.close(); shutil.rmtree(tmp, ignore_errors=True)
    if len(rows) != 1:
        raise SystemExit(f"collection {name!r}: {len(rows)} matches, need exactly 1")
    return rows[0][0]


def post(path, data, headers, timeout=120):
    req = urllib.request.Request(f"{CONNECTOR}/{path}", data=data, method="POST", headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read().decode("utf-8")
        return r.status, (json.loads(body) if body.strip().startswith(("{", "[")) else body)


def add(pdf: pathlib.Path, target=None):
    session = uuid.uuid4().hex
    meta = {"sessionID": session, "title": pdf.stem, "url": pdf.resolve().as_uri(), "contentType": "application/pdf"}
    status, res = post("saveStandaloneAttachment", pdf.read_bytes(),
                       {"Content-Type": "application/pdf", "X-Metadata": json.dumps(meta)})
    if target:  # move the new item into the named collection
        post("updateSession", json.dumps({"sessionID": session, "target": target}).encode(),
             {"Content-Type": "application/json"})
    title = None
    if isinstance(res, dict) and res.get("canRecognize"):
        try:
            _, rec = post("getRecognizedItem", json.dumps({"sessionID": session}).encode(),
                          {"Content-Type": "application/json"})
            title = rec.get("title") if isinstance(rec, dict) else None
        except Exception as e:  # recognition is best effort
            title = f"(not recognized: {e})"
    return status, title


def main(argv):
    dry = "--dry-run" in argv
    limit = int(argv[argv.index("--limit") + 1]) if "--limit" in argv else None
    coll = argv[argv.index("--collection") + 1] if "--collection" in argv else None
    argv = [a for a in argv if a != coll]
    target = pathlib.Path([a for a in argv if not a.startswith("--") and not a.isdigit()][0])
    pdfs = sorted(target.rglob("*.pdf")) + sorted(target.rglob("*.PDF")) if target.is_dir() else [target]
    pdfs = list(dict.fromkeys(pdfs))
    urllib.request.urlopen(f"{CONNECTOR}/ping", timeout=3)
    ztarget = f"C{collection_id(coll)}" if coll else None
    have = existing_names()
    done = set(LEDGER.read_text(encoding="utf-8").splitlines()) if LEDGER.exists() else set()
    new = [p for p in pdfs if p.name.lower() not in have and str(p.resolve()) not in done]
    todo = new[:limit]
    print(f"{len(pdfs)} PDFs, {len(pdfs) - len(new)} already in Zotero or the ledger, adding {len(todo)}")
    for i, p in enumerate(todo, 1):
        if dry:
            print("would add", p); continue
        try:
            status, title = add(p, ztarget)
            with LEDGER.open("a", encoding="utf-8") as f:
                f.write(str(p.resolve()) + chr(10))
            print(f"[{i}/{len(todo)}] {status} {p.name} -> {title or 'attachment only (no metadata found)'}")
        except Exception as e:
            print(f"[{i}/{len(todo)}] FAILED {p.name}: {e}")
        time.sleep(0.5)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
