"""Evaluate ```calc blocks: the Python side of the Live Calc plugin (.obsidian/plugins/live-calc).

    python 13-Scripts/calc_server.py                 # server: JSON lines on stdin/stdout (used by the plugin)
    python 13-Scripts/calc_server.py --note <path>   # print the results of every calc block in a note
    python 13-Scripts/calc_server.py --eval "help()" # evaluate one block

A block is restricted Python: assignments of plain values and calls of registered @calc functions
(see calclib.py). No imports, attributes or other calls, so a note cannot run arbitrary code.
Modules are reloaded when any .py file in 13-Scripts/ changes, so edits apply on the next render.
"""
import ast, contextlib, importlib, inspect, io, json, os, re, sys, traceback

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import warnings; warnings.filterwarnings("ignore")
import calclib  # noqa: E402

SKIP = {"calc_server", "calclib"}
_state = {"stamp": None, "cache": {}}


def _modules():
    return sorted(f[:-3] for f in os.listdir(HERE) if f.endswith(".py") and not f.startswith("_") and f[:-3] not in SKIP)


def load():
    """(Re)load all calculator modules if any .py in 13-Scripts/ changed."""
    stamp = tuple((f, os.path.getmtime(os.path.join(HERE, f))) for f in sorted(os.listdir(HERE)) if f.endswith(".py"))
    if stamp == _state["stamp"]:
        return
    calclib.REGISTRY.clear()
    for name in _modules():
        if name in sys.modules:
            importlib.reload(sys.modules[name])
        else:
            importlib.import_module(name)
    _state.update(stamp=stamp, cache={})


def help_text(name=None):
    if name:
        fn = calclib.REGISTRY[name]
        return f"**`{name}{inspect.signature(fn)}`**\n\n{inspect.getdoc(fn) or ''}"
    rows = [[f"`{n}`", (inspect.getdoc(f) or "").split("\n")[0], f.__module__ + ".py"] for n, f in sorted(calclib.REGISTRY.items())]
    return "Calculator functions (`help(\"name\")` for arguments):\n\n" + calclib.table(["Function", "What", "File"], rows)


class CalcError(Exception):
    pass


def evaluate(src):
    """Run one calc block; return Markdown."""
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        raise CalcError(f"line {e.lineno}: {e.msg}")
    env, out = {}, []

    def value(n):
        if isinstance(n, ast.Constant):
            return n.value
        if isinstance(n, ast.Name):
            if n.id in env:
                return env[n.id]
            if n.id in ("None", "True", "False"):
                return {"None": None, "True": True, "False": False}[n.id]
            raise CalcError(f"line {n.lineno}: `{n.id}` is not defined")
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, (ast.USub, ast.UAdd)):
            v = value(n.operand)
            return -v if isinstance(n.op, ast.USub) else v
        if isinstance(n, ast.BinOp) and isinstance(n.op, (ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow)):
            a, b = value(n.left), value(n.right)
            ops = {ast.Add: lambda: a + b, ast.Sub: lambda: a - b, ast.Mult: lambda: a * b,
                   ast.Div: lambda: a / b, ast.Pow: lambda: a ** b}
            return ops[type(n.op)]()
        if isinstance(n, (ast.List, ast.Tuple)):
            items = [value(e) for e in n.elts]
            return items if isinstance(n, ast.List) else tuple(items)
        if isinstance(n, ast.Dict):
            return {value(k): value(v) for k, v in zip(n.keys, n.values)}
        raise CalcError(f"line {n.lineno}: only numbers, text, lists, dicts and arithmetic are allowed as values")

    for st in tree.body:
        if isinstance(st, ast.Assign) and len(st.targets) == 1 and isinstance(st.targets[0], ast.Name):
            env[st.targets[0].id] = value(st.value)
        elif isinstance(st, ast.Expr) and isinstance(st.value, ast.Call) and isinstance(st.value.func, ast.Name):
            c, name = st.value, st.value.func.id
            args = [value(a) for a in c.args]
            kw = {k.arg: value(k.value) for k in c.keywords}
            if name == "help":
                out.append(help_text(*args))
                continue
            fn = calclib.REGISTRY.get(name)
            if not fn:
                raise CalcError(f"line {st.lineno}: no calculator `{name}`. Available: "
                                + ", ".join(f"`{n}`" for n in sorted(calclib.REGISTRY)))
            try:
                inspect.signature(fn).bind(*args, **kw)
            except TypeError as e:
                raise CalcError(f"`{name}`: {e}")
            out.append(fn(*args, **kw))
        else:
            raise CalcError(f"line {st.lineno}: write `name = value` or `function(arg=value, ...)`")
    return "\n\n".join(out) if out else "_Empty calc block. Try `help()`._"


def render(src):
    load()
    if src in _state["cache"]:
        return _state["cache"][src]
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink):
            md = evaluate(src)
        _state["cache"][src] = md
    except CalcError as e:
        md = f"> [!error] calc\n> {e}"
    except Exception as e:
        tb = traceback.extract_tb(e.__traceback__)[-1]
        md = f"> [!error] calc: {type(e).__name__}\n> {e}\n> ({os.path.basename(tb.filename)}:{tb.lineno})"
    return md


def blocks(text):
    return re.findall(r"^```calc[ \t]*\n(.*?)^```", text, re.S | re.M)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) > 2 and sys.argv[1] == "--note":
        for i, b in enumerate(blocks(open(sys.argv[2], encoding="utf-8").read()), 1):
            print(f"<!-- calc block {i} -->\n{render(b)}\n")
        return
    if len(sys.argv) > 2 and sys.argv[1] == "--eval":
        print(render(sys.argv[2]))
        return
    sys.stdin.reconfigure(encoding="utf-8")
    real = sys.stdout
    for line in sys.stdin:
        try:
            req = json.loads(line)
        except ValueError:
            continue
        real.write(json.dumps({"id": req.get("id"), "md": render(req.get("src", ""))}) + "\n")
        real.flush()


if __name__ == "__main__":
    main()
