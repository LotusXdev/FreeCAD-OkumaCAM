"""OkumaCAM Non-GUI Initialization Module.

Registers OkumaOSP post-processor and optimization modules into FreeCAD
headless environment and sys.path for CLI, batch, and test execution.
"""

from __future__ import annotations

import os
import sys


def _get_mod_dir() -> str:
    """Resolve OkumaCAM directory reliably across FreeCAD GUI/CLI and tests."""
    for var in ("Dir", "InstallFile"):
        val = globals().get(var) or locals().get(var)
        if val:
            cand = os.path.dirname(os.path.abspath(val)) if var == "InstallFile" else os.path.abspath(val)
            if os.path.exists(os.path.join(cand, "OkumaOSP_post.py")):
                return cand

    if "__file__" in globals() and globals()["__file__"]:
        cand = os.path.dirname(os.path.abspath(globals()["__file__"]))
        if os.path.exists(os.path.join(cand, "OkumaOSP_post.py")):
            return cand

    if "OkumaCAM" in sys.modules:
        mod = sys.modules["OkumaCAM"]
        if hasattr(mod, "__file__") and mod.__file__:
            cand = os.path.dirname(os.path.abspath(mod.__file__))
            if os.path.exists(os.path.join(cand, "OkumaOSP_post.py")):
                return cand

    try:
        import FreeCAD as App
        for base in (
            App.getUserAppDataDir(),
            os.path.join(os.environ.get("APPDATA", ""), "FreeCAD", "v1-1"),
            os.path.join(os.environ.get("APPDATA", ""), "FreeCAD"),
        ):
            cand = os.path.join(base, "Mod", "OkumaCAM")
            if os.path.isdir(cand) and os.path.exists(os.path.join(cand, "OkumaOSP_post.py")):
                return cand
    except Exception:
        pass

    for p in sys.path:
        if os.path.exists(os.path.join(p, "OkumaOSP_post.py")):
            return p

    return os.path.abspath(".")


_mod_dir = _get_mod_dir()
_parent_dir = os.path.dirname(_mod_dir)
for p in (_parent_dir, _mod_dir):
    if p and p not in sys.path:
        sys.path.append(p)


try:
    import FreeCAD as App
    App.Console.PrintLog("OkumaCAM: Initialized non-GUI post-processor module.\n")
    if hasattr(App, "__unit_test__"):
        if "TestOkumaCAMApp" not in App.__unit_test__:
            App.__unit_test__ += ["TestOkumaCAMApp"]
except Exception:
    pass
