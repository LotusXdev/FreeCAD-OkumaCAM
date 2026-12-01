#!/usr/bin/env python3
"""OkumaCAM Installation Script for FreeCAD.

Installs OkumaCAM workbench and OkumaOSP post-processor into FreeCAD
user application data directories (supports FreeCAD 1.1, 1.0, and future versions).
"""

from __future__ import annotations

import os
import shutil
import sys

def install() -> int:
    root_dir = os.path.dirname(os.path.abspath(__file__))
    source_pkg = os.path.join(root_dir, "OkumaCAM")
    toolchk_file = os.path.join(root_dir, "TOOLCHK.LIB")

    if not os.path.isdir(source_pkg):
        print(f"ERROR: Cannot find OkumaCAM source folder at: {source_pkg}", file=sys.stderr)
        return 1

    appdata = os.environ.get("APPDATA", os.path.expanduser("~\\AppData\\Roaming"))
    freecad_dir = os.path.join(appdata, "FreeCAD")

    # Target directories
    workbench_targets = [
        os.path.join(freecad_dir, "v1-1", "Mod", "OkumaCAM"),
        os.path.join(freecad_dir, "Mod", "OkumaCAM"),
    ]

    macro_targets = [
        os.path.join(freecad_dir, "Macro"),
        os.path.join(freecad_dir, "v1-1", "Macro"),
    ]

    print("==================================================")
    print(" Installing OkumaCAM for FreeCAD")
    print("==================================================")
    print(f"Source: {source_pkg}\n")

    # 1. Install Workbench
    for target in workbench_targets:
        print(f"[*] Installing Workbench to: {target}")
        if os.path.exists(target):
            shutil.rmtree(target)
        shutil.copytree(source_pkg, target)
        if os.path.isfile(toolchk_file):
            shutil.copy2(toolchk_file, os.path.join(target, "TOOLCHK.LIB"))
        print(f"    -> Successfully installed.")

    # 2. Install Post-Processor to Macro directories (for standard CAM Job post-processor selection)
    post_py = os.path.join(source_pkg, "OkumaOSP_post.py")
    for m_dir in macro_targets:
        os.makedirs(m_dir, exist_ok=True)
        dest_post = os.path.join(m_dir, "OkumaOSP_post.py")
        shutil.copy2(post_py, dest_post)
        if os.path.isfile(toolchk_file):
            shutil.copy2(toolchk_file, os.path.join(m_dir, "TOOLCHK.LIB"))
        print(f"[*] Installing Post-Processor to: {dest_post}")
        print(f"    -> Successfully installed.")

    print("\n==================================================")
    print(" OkumaCAM Installation Completed Successfully!")
    print("==================================================")
    print("\nWorkbench components:")
    print(" - FreeCAD Workbench: OkumaCAM (Contour Pocket, Contour Surfacing, Settings, Export)")
    print(" - CAM Post-Processor: OkumaOSP (selectable in CAM Job Post-Process dialog)")
    print(" - Macro Library: TOOLCHK.LIB (installed for reference)")
    return 0

if __name__ == "__main__":
    sys.exit(install())
