<div align="center">

# 🤖 JARVIS — AI Desktop Assistant

**Just A Rather Very Intelligent System**

*A fully voice-driven, dark-themed desktop AI assistant with a beautiful HUD interface,
local AI via Ollama, and a Python/Flask backend.*

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue?logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-black?logo=flask)](https://flask.palletsprojects.com)
[![Ollama](https://img.shields.io/badge/AI-Ollama%20%2B%20Llama3.2-orange)](https://ollama.com)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey)]()

</div>

---

## ✨ What is JARVIS?

JARVIS is a **free, open-source, voice-powered AI assistant** that runs entirely on your desktop. Inspired by Iron Man's JARVIS, it lets you control your computer, get AI answers, translate languages, manage tasks, and much more — all by just speaking.

> **No subscriptions. No cloud required. Everything runs locally.**

---

## 🚀 Quick Start

### Step 1 — Clone the repo

```bash
git clone https://github.com/your-username/jarvis-enhanced.git
cd jarvis-enhanced
```

### Step 2 — Install Python dependencies

```bash
pip install -r requirements.txt
```

> **Windows PyAudio issue?** Download the wheel from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) and install manually:
> ```bash
> pip install PyAudio-0.2.14-cp311-cp311-win_amd64.whl
> ```

### Step 3 — Install Ollama (free local AI)

1. Download from [ollama.com](https://ollama.com) and install
2. Pull the AI model (done once, ~2 GB):
   ```bash
   ollama pull llama3.2
   ```

> **No Ollama?** Set your `OPENAI_API_KEY` environment variable and JARVIS uses GPT-3.5 as fallback.

### Step 4 — Create a desktop shortcut

```bash
python create_shortcut.py
```

Works on **Windows**, **macOS**, and **Linux**. Places a `JARVIS` icon on your Desktop.

### Step 5 — Launch

```
Double-click  JARVIS.lnk         ← Windows shortcut
  — or —
python launch_jarvis.py           ← Any platform
  — or —
Double-click  LAUNCH_JARVIS.bat   ← Windows batch file
```

JARVIS auto-installs any missing packages, starts the Flask backend, and opens the HUD window.

---

## 🗂 File Structure

```
jarvis-enhanced/
├── jarvis_core.py        ← Flask backend + command router + AI logic
├── jarvis_ui.html        ← Dark HUD frontend (Socket.IO, JavaScript)
├── launch_jarvis.py      ← Self-healing launcher (installs, starts, opens)
├── LAUNCH_JARVIS.bat     ← Windows double-click launcher
├── create_shortcut.py    ← Desktop icon creator (Win / Mac / Linux)
├── alarm.py              ← Multi-alarm manager (JSON-backed, TTS alerts)
├── GreetMe.py            ← Time-aware greeting module
├── Translator.py         ← Free translation (deep-translator, 15+ langs)
├── Dictapp.py            ← Open/close apps and websites by voice
├── requirements.txt      ← All Python dependencies
├── tasks.txt             ← Saved tasks (auto-created on first use)
├── remember.txt          ← Memory entries (auto-created)
└── alarms.json           ← Saved alarms (auto-created)
```

---

## 🎙 Voice Commands

### Information
| Command | What it does |
|---------|-------------|
| `"What time is it?"` | Current time |
| `"What's today's date?"` | Today's date |
| `"Wikipedia artificial intelligence"` | Wikipedia summary |
| `"Weather in Mumbai"` | Weather info via AI |
| `"Calculate 25 times 4"` | Math result |
| `"Translate hello to Hindi"` | Translation |
| `"News"` | Opens Google News |

### System Control
| Command | What it does |
|---------|-------------|
| `"Open YouTube"` | Opens in browser |
| `"Open Notepad"` | Launches app |
| `"Screenshot"` | Saves a screenshot |
| `"Volume up / down / mute"` | Media key control |
| `"Internet speed"` | Runs speed test |
| `"Close 2 tabs"` | Closes browser tabs |

### Memory & Tasks
| Command | What it does |
|---------|-------------|
| `"Remember that I have a meeting at 3pm"` | Saves note |
| `"What do you remember?"` | Recalls all notes |
| `"Add task review the report"` | Adds a task |
| `"Show my schedule"` | Displays tasks |
| `"Set alarm 7 30 morning standup"` | Sets alarm |
| `"List alarms"` | Shows active alarms |

### General AI
Anything not matched above goes to the AI (Ollama / GPT-3.5):
```
"Explain quantum computing"
"Write a Python function to sort a list"
"What is the capital of Brazil?"
"Give me 5 productivity tips"
```

---

## 🛠 Tech Stack

| Category | Technologies |
|----------|-------------|
| **Backend** | Python 3.10+, Flask 3.0, Flask-SocketIO, Eventlet |
| **Voice Input** | SpeechRecognition, PyAudio |
| **Text-to-Speech** | pyttsx3 |
| **AI / NLP** | Ollama + Llama3.2 (local), OpenAI GPT-3.5 (fallback), Wikipedia API |
| **Translation** | deep-translator (Google Translate, no API key) |
| **Automation** | pyautogui, webbrowser, subprocess |
| **Notifications** | plyer |
| **Audio Playback** | pygame |
| **Frontend** | HTML5, CSS3, JavaScript, Socket.IO |
| **Desktop Window** | pywebview (falls back to browser) |
| **Data Storage** | JSON (alarms), plain text (tasks, memory) |
| **Speed Test** | speedtest-cli |
| **Windows shortcuts** | winshell, pywin32 |

---

## 🖥 UI Guide

```
┌─────────────────────────────────────────────────┐
│  JARVIS  [● ONLINE]                  HH:MM:SS   │  ← Header
├──────────┬──────────────────────┬───────────────┤
│ Quick    │    Arc Reactor       │  System       │
│ Commands │  (click = listen)    │  Status       │
│ sidebar  │                      │  AI backend   │
│          │  Conversation log    │  Quick chips  │
│          │                      │  Last heard   │
├──────────┴──────────────────────┴───────────────┤
│  [🎙]  [ Type a command... ]  [SEND] [◉ ALWAYS] │  ← Footer
└─────────────────────────────────────────────────┘
```

- **Arc Reactor** — click to trigger a single voice listen
- **🎙 mic button** — same as clicking the reactor
- **◉ ALWAYS ON** — enables continuous hands-free listening
- **Sidebar** — one-click quick commands
- **Quick chips** (right panel) — example AI prompts

---

## ➕ Adding Custom Commands

Edit `jarvis_core.py` inside the `process_command()` function:

```python
elif "my custom phrase" in q:
    result["reply"] = "Custom response!"
    # optionally: webbrowser.open("https://..."), os.system("..."), etc.
```

Restart the backend after editing. That's it.

---

## 🔧 Troubleshooting

| Problem | Fix |
|---------|-----|
| **"Backend offline"** in UI | Run `python jarvis_core.py` manually to see errors |
| **Microphone not working** | Windows → Settings → Privacy → Microphone → allow access. Check PyAudio install. |
| **AI not responding** | Run `ollama serve` + `ollama pull llama3.2` in terminal. Or set `OPENAI_API_KEY`. |
| **pywebview not found** | `pip install pywebview` then relaunch. Falls back to browser anyway. |
| **PyAudio install fails** | Download the `.whl` file for your Python version from [here](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) |

---

## 🆚 What's New vs Original JARVIS

| Feature | Original | This Version |
|---------|----------|--------------|
| UI | Terminal only | Dark desktop HUD |
| AI answers | None | Ollama (local, free) |
| Voice | One-shot | Single + Always-On mode |
| Desktop icon | No | Yes (one script) |
| Alarm | Text-file hack | JSON multi-alarm system |
| Translation | googletrans (broken) | deep-translator (works) |
| Tasks | Plain text | Full CRUD in UI |
| Memory | remember.txt | Timestamped entries |
| Speed test | Terminal output | Displayed in chat |

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

<div align="center">

**Built with ❤️ and Python**

*"Sometimes you gotta run before you can walk." — Tony Stark*

</div>
