"""Print the neighbourhood of a vault entry, or the shortest link path between two.

    python bin/subgraph.py ISS-0003                 # 2 hops (default)
    python bin/subgraph.py ISS-0003 --hops 3
    python bin/subgraph.py ISS-0003 --to TST-0003   # shortest path

Graph = every [[wikilink]] in a note's frontmatter or body (links are undirected here).
Read-only. Run from anywhere; folders 00-Log and Templates are skipped, and the hubs INDEX and me are ignored.
"""
import io, os, re, sys
from collections import deque

sys.stdout.reconfigure(encoding="utf-8")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {"00-Log", "Templates", ".obsidian", ".git", "bin", ".claude"}
HUBS = {"INDEX", "me"}  # hubs link to everything and would shortcut every path
LINK = re.compile(r"\[\[([^\]|#]+)")


def load():
    notes = {}  # stem -> (path, text)
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in SKIP]
        for f in files:
            if f.endswith(".md"):
                p = os.path.join(d, f)
                notes[f[:-3]] = (p, io.open(p, encoding="utf-8").read())
    return notes


def summary(text):
    m = re.match(r"---\n(.*?)\n---", text, re.S)
    fm = {}
    for line in (m.group(1).splitlines() if m else []):
        k, _, v = line.partition(":")
        fm[k.strip()] = v.strip().strip('"')
    bits = [fm.get(k) for k in ("status", "priority") if fm.get(k)]
    return (fm.get("title") or fm.get("name") or ""), ",".join(bits)


def main(argv):
    if not argv:
        print(__doc__); return 1
    start = argv[0]
    hops = int(argv[argv.index("--hops") + 1]) if "--hops" in argv else 2
    to = argv[argv.index("--to") + 1] if "--to" in argv else None
    notes = load()
    adj = {k: set() for k in notes}
    for k, (_, t) in notes.items():
        for l in set(LINK.findall(t)):
            l = l.strip()
            if l in notes and l != k and l not in HUBS and k not in HUBS:
                adj[k].add(l); adj[l].add(k)
    if start not in notes:
        print(f"not found: {start}"); return 1
    dist, prev, q = {start: 0}, {}, deque([start])
    while q:
        n = q.popleft()
        if to is None and dist[n] >= hops:
            continue
        for m in sorted(adj[n]):
            if m not in dist:
                dist[m], prev[m] = dist[n] + 1, n
                q.append(m)
    def line(k):
        t, st = summary(notes[k][1])
        return f"{k} [{st}] {t}" if st else f"{k} {t}"
    if to:
        if to not in dist:
            print(f"no path from {start} to {to}"); return 0
        path, n = [to], to
        while n != start:
            n = prev[n]; path.append(n)
        for k in reversed(path):
            print("  " + line(k))
        return 0
    for h in range(hops + 1):
        for k in sorted(x for x in dist if dist[x] == h):
            print(f"{'  ' * h}{h}: {line(k)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
