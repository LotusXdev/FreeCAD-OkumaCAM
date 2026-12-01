"""OkumaCAM Non-GUI Initialization Module.

Registers OkumaOSP post-processor and optimization modules into FreeCAD
headless environment and sys.path for CLI, batch, and test execution.
"""

from __future__ import annotations

import os
import sys

try:
    _mod_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    _mod_dir = os.path.abspath(".")
    for p in sys.path:
        if os.path.exists(os.path.join(p, "OkumaOSP_post.py")):
            _mod_dir = p
            break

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

