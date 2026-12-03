#!/root/blender-venv/bin/python
"""Minimal `blender` CLI shim over the PyPI bpy module (headless only).

Supports: -b, <file.blend>, --factory-startup, --python-exit-code N,
--python-expr EXPR, -P/--python SCRIPT, --version, and `--` passthrough args.
"""
import runpy
import sys
import traceback

argv = sys.argv[1:]
rest = []
if "--" in argv:
    i = argv.index("--")
    argv, rest = argv[:i], argv[i + 1:]

if "--version" in argv or "-v" in argv:
    import bpy
    print("Blender", bpy.app.version_string)
    sys.exit(0)

blend, expr, scripts, exit_code = None, None, [], 0
factory = False
i = 0
while i < len(argv):
    a = argv[i]
    if a in ("-b", "--background"):
        pass
    elif a == "--factory-startup":
        factory = True
    elif a == "--python-exit-code":
        i += 1
        exit_code = int(argv[i])
    elif a == "--python-expr":
        i += 1
        expr = argv[i]
    elif a in ("-P", "--python"):
        i += 1
        scripts.append(argv[i])
    elif a.endswith(".blend"):
        blend = a
    i += 1

import bpy  # noqa: E402

if blend:
    bpy.ops.wm.open_mainfile(filepath=blend)
elif factory:
    bpy.ops.wm.read_factory_settings()

# Scripts read their own args from sys.argv after "--", as in real Blender.
sys.argv = ["blender"] + (["--"] + rest if rest or True else [])

try:
    if expr is not None:
        exec(compile(expr, "<python-expr>", "exec"), {"__name__": "__main__"})
    for s in scripts:
        runpy.run_path(s, run_name="__main__")
except SystemExit as e:
    sys.exit(e.code)
except Exception:
    traceback.print_exc()
    sys.exit(exit_code or 1)
