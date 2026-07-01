"""
Dictapp.py — app/website open & close helper for JARVIS
"""
import os
import subprocess
import webbrowser
import pyautogui
from time import sleep

SITES = {
    "youtube":   "https://youtube.com",
    "google":    "https://google.com",
    "gmail":     "https://gmail.com",
    "github":    "https://github.com",
    "reddit":    "https://reddit.com",
    "twitter":   "https://twitter.com",
    "netflix":   "https://netflix.com",
    "linkedin":  "https://linkedin.com",
    "spotify":   "https://open.spotify.com",
    "chatgpt":   "https://chat.openai.com",
    "wikipedia": "https://wikipedia.org",
}

APPS = {
    "notepad":        "notepad",
    "calculator":     "calc",
    "paint":          "mspaint",
    "cmd":            "cmd",
    "terminal":       "cmd",
    "explorer":       "explorer",
    "task manager":   "taskmgr",
    "word":           "winword",
    "excel":          "excel",
    "powerpoint":     "powerpnt",
    "vscode":         "code",
    "chrome":         "chrome",
}

def openappweb(query: str) -> str:
    q = query.lower().replace("open","").replace("jarvis","").replace("launch","").strip()
    for name, url in SITES.items():
        if name in q:
            webbrowser.open(url)
            return f"Opening {name}."
    for name, cmd in APPS.items():
        if name in q:
            try:
                subprocess.Popen(cmd)
            except Exception:
                os.system(f"start {cmd}")
            return f"Launching {name}."
    if ".com" in q or ".org" in q or ".net" in q or ".io" in q:
        url = q if q.startswith("http") else f"https://{q}"
        webbrowser.open(url)
        return f"Opening {q}."
    return f"I'm not sure how to open '{q}'."

def closeappweb(query: str) -> str:
    q = query.lower()
    # Close browser tabs
    import re
    match = re.search(r'(\d+)\s*tab', q)
    n = int(match.group(1)) if match else 1
    for _ in range(n):
        pyautogui.hotkey("ctrl", "w")
        sleep(0.3)
    return f"Closed {n} tab(s)."
