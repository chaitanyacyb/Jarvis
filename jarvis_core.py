"""
JARVIS Core v5 — robust startup, voice-first, auto-speaks all replies
"""

import os, sys, json, time, datetime, threading, webbrowser
import subprocess, random, re
from pathlib import Path

# ── Flask ─────────────────────────────────────────────────────────────────────
from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit

# ── Speech output (TTS) ───────────────────────────────────────────────────────
TTS_OK = False
try:
    import pyttsx3
    _tts = pyttsx3.init()
    _voices = _tts.getProperty("voices")
    # pick best voice
    for _v in _voices:
        if any(x in _v.name.lower() for x in ("zira", "david", "hazel", "english", "mark")):
            _tts.setProperty("voice", _v.id)
            break
    _tts.setProperty("rate",   160)
    _tts.setProperty("volume", 1.0)
    TTS_OK = True
except Exception as e:
    print(f"[WARN] TTS unavailable: {e}")

# ── Speech recognition ────────────────────────────────────────────────────────
SR_OK = False
try:
    import speech_recognition as sr
    _rec = sr.Recognizer()
    _rec.pause_threshold          = 0.8
    _rec.energy_threshold         = 300
    _rec.dynamic_energy_threshold = True
    SR_OK = True
except Exception as e:
    print(f"[WARN] Speech recognition unavailable: {e}")

# ── AI ────────────────────────────────────────────────────────────────────────
import requests as _http

# ── Misc ──────────────────────────────────────────────────────────────────────
try:
    import wikipedia as _wiki
    WIKI_OK = True
except Exception:
    WIKI_OK = False

try:
    import pyautogui as _pag
    PAG_OK = True
except Exception:
    PAG_OK = False

# ── Local modules ─────────────────────────────────────────────────────────────
try:
    from alarm import set_alarm, list_alarms, clear_alarms
    ALARM_OK = True
except Exception:
    ALARM_OK = False

try:
    from Translator import translate_text, parse_lang
    TRANS_OK = True
except Exception:
    TRANS_OK = False

# ─────────────────────────────────────────────────────────────────────────────
app      = Flask(__name__)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="threading")

BASE_DIR      = Path(__file__).parent
TASKS_FILE    = BASE_DIR / "tasks.txt"
REMEMBER_FILE = BASE_DIR / "remember.txt"

# ─────────────────────────────────────────────────────────────────────────────
# TTS — dedicated thread so speech never blocks the server
# ─────────────────────────────────────────────────────────────────────────────
import queue as _queue
_tts_q = _queue.Queue()

def _tts_worker():
    while True:
        text = _tts_q.get()
        if not TTS_OK or not text:
            continue
        try:
            _tts.say(text)
            _tts.runAndWait()
        except Exception:
            pass

threading.Thread(target=_tts_worker, daemon=True).start()

def speak(text: str, broadcast: bool = True):
    """Speak text aloud and push it to the UI."""
    # strip symbols that sound weird when read
    clean = re.sub(r"[*_`#\[\]()\→↓↑•]", "", text).strip()
    _tts_q.put(clean)
    if broadcast:
        socketio.emit("jarvis_speak", {"text": text})

# ─────────────────────────────────────────────────────────────────────────────
# SPEECH RECOGNITION
# ─────────────────────────────────────────────────────────────────────────────
continuous_mode = False

def listen_once(timeout: int = 7) -> str:
    if not SR_OK:
        return ""
    try:
        with sr.Microphone() as source:
            _rec.adjust_for_ambient_noise(source, duration=0.2)
            audio = _rec.listen(source, timeout=timeout, phrase_time_limit=10)
        return _rec.recognize_google(audio, language="en-in").lower()
    except Exception:
        return ""

# ─────────────────────────────────────────────────────────────────────────────
# OLLAMA / AI
# ─────────────────────────────────────────────────────────────────────────────
OLLAMA_URL   = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"

SYSTEM_PROMPT = (
    "You are JARVIS, a friendly and smart personal AI voice assistant. "
    "IMPORTANT: Keep every answer to 1-3 short sentences because it will be spoken aloud. "
    "No bullet points. No markdown. Plain conversational English. "
    "Always address the user as 'sir'."
)

