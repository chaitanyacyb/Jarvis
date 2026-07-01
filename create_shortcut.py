"""
create_shortcut.py
Run once to place a JARVIS desktop icon on Windows.
Usage:  python create_shortcut.py
"""

import sys
import os
from pathlib import Path

def create_windows_shortcut():
    try:
        import winshell          # pip install winshell
        import win32com.client   # pip install pywin32
    except ImportError:
        print("[!] Installing winshell and pywin32 ...")
        os.system(f"{sys.executable} -m pip install winshell pywin32 --quiet")
        import winshell
        import win32com.client

    desktop    = winshell.desktop()
    target     = str(Path(__file__).parent / "LAUNCH_JARVIS.bat")
    icon_path  = str(Path(__file__).parent / "jarvis_icon.ico")   # see note below
    shortcut   = os.path.join(desktop, "JARVIS.lnk")

    shell = win32com.client.Dispatch("WScript.Shell")
    lnk   = shell.CreateShortCut(shortcut)
    lnk.Targetpath       = target
    lnk.WorkingDirectory = str(Path(__file__).parent)
    lnk.Description      = "JARVIS Enhanced AI Assistant"
    if os.path.exists(icon_path):
        lnk.IconLocation = icon_path
    lnk.save()
    print(f"[✓] Shortcut created on Desktop: {shortcut}")
    print("    Double-click JARVIS.lnk to launch!")

def create_linux_shortcut():
    home = Path.home()
    desktop = home / "Desktop"
    desktop.mkdir(exist_ok=True)
    launcher_path = Path(__file__).parent / "launch_jarvis.py"
    entry = f"""[Desktop Entry]
Type=Application
Name=JARVIS
Comment=Enhanced AI Assistant
Exec=python3 {launcher_path}
Icon={Path(__file__).parent}/jarvis_icon.png
Terminal=false
Categories=Utility;
"""
    shortcut = desktop / "JARVIS.desktop"
    shortcut.write_text(entry)
    shortcut.chmod(0o755)
    print(f"[✓] Launcher created: {shortcut}")

def create_mac_shortcut():
    app_dir = Path.home() / "Applications" / "JARVIS.app" / "Contents" / "MacOS"
    app_dir.mkdir(parents=True, exist_ok=True)
    launcher_path = Path(__file__).parent / "launch_jarvis.py"
    script = f"""#!/bin/bash
cd "{Path(__file__).parent}"
python3 "{launcher_path}"
"""
    exe = app_dir / "JARVIS"
    exe.write_text(script)
    exe.chmod(0o755)
    print(f"[✓] Mac app bundle created: {app_dir.parent.parent}")

if __name__ == "__main__":
    if sys.platform == "win32":
        create_windows_shortcut()
    elif sys.platform == "darwin":
        create_mac_shortcut()
    else:
        create_linux_shortcut()
