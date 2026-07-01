"""
JARVIS Launcher v5 — fully self-healing
1. Auto-installs every missing package
2. Starts jarvis_core.py in background
3. Waits for it to be ready
4. Opens the UI (pywebview window, or browser fallback)
"""

import sys
import os
import time
import subprocess
import webbrowser
import urllib.request
from pathlib import Path

BASE_DIR  = Path(__file__).parent
CORE_FILE = BASE_DIR / "jarvis_core.py"
UI_FILE   = BASE_DIR / "jarvis_ui.html"

# ─────────────────────────────────────────────────────────────────────────────
# STEP 1 — Auto-install missing packages
# ─────────────────────────────────────────────────────────────────────────────
PACKAGES = [
    ("flask",            "flask"),
    ("flask_cors",       "flask-cors"),
    ("flask_socketio",   "flask-socketio"),
    ("engineio",         "python-engineio"),
    ("socketio",         "python-socketio"),
    ("pyttsx3",          "pyttsx3"),
    ("speech_recognition","SpeechRecognition"),
    ("pyaudio",          "PyAudio"),
    ("pyautogui",        "pyautogui"),
    ("wikipedia",        "wikipedia"),
    ("plyer",            "plyer"),
    ("requests",         "requests"),
    ("deep_translator",  "deep-translator"),
]

def pip_install(pkg_name):
    subprocess.run(
        [sys.executable, "-m", "pip", "install", pkg_name, "--quiet", "--exists-action", "i"],
        check=False
    )

print("  Checking packages...")
for import_name, pip_name in PACKAGES:
    try:
        __import__(import_name)
    except ImportError:
        print(f"  Installing {pip_name}...")
        pip_install(pip_name)

# pywebview check
try:
    import webview
    HAS_WEBVIEW = True
except ImportError:
    print("  Installing pywebview...")
    pip_install("pywebview")
    try:
        import webview
        HAS_WEBVIEW = True
    except ImportError:
        HAS_WEBVIEW = False

print("  Packages OK.")

# ─────────────────────────────────────────────────────────────────────────────
# STEP 2 — Start backend
# ─────────────────────────────────────────────────────────────────────────────
def start_backend():
    kwargs = {"cwd": str(BASE_DIR)}
    if sys.platform == "win32":
        # CREATE_NO_WINDOW = 0x08000000  — no console popup
        kwargs["creationflags"] = 0x08000000
    proc = subprocess.Popen(
        [sys.executable, str(CORE_FILE)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        **kwargs
    )
    return proc

# ─────────────────────────────────────────────────────────────────────────────
# STEP 3 — Wait for backend to be ready
# ─────────────────────────────────────────────────────────────────────────────
def wait_for_backend(proc, timeout=30):
    print("  Waiting for backend", end="", flush=True)
    deadline = time.time() + timeout
    while time.time() < deadline:
        # check backend didn't crash
        if proc.poll() is not None:
            print("\n  [ERROR] jarvis_core.py crashed on startup!")
            print("  Try running it manually to see the error:")
            print(f"  python \"{CORE_FILE}\"")
            input("\n  Press Enter to exit...")
            sys.exit(1)
        try:
            urllib.request.urlopen("http://127.0.0.1:5001/api/status", timeout=1)
            print(" ready!")
            return True
        except Exception:
            print(".", end="", flush=True)
            time.sleep(0.5)
    print("\n  Backend slow — opening UI anyway...")
    return False

# ─────────────────────────────────────────────────────────────────────────────
# STEP 4 — Open UI window
# ─────────────────────────────────────────────────────────────────────────────
def open_window():
    if HAS_WEBVIEW:
        try:
            import webview
            w = webview.create_window(
                title="JARVIS",
                url=UI_FILE.as_uri(),
                width=1200,
                height=760,
                min_size=(900, 580),
                background_color="#0f0f11",
            )
            webview.start(debug=False)
            return
        except Exception as e:
            print(f"  pywebview failed ({e}), falling back to browser...")

    # Fallback — open in default browser
    webbrowser.open(UI_FILE.as_uri())
    print("  Opened in browser. Keep this window open.")
    try:
        while True:
            time.sleep(30)
    except KeyboardInterrupt:
        pass

# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print()
    print("  ╔══════════════════════════════╗")
    print("  ║   JARVIS — AI Assistant      ║")
    print("  ╚══════════════════════════════╝")
    print()

    print("  Starting backend...")
    proc = start_backend()
    wait_for_backend(proc)

    print("  Launching UI...")
    open_window()
