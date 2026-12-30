"""Check the vault for broken wikilinks and for people named only by first name.

    python bin/vault_check.py          # report only

Resolves links like a click in Obsidian: by file name only (any folder). Aliases do not resolve on click.
"""
import glob, io, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SKIP = (".git", ".obsidian", ".claude", "Misc")

files = [p.replace("\\", "/") for p in glob.glob("**/*", recursive=True)
         if os.path.isfile(p) and not p.replace("\\", "/").startswith(SKIP)]
names = set()
for p in files:
    base = os.path.basename(p)
    names.add(os.path.splitext(base)[0].lower()); names.add(base.lower())
for p in glob.glob("Misc/**/*", recursive=True):
    names.add(os.path.splitext(os.path.basename(p))[0].lower()); names.add(os.path.basename(p).lower())

broken = {}
for p in files:
    if not p.endswith(".md"): continue
    # Stop at "\" too: links inside tables escape the alias pipe as [[REQ-01-010\|t4_rov-010]].
    for m in re.finditer(r"!?\[\[([^\]|#\\]+)", io.open(p, encoding="utf-8").read()):
        t = m.group(1).strip()
        if t.lower() not in names and os.path.basename(t).lower() not in names:
            broken.setdefault(t, set()).add(p)

print("== Broken links")
for t, ps in sorted(broken.items()):
    print(f"[[{t}]]  in: " + "; ".join(sorted(ps)))
print(f"{len(broken)} broken targets")

# people: full names from the glossary.md tables (were in me.md until 2026-12-23)
me = io.open("glossary.md", encoding="utf-8").read()
full = set()
for row in re.findall(r"^\|\s*([^|]+?)\s*\|", me, re.M):
    n = re.sub(r"\(.*?\)", "", row).strip()
    if len(n.split()) >= 2 and n[0].isupper() and n not in ("Name", "Shorthand", "Who", "Value", "Item"):
        full.add(n)
first = {}
for n in full:
    first.setdefault(n.split()[0], set()).add(n)
print("\n== First name only, full name known")
hits = 0
for p in files:
    if not p.endswith(".md") or p.startswith("00-Log/") or p in ("me.md", "glossary.md"): continue
    s = io.open(p, encoding="utf-8").read()
    body = s.split("\n---", 2)[-1] if s.startswith("---") else s
    for fn, fulls in first.items():
        if len(fulls) != 1: continue
        fulln = next(iter(fulls))
        if re.search(rf"\b{re.escape(fn)}\b(?!\s+{re.escape(fulln.split()[1])})", body) and fulln not in body:
            print(f"{p}: '{fn}' -> {fulln}"); hits += 1
print(f"{hits} files")

# Markdown links [x](path) to local files that do not exist: Obsidian creates the file on click
# (e.g. a formula "[(Cd)o/(Cd)f](Ao/Af)" made an empty Ao/Af.md). Put formulas in `code`.
print("\n== Markdown links to missing local files")
mdl = re.compile(r"(?<!!)\[[^\]\n]*\]\(([^)\s]+)\)")
code = re.compile(r"`[^`\n]*`")
bad = 0
for p in files:
    if not p.endswith(".md"): continue
    for i, l in enumerate(io.open(p, encoding="utf-8").read().splitlines(), 1):
        for m in mdl.finditer(code.sub("", l)):
            t = m.group(1)
            if re.match(r"(https?:|mailto:|file:|#|obsidian:)", t): continue
            t = t.split("#")[0].replace("%20", " ")
            cand = [os.path.normpath(os.path.join(os.path.dirname(p), t)), os.path.normpath(t)]
            if not any(os.path.exists(c) or os.path.exists(c + ".md") for c in cand):
                print(f"{p}:{i}: ({m.group(1)})"); bad += 1
print(f"{bad} links")

# empty notes (accidental clicks / quick-switcher creations)
print("\n== Empty notes")
empty = [p for p in files if p.endswith(".md") and os.path.getsize(p) == 0]
for p in empty: print(p)
print(f"{len(empty)} files")

# frontmatter must parse as YAML, or Obsidian shows it as raw text.
# Typical cause: a Windows path in double quotes ("C:\Users..." -> \U is an escape). Use single quotes.
print("\n== Frontmatter that does not parse")
try:
    import yaml
    nbad = 0
    for p in files:
        if not p.endswith(".md") or p.startswith("Templates/"): continue
        s = io.open(p, encoding="utf-8").read()
        if not s.startswith("---"): continue
        try:
            yaml.safe_load(s[3:s.find("\n---", 3)])
        except Exception as e:
            nbad += 1
            print(f"{p}: {str(e).splitlines()[0]}")
    print(f"{nbad} files")
except ImportError:
    print("skipped (pip install pyyaml)")

# a table needs a blank line (or a heading) above it, or it renders as raw pipes
print("\n== Tables glued to the text above")
ntab = 0
for p in files:
    if not p.endswith(".md") or p.startswith(("00-Log/", "Misc/")): continue
    L = io.open(p, encoding="utf-8").read().splitlines(); code = False
    for i, l in enumerate(L):
        if l.strip().startswith("```"): code = not code
        if code or i == 0 or i + 1 >= len(L): continue
        if l.strip().startswith("|") and re.match(r"^[|]?\s*:?-{3,}", L[i + 1].strip()):
            prev = L[i - 1].strip()
            if prev and not prev.startswith(("|", "#")) and prev != "---":
                ntab += 1; print(f"{p}:{i + 1}")
print(f"{ntab} tables")
