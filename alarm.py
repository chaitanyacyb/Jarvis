"""
alarm.py — JARVIS Alarm Manager
Supports multiple simultaneous alarms stored as JSON.
Called by jarvis_core.py via set_alarm() / list_alarms().
"""

import json
import datetime
import threading
import time
import os
from pathlib import Path
import pyttsx3

ALARM_FILE = Path(__file__).parent / "alarms.json"

# ── TTS ───────────────────────────────────────────────────────────────────────
_engine = pyttsx3.init()
_engine.setProperty("rate", 165)

def _speak(text):
    _engine.say(text)
    _engine.runAndWait()

# ── Alarm store ───────────────────────────────────────────────────────────────
def _load() -> list:
    if ALARM_FILE.exists():
        try:
            return json.loads(ALARM_FILE.read_text())
        except Exception:
            return []
    return []

def _save(alarms: list):
    ALARM_FILE.write_text(json.dumps(alarms, indent=2))

# ── Public API ────────────────────────────────────────────────────────────────
def set_alarm(hour: int, minute: int, label: str = "Alarm") -> str:
    """Register a new alarm and start its watcher thread."""
    alarms = _load()
    alarm = {"hour": hour, "minute": minute, "label": label, "fired": False}
    alarms.append(alarm)
    _save(alarms)
    threading.Thread(target=_watch, args=(alarm,), daemon=True).start()
    return f"Alarm set for {hour:02d}:{minute:02d} — {label}"

def list_alarms() -> str:
    alarms = _load()
    if not alarms:
        return "No alarms set."
    lines = [f"• {a['hour']:02d}:{a['minute']:02d} — {a['label']}" for a in alarms]
    return "\n".join(lines)

def clear_alarms():
    _save([])
    return "All alarms cleared."

# ── Watcher ───────────────────────────────────────────────────────────────────
def _watch(alarm: dict):
    target = datetime.time(alarm["hour"], alarm["minute"])
    while True:
        now = datetime.datetime.now().time()
        if now.hour == target.hour and now.minute == target.minute:
            print(f"[ALARM] {alarm['label']} ringing!")
            _speak(f"Sir, alarm ringing. {alarm['label']}")
            # Try to play a sound if available
            sound = Path(__file__).parent / "alarm_sound.mp3"
            if sound.exists():
                try:
                    import pygame
                    pygame.mixer.init()
                    pygame.mixer.music.load(str(sound))
                    pygame.mixer.music.play()
                    time.sleep(30)
                    pygame.mixer.music.stop()
                except Exception:
                    pass
            break
        time.sleep(20)

# ── Start watchers for any saved alarms at import ────────────────────────────
def _resume_saved_alarms():
    for alarm in _load():
        if not alarm.get("fired"):
            threading.Thread(target=_watch, args=(alarm,), daemon=True).start()

_resume_saved_alarms()

if __name__ == "__main__":
    print(set_alarm(7, 30, "Morning standup"))
    print(list_alarms())
