"""OkumaCAM GUI Commands and Workbench Registration.

Provides PySide6 GUI commands, menus, toolbars, and preference pages
for Okuma OSP CAM in FreeCAD.
"""

from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Optional

import FreeCAD as App

try:
    import FreeCADGui as Gui
except ImportError:
    Gui = None

try:
    from PySide6 import QtCore, QtGui, QtWidgets
except ImportError:
    try:
        from PySide2 import QtCore, QtGui, QtWidgets
    except ImportError:
        QtWidgets = None
        QtCore = None
        QtGui = None


def get_mod_dir() -> str:
    """Return the absolute path to the OkumaCAM package directory."""
    pkg_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    if os.path.exists(os.path.join(pkg_dir, "OkumaOSP_post.py")):
        return pkg_dir

    try:
        cand = os.path.join(App.getUserAppDataDir(), "Mod", "OkumaCAM")
        if os.path.isdir(cand):
            return cand
    except Exception:
        pass

    return pkg_dir


class CommandExportOkumaOSP:
    """FreeCAD GUI Command to post-process active Job for Okuma OSP."""

    def GetResources(self) -> dict:
        icon_path = os.path.join(get_mod_dir(), "Gui", "Resources", "okuma_cam.svg")
        return {
            "Pixmap": icon_path if os.path.exists(icon_path) else "Path-PostProcess",
            "MenuText": "Export Okuma OSP G-Code...",
            "ToolTip": "Export active CAM Job to size-optimized Okuma OSP (.MIN / .SUB) G-code",
            "Accel": "Ctrl+Shift+O",
        }

    def IsActive(self) -> bool:
        if not App.ActiveDocument:
            return False
        for obj in App.ActiveDocument.Objects:
            if hasattr(obj, "Path"):
                return True
        return False

    def Activated(self) -> None:
        if not App.ActiveDocument or QtWidgets is None:
            return

        doc = App.ActiveDocument
        jobs = [obj for obj in doc.Objects if hasattr(obj, "Proxy") and getattr(obj.Proxy, "Type", "") == "Job"]

        target_obj = jobs[0] if jobs else None
        if not target_obj:
            path_objs = [obj for obj in doc.Objects if hasattr(obj, "Path")]
            if not path_objs:
                QtWidgets.QMessageBox.warning(
                    None,
                    "No CAM Job Found",
                    "No CAM Job or toolpath operations found in active document.",
                )
                return
            target_obj = path_objs[0]

        default_name = f"{doc.Label or 'OkumaJob'}.MIN"
        file_path, _ = QtWidgets.QFileDialog.getSaveFileName(
            None,
            "Export Okuma OSP Program",
            default_name,
            "Okuma Main Program (*.MIN *.min);;All Files (*.*)",
        )

        if not file_path:
            return

        from OkumaCAM import OkumaOSP_post
        try:
            res = OkumaOSP_post.export([target_obj], filename=file_path)
            if hasattr(res, "files_written") and res.files_written:
                msg = "Successfully exported Okuma OSP file(s):\n" + "\n".join(f"• {p}" for p in res.files_written)
            else:
                msg = f"Successfully exported Okuma OSP program to:\n{file_path}"
                if len(res) > 1 and res[1]:
                    sub_path = os.path.splitext(file_path)[0] + ".SUB"
                    msg += f"\n\nSubprogram written to:\n{sub_path}"
            QtWidgets.QMessageBox.information(None, "OkumaCAM Export Complete", msg)
        except Exception as exc:
            QtWidgets.QMessageBox.critical(
                None, "Export Error", f"Error during Okuma OSP export:\n{str(exc)}"
            )


class CommandOkumaCAMPreferences:
    """FreeCAD GUI Command to open OkumaCAM settings dialog."""

    def GetResources(self) -> dict:
        icon_path = os.path.join(get_mod_dir(), "Gui", "Resources", "okuma_cam.svg")
        return {
            "Pixmap": icon_path if os.path.exists(icon_path) else "Path-Preferences",
            "MenuText": "Okuma OSP Settings...",
            "ToolTip": "Configure Okuma OSP post-processor, macro G111, and cycle options",
        }

    def IsActive(self) -> bool:
        return True

    def Activated(self) -> None:
        if QtWidgets is None:
            return
        from OkumaCAM.Gui.Preferences import OkumaCAMPreferencesPage
        dlg = QtWidgets.QDialog()
        dlg.setWindowTitle("OkumaCAM Settings")
        layout = QtWidgets.QVBoxLayout(dlg)
        pref_page = OkumaCAMPreferencesPage(dlg)
        layout.addWidget(pref_page.form)

        buttons = QtWidgets.QDialogButtonBox(
            QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel, dlg
        )
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        layout.addWidget(buttons)

        if dlg.exec() == QtWidgets.QDialog.Accepted:
            pref_page.saveSettings()


class CommandCreateContourPocket:
    """FreeCAD GUI Command to create an OkumaContourPocket operation."""

    def GetResources(self) -> dict:
        icon_path = os.path.join(get_mod_dir(), "Gui", "Resources", "okuma_pocket.svg")
        return {
            "Pixmap": icon_path if os.path.exists(icon_path) else "Path-Pocket",
            "MenuText": "Contour Pocket (Okuma)...",
            "ToolTip": "Create Okuma-optimized contour pocket with inscribed volume canned cycle & residual subprogram",
        }

    def IsActive(self) -> bool:
        return bool(App.ActiveDocument)

    def Activated(self) -> None:
        if not App.ActiveDocument:
            return
        from OkumaCAM.Op.ContourPocket import Create as CreateContourPocket
        op = CreateContourPocket()
        if Gui and hasattr(Gui, "Control"):
            from OkumaCAM.Gui.TaskPanelContourPocket import TaskPanelContourPocket
            panel = TaskPanelContourPocket(op)
            Gui.Control.showDialog(panel)