def ask_ai(prompt: str) -> str:
    # Ollama first
    try:
        r = _http.post(
            OLLAMA_URL,
            json={"model": OLLAMA_MODEL, "prompt": prompt,
                  "system": SYSTEM_PROMPT, "stream": False},
            timeout=25
        )
        if r.status_code == 200:
            ans = r.json().get("response", "").strip()
            if ans:
                return ans
    except Exception:
        pass

    # OpenAI fallback
    key = os.getenv("OPENAI_API_KEY", "")
    if key:
        try:
            r = _http.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {key}",
                         "Content-Type": "application/json"},
                json={"model": "gpt-3.5-turbo",
                      "messages": [{"role": "system", "content": SYSTEM_PROMPT},
                                   {"role": "user",   "content": prompt}],
                      "max_tokens": 120},
                timeout=15
            )
            if r.status_code == 200:
                return r.json()["choices"][0]["message"]["content"].strip()
        except Exception:
            pass

    return ("I'm sorry sir, my AI brain is offline. "
            "Please run 'ollama serve' and make sure llama3.2 is pulled.")

# ─────────────────────────────────────────────────────────────────────────────
# COMMAND PROCESSOR
# ─────────────────────────────────────────────────────────────────────────────
def process(query: str) -> dict:
    q = query.lower().strip()
    out = {"reply": "", "action": "speak", "data": {}}

    def R(text, action="speak", data=None):
        out["reply"]  = text
        out["action"] = action
        out["data"]   = data or {}

    # Greetings
    if any(x in q for x in ["hello", "hi jarvis", "hey jarvis", "wake up"]):
        h = datetime.datetime.now().hour
        g = "Good morning" if h < 12 else ("Good afternoon" if h < 18 else "Good evening")
        R(f"{g} sir! I'm online and ready. What can I do for you?")

    elif "how are you" in q:
        R("All systems running perfectly, sir.")

    elif any(x in q for x in ["thank you", "thanks"]):
        R("Always at your service, sir.")

    # Time & date
    elif any(x in q for x in ["what time", "current time", "the time"]):
        t = datetime.datetime.now().strftime("%I:%M %p")
        R(f"The time is {t}, sir.")

    elif any(x in q for x in ["what date", "today's date", "what day", "which day"]):
        d = datetime.datetime.now().strftime("%A, %B %d, %Y")
        R(f"Today is {d}, sir.")

    # Wikipedia
    elif "wikipedia" in q:
        topic = re.sub(r"(wikipedia|jarvis|search|about)", "", q).strip()
        if topic and WIKI_OK:
            try:
                s = _wiki.summary(topic, sentences=2, auto_suggest=True)
                R(f"According to Wikipedia: {s}", "wiki")
            except _wiki.DisambiguationError as e:
                R(f"Multiple results found, sir. Did you mean: {', '.join(e.options[:3])}?")
            except Exception:
                R(ask_ai(f"Tell me briefly about {topic}"))
        else:
            R(ask_ai(q))

    # Weather
    elif any(x in q for x in ["weather", "temperature", "how hot", "how cold"]):
        city = re.sub(r"(weather|temperature|in|jarvis|what is|how is|the|today)", "", q).strip()
        city = city.title() if city else "Hyderabad"
        R(ask_ai(f"What is the typical weather like in {city}? One spoken sentence."))

    # Open app or website
    elif q.startswith("open ") or "launch " in q:
        target = re.sub(r"(open|launch|jarvis)", "", q).strip()
        SITES = {
            "youtube":  "https://youtube.com",
            "google":   "https://google.com",
            "gmail":    "https://gmail.com",
            "github":   "https://github.com",
            "reddit":   "https://reddit.com",
            "twitter":  "https://twitter.com",
            "x":        "https://x.com",
            "linkedin": "https://linkedin.com",
            "netflix":  "https://netflix.com",
            "chatgpt":  "https://chat.openai.com",
            "spotify":  "https://open.spotify.com",
            "whatsapp": "https://web.whatsapp.com",
            "maps":     "https://maps.google.com",
        }
        APPS = {
            "notepad":      "notepad",
            "calculator":   "calc",
            "paint":        "mspaint",
            "cmd":          "cmd",
            "terminal":     "cmd",
            "explorer":     "explorer",
            "task manager": "taskmgr",
        }
        if target in SITES:
            webbrowser.open(SITES[target])
            R(f"Opening {target} for you, sir.")
        elif target in APPS:
            try:
                subprocess.Popen(APPS[target])
            except Exception:
                os.system(f"start {APPS[target]}")
            R(f"Launching {target}, sir.")
        elif any(x in target for x in [".com", ".org", ".net", ".io", ".in"]):
            url = target if target.startswith("http") else f"https://{target}"
            webbrowser.open(url)
            R(f"Opening {target}, sir.")
        else:
            if PAG_OK:
                try:
                    _pag.hotkey("win"); time.sleep(0.5)
                    _pag.typewrite(target, interval=0.05)
                    time.sleep(1); _pag.press("enter")
                except Exception:
                    pass
            R(f"Searching for {target} on your system, sir.")

    # Screenshot
    elif "screenshot" in q:
        if PAG_OK:
            p = BASE_DIR / f"screenshot_{int(time.time())}.png"
            _pag.screenshot().save(str(p))
            R(f"Screenshot saved as {p.name}, sir.")
        else:
            R("Screenshot module not available, sir.")

    # Volume
    elif any(x in q for x in ["volume up", "turn up the volume", "louder"]):
        if PAG_OK:
            for _ in range(5): _pag.press("volumeup")
        R("Volume increased, sir.")
    elif any(x in q for x in ["volume down", "turn down the volume", "quieter"]):
        if PAG_OK:
            for _ in range(5): _pag.press("volumedown")
        R("Volume decreased, sir.")
    elif "mute" in q:
        if PAG_OK: _pag.press("volumemute")
        R("Audio muted, sir.")

    # Tasks
    elif any(x in q for x in ["show task", "my task", "show schedule", "my schedule"]):
        tasks = TASKS_FILE.read_text().strip() if TASKS_FILE.exists() else ""
        R("Here are your tasks, sir." if tasks else "No tasks saved yet, sir.",
          "show_tasks", {"tasks": tasks or "Nothing scheduled."})

    elif any(x in q for x in ["add task", "new task"]):
        task = re.sub(r"(add task|new task|jarvis)", "", q).strip()
        if task:
            with open(TASKS_FILE, "a") as f:
                f.write(f"• {task}\n")
            R(f"Task added: {task}, sir.")
        else:
            R("What task should I add, sir?")

    # Memory
    elif "remember that" in q:
        memo = re.sub(r"(remember that|jarvis)", "", q).strip()
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
        with open(REMEMBER_FILE, "a") as f:
            f.write(f"[{ts}] {memo}\n")
        R(f"Got it sir, I'll remember that {memo}.")

    elif any(x in q for x in ["what do you remember", "recall", "what did you remember"]):
        memos = REMEMBER_FILE.read_text().strip() if REMEMBER_FILE.exists() else ""
        R(memos if memos else "Nothing in memory yet, sir.",
          "show_memory", {"memory": memos or "Memory empty."})

    # Alarms
    elif any(x in q for x in ["set alarm", "set an alarm", "wake me up"]):
        nums = re.findall(r"\d+", q)
        if len(nums) >= 2 and ALARM_OK:
            R(set_alarm(int(nums[0]), int(nums[1]), "Alarm"))
        elif len(nums) == 1 and ALARM_OK:
            R(set_alarm(int(nums[0]), 0, "Alarm"))
        else:
            R("Please say the time clearly, sir. For example: set alarm at 7 30.")

    elif any(x in q for x in ["list alarm", "show alarm", "my alarm"]):
        R(list_alarms() if ALARM_OK else "Alarm module unavailable, sir.")

    elif any(x in q for x in ["clear alarm", "delete alarm", "cancel alarm"]):
        R(clear_alarms() if ALARM_OK else "Alarm module unavailable, sir.")

    # Translation
    elif "translate" in q:
        lang = parse_lang(q) if TRANS_OK else "es"
        text = re.sub(
            r"(translate|jarvis|to spanish|to french|to hindi|to german|to tamil|"
            r"to arabic|to chinese|to japanese|to korean|to russian|to telugu|"
            r"to portuguese|to italian|to dutch|to turkish)", "", q).strip()
        if text and TRANS_OK:
            res = translate_text(text, lang)
            R(f"Translation: {res['translated']}" if res["ok"] else ask_ai(f"Translate: {text}"))
        else:
            R(ask_ai(q))

    # Jokes
    elif any(x in q for x in ["joke", "make me laugh", "funny"]):
        jokes = [
            "Why do programmers prefer dark mode? Because light attracts bugs, sir.",
            "I told my computer I needed a break. Now it won't stop sending vacation ads.",
            "Why did the JavaScript developer wear glasses? Because he couldn't C sharp.",
            "There are only 10 types of people — those who understand binary, and those who don't.",
            "Why do Java developers wear glasses? Because they don't C.",
        ]
        R(random.choice(jokes))

    # Calculations
    elif any(x in q for x in ["calculate", "compute", "solve", "what is"]):
        expr = re.sub(r"(calculate|compute|solve|what is|jarvis)", "", q).strip()
        expr = (expr.replace("plus", "+").replace("minus", "-")
                    .replace("times", "*").replace("multiplied by", "*")
                    .replace("divided by", "/").replace("x", "*"))
        try:
            safe = re.sub(r"[^0-9+\-*/().\s]", "", expr).strip()
            if safe:
                ans = eval(safe)
                R(f"The answer is {ans}, sir.")
            else:
                R(ask_ai(q))
        except Exception:
            R(ask_ai(q))

    # Speed test
    elif any(x in q for x in ["internet speed", "wifi speed", "speed test", "network speed"]):
        R("Running speed test now, sir. Give me a moment.", "speedtest")

    # News
    elif "news" in q:
        webbrowser.open("https://news.google.com")
        R("Opening the latest news for you, sir.")

    # Search
    elif any(x in q for x in ["search", "google", "look up"]):
        term = re.sub(r"(search|google|look up|for|jarvis)", "", q).strip()
        if term:
            webbrowser.open(f"https://google.com/search?q={term.replace(' ', '+')}")
            R(f"Searching Google for {term}, sir.")
        else:
            webbrowser.open("https://google.com")
            R("Opening Google, sir.")

    # Goodbye
    elif any(x in q for x in ["goodbye", "bye", "stop jarvis", "shut down jarvis"]):
        R("Goodbye sir. Have a great day.", "shutdown")

    # AI fallback
    else:
        R(ask_ai(q), "ai_response")

    return out

