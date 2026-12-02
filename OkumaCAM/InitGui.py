"""OkumaCAM GUI Initialization and Workbench/Command Registration.

Registers PySide6 GUI commands, menus, toolbars, and preference pages
for Okuma OSP post-processing in FreeCAD.
"""

from __future__ import annotations

import os
import sys

# Locate OkumaCAM directory
_dir = None
for _var in ("Dir", "InstallFile"):
    _val = globals().get(_var) or locals().get(_var)
    if _val:
        _dir = os.path.dirname(os.path.abspath(_val)) if _var == "InstallFile" else os.path.abspath(_val)
        if os.path.exists(os.path.join(_dir, "OkumaOSP_post.py")):
            break
        _dir = None

if not _dir and "__file__" in globals() and globals()["__file__"]:
    _cand = os.path.dirname(os.path.abspath(globals()["__file__"]))
    if os.path.exists(os.path.join(_cand, "OkumaOSP_post.py")):
        _dir = _cand

if not _dir:
    try:
        import FreeCAD as App
        for _base in (
            App.getUserAppDataDir(),
            os.path.join(os.environ.get("APPDATA", ""), "FreeCAD", "v1-1"),
            os.path.join(os.environ.get("APPDATA", ""), "FreeCAD"),
        ):
            _cand = os.path.join(_base, "Mod", "OkumaCAM")
            if os.path.isdir(_cand) and os.path.exists(os.path.join(_cand, "OkumaOSP_post.py")):
                _dir = _cand
                break
    except Exception:
        pass

if not _dir:
    for _p in sys.path:
        if os.path.exists(os.path.join(_p, "OkumaOSP_post.py")):
            _dir = _p
            break

if not _dir:
    _dir = os.path.abspath(".")

# Ensure both package directory and its parent Mod directory are on sys.path
_parent = os.path.dirname(_dir)
for _p in (_parent, _dir):
    if _p and _p not in sys.path:
        sys.path.append(_p)

import FreeCAD as App

try:
    import FreeCADGui as Gui
except ImportError:
    Gui = None

import OkumaCAM.Gui.Commands as _commands

# Re-export definitions for compatibility with direct imports and test harnesses
CommandExportOkumaOSP = _commands.CommandExportOkumaOSP
CommandOkumaCAMPreferences = _commands.CommandOkumaCAMPreferences
CommandCreateContourPocket = _commands.CommandCreateContourPocket
CommandCreateContourSurfacing = _commands.CommandCreateContourSurfacing
if _commands.OkumaCAMWorkbench is not None:
    OkumaCAMWorkbench = _commands.OkumaCAMWorkbench

# Register commands and workbench with FreeCADGui
if Gui and getattr(App, "GuiUp", 0):
    _commands.register(Gui, _dir)
else:
    # Ensure CAM UI patches apply even in hybrid or deferred GUI initialization
    _commands.patch_freecad_cam_combobox()