class CommandCreateContourSurfacing:
    """FreeCAD GUI Command to create an OkumaContourSurfacing operation."""

    def GetResources(self) -> dict:
        icon_path = os.path.join(get_mod_dir(), "Gui", "Resources", "okuma_surface.svg")
        return {
            "Pixmap": icon_path if os.path.exists(icon_path) else "Path-Face",
            "MenuText": "Contour Surfacing (Okuma)...",
            "ToolTip": "Create Okuma-optimized contour surfacing operation with native face milling (FMILR/FMILF)",
        }

    def IsActive(self) -> bool:
        return bool(App.ActiveDocument)

    def Activated(self) -> None:
        if not App.ActiveDocument:
            return
        from OkumaCAM.Op.ContourSurfacing import Create as CreateContourSurfacing
        op = CreateContourSurfacing()
        if Gui and hasattr(Gui, "Control"):
            from OkumaCAM.Gui.TaskPanelContourSurfacing import TaskPanelContourSurfacing
            panel = TaskPanelContourSurfacing(op)
            Gui.Control.showDialog(panel)


if Gui and getattr(App, "GuiUp", 0) and hasattr(Gui, "Workbench"):
    class OkumaCAMWorkbench(Gui.Workbench):
        """OkumaCAM Add-on Workbench for FreeCAD."""

        MenuText = "OkumaCAM"
        ToolTip = "Okuma OSP CAM Optimization and Post-Processing Workbench"
        Icon = ""

        def Initialize(self) -> None:
            icon_path = os.path.join(get_mod_dir(), "Gui", "Resources", "okuma_cam.svg")
            if os.path.exists(icon_path):
                self.__class__.Icon = icon_path
            commands = [
                "OkumaCAM_ContourPocket",
                "OkumaCAM_ContourSurfacing",
                "OkumaCAM_Export",
                "OkumaCAM_Preferences",
            ]
            self.appendToolbar("OkumaCAM", commands)
            self.appendMenu("OkumaCAM", commands)

        def GetClassName(self) -> str:
            return "Gui::PythonWorkbench"
else:
    OkumaCAMWorkbench = None


def patch_freecad_cam_combobox() -> None:
    """Fix FreeCAD 1.1 CAM Pocket/PocketShape TaskPanel AttributeError bug.

    In FreeCAD 1.1, PathGuiUtil.populateCombobox expects getattr(form, cb) to be a QComboBox,
    but in PageOpPocketFullEdit.ui, form attributes can resolve to QWidget container wrappers,
    causing: AttributeError: 'PySide6.QtWidgets.QWidget' object has no attribute 'clear'.
    This patch safely unwraps the inner QComboBox and restores proper widget references.
    """
    try:
        import Path.Base.Gui.Util as PathGuiUtil
        _orig_populate = getattr(PathGuiUtil, "populateCombobox", None)
        if _orig_populate and not getattr(_orig_populate, "_is_okumacam_patched", False):
            def _safe_populateCombobox(form: Any, enumTups: Any, comboBoxesPropertyMap: Any) -> None:
                for cb, prop in comboBoxesPropertyMap:
                    box = getattr(form, cb, None)
                    if box is not None and not hasattr(box, "clear"):
                        try:
                            from PySide6 import QtWidgets
                        except ImportError:
                            try:
                                from PySide2 import QtWidgets
                            except ImportError:
                                QtWidgets = None
                        if QtWidgets is not None:
                            combo = getattr(form, "findChild", lambda *args: None)(QtWidgets.QComboBox, cb)
                            if combo is not None:
                                box = combo
                                setattr(form, cb, combo)
                            elif hasattr(box, "findChild"):
                                combo = box.findChild(QtWidgets.QComboBox)
                                if combo is not None:
                                    box = combo
                                    setattr(form, cb, combo)
                    if box is not None and hasattr(box, "clear"):
                        box.clear()
                        items = enumTups.get(prop, []) if hasattr(enumTups, "get") else enumTups[prop]
                        for text, data in items:
                            box.addItem(text, data)

            _safe_populateCombobox._is_okumacam_patched = True
            PathGuiUtil.populateCombobox = _safe_populateCombobox
    except Exception:
        pass


def register(gui_module: Any, mod_dir: Optional[str] = None) -> None:
    """Register commands and workbench into FreeCADGui."""
    if not gui_module:
        return

    # Apply compatibility patches for FreeCAD CAM UI
    patch_freecad_cam_combobox()

    # Add icon path
    if hasattr(gui_module, "addIconPath"):
        icon_dir = os.path.join(get_mod_dir(), "Gui", "Resources")
        if os.path.isdir(icon_dir):
            gui_module.addIconPath(icon_dir)

    # Register commands
    if hasattr(gui_module, "addCommand"):
        gui_module.addCommand("OkumaCAM_ContourPocket", CommandCreateContourPocket())
        gui_module.addCommand("OkumaCAM_ContourSurfacing", CommandCreateContourSurfacing())
        gui_module.addCommand("OkumaCAM_Export", CommandExportOkumaOSP())
        gui_module.addCommand("OkumaCAM_Preferences", CommandOkumaCAMPreferences())

    # Register workbench
    if hasattr(gui_module, "addWorkbench"):
        gui_module.addWorkbench(OkumaCAMWorkbench())