# ─────────────────────────────────────────────────────────────────────────────
# CONTINUOUS LISTEN
# ─────────────────────────────────────────────────────────────────────────────
def _continuous_loop():
    global continuous_mode
    while continuous_mode:
        socketio.emit("listening_state", {"listening": True})
        q = listen_once(timeout=7)
        socketio.emit("listening_state", {"listening": False})
        if q:
            socketio.emit("user_input", {"text": q})
            result = process(q)
            speak(result["reply"])
            socketio.emit("jarvis_response", result)
        time.sleep(0.3)

# ─────────────────────────────────────────────────────────────────────────────
# ROUTES
# ─────────────────────────────────────────────────────────────────────────────
@app.route("/api/command", methods=["POST"])
def route_command():
    q = (request.json or {}).get("query", "").strip()
    if not q:
        return jsonify({"reply": "I didn't catch that, sir.", "action": "speak", "data": {}})
    result = process(q)
    speak(result["reply"])
    return jsonify(result)

@app.route("/api/listen", methods=["POST"])
def route_listen():
    if not SR_OK:
        return jsonify({"heard": "", "reply": "Microphone module not installed, sir.",
                        "action": "speak", "data": {}})
    socketio.emit("listening_state", {"listening": True})
    q = listen_once()
    socketio.emit("listening_state", {"listening": False})
    if q:
        result = process(q)
        speak(result["reply"])
        return jsonify({"heard": q, **result})
    msg = "I didn't catch that, sir. Could you speak again?"
    speak(msg)
    return jsonify({"heard": "", "reply": msg, "action": "speak", "data": {}})

