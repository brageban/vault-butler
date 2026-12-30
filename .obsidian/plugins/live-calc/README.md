# Live Calc

Own plugin ({NAME}). Renders ` ```calc ` blocks in any note with the Python calculator functions in `13-Scripts/`:

````
```calc
iso_fit(D_mm=10, hole="H7", shaft="g6")
```
````

- The block is replaced by the function's Markdown result in Reading view and Live Preview; it recomputes when the block changes.
- `help()` lists the functions, `help("bolted_joint")` shows the arguments.
- Values may be assigned first (`D = 10`) and comments (`# source`) are allowed. Only registered functions can be called.
- One Python process (`13-Scripts/calc_server.py`) runs per Obsidian session; it reloads `13-Scripts/*.py` when they change.
- Commands: "Live Calc: Recalculate open notes", "Live Calc: Restart calculator (Python)".
- Needs `python` on PATH with astropy, and the dvmdl checkout (`DVMDL_REPO`, default `C:\src\dvmdl\dvmechdesignlibrary`).
- Without Obsidian: `python 13-Scripts/calc_server.py --note <note.md>` prints every block's result.

Add a calculator: a function with `@calc` in a module in `13-Scripts/` (see `calclib.py`), returning Markdown.
