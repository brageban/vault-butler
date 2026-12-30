"""Shared helpers for the live calculator functions in 13-Scripts/.

A calculator is a plain Python function decorated with @calc that returns Markdown. Every module in
13-Scripts/ (except calc_server.py and this file) is loaded by calc_server.py, and each @calc function
can be called from a ```calc block in any note:

    ```calc
    iso_fit(D_mm=10, hole="H7", shaft="g6")
    ```

Rules: generic (no project data inside a function), SI units in the argument name (`D_mm`, `p_MPa`),
dvmdl for the physics where it has it, sourced equations only, Markdown tables out.
"""
import datetime, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VAULT = os.path.dirname(HERE)
DVMDL = os.environ.get("DVMDL_REPO", r"C:\src\dvmdl\dvmechdesignlibrary")
REGISTRY = {}

if os.path.join(DVMDL, "src") not in sys.path:
    sys.path.insert(0, os.path.join(DVMDL, "src"))


def calc(fn):
    """Register a function as callable from ```calc blocks."""
    REGISTRY[fn.__name__] = fn
    return fn


def table(header, rows):
    """Markdown table from a header list and row lists."""
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def num(x, n=1):
    """Number with a thin thousands separator."""
    return f"{x:,.{n}f}".replace(",", " ")


def margin(x, n=2):
    """Margin of safety, bold when below zero."""
    s = f"{x:.{n}f}"
    return f"**{s}**" if x < 0 else s


def dvmdl_ref():
    """Short commit and branch of the dvmdl checkout, for the result footer."""
    g = lambda *a: subprocess.run(["git", "-C", DVMDL, *a], capture_output=True, text=True).stdout.strip()
    try:
        return f"dvmdl `{g('rev-parse', '--short', 'HEAD') or 'unknown'}` ({g('branch', '--show-current') or 'detached'})"
    except OSError:
        return "dvmdl (version unknown)"


def footer(uses_dvmdl=True):
    return f"\n_Computed {datetime.datetime.now():%Y-%m-%d %H:%M}" + (f", {dvmdl_ref()}" if uses_dvmdl else "") + "._"