@app.route("/api/continuous", methods=["POST"])
def route_continuous():
    global continuous_mode
    continuous_mode = (request.json or {}).get("active", False)
    if continuous_mode:
        threading.Thread(target=_continuous_loop, daemon=True).start()
        speak("Always-on listening enabled, sir.")
    else:
        speak("Continuous listening off, sir.")
    return jsonify({"active": continuous_mode})

@app.route("/api/speedtest", methods=["GET"])
def route_speedtest():
    try:
        import speedtest as _st
        s = _st.Speedtest(); s.get_best_server()
        dl = round(s.download() / 1e6, 2)
        ul = round(s.upload()   / 1e6, 2)
        pi = round(s.results.ping, 1)
        speak(f"Speed test done sir. Download {dl} megabits, upload {ul} megabits, ping {pi} milliseconds.")
        return jsonify({"download": dl, "upload": ul, "ping": pi})
    except Exception as e:
        return jsonify({"error": str(e)})

@app.route("/api/tasks", methods=["GET"])
def route_get_tasks():
    return jsonify({"tasks": TASKS_FILE.read_text().strip() if TASKS_FILE.exists() else ""})

@app.route("/api/tasks", methods=["POST"])
def route_save_tasks():
    TASKS_FILE.write_text((request.json or {}).get("tasks", ""))
    return jsonify({"ok": True})

@app.route("/api/status", methods=["GET"])
def route_status():
    ollama_ok = False
    try:
        r = _http.get("http://localhost:11434/api/tags", timeout=2)
        ollama_ok = r.status_code == 200
    except Exception:
        pass
    return jsonify({
        "status":             "online",
        "tts":                TTS_OK,
        "speech_recognition": SR_OK,
        "ollama":             ollama_ok,
        "model":              OLLAMA_MODEL,
        "alarm_module":       ALARM_OK,
        "translator_module":  TRANS_OK,
    })

@socketio.on("connect")
def on_connect():
    msg = "JARVIS online. All systems operational, sir."
    emit("jarvis_speak", {"text": msg})
    speak(msg, broadcast=False)

# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("[JARVIS] Core v5 starting on http://127.0.0.1:5001")
    socketio.run(app, host="127.0.0.1", port=5001, debug=False, use_reloader=False)
