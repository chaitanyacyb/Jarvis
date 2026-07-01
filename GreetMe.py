"""
GreetMe.py — time-aware greeting for JARVIS
"""
import datetime
import pyttsx3

_engine = pyttsx3.init()
_engine.setProperty("rate", 165)

def _speak(text):
    _engine.say(text)
    _engine.runAndWait()

def greetMe(name: str = "sir") -> str:
    hour = datetime.datetime.now().hour
    if hour < 12:
        part = "Good morning"
    elif hour < 18:
        part = "Good afternoon"
    else:
        part = "Good evening"
    msg = f"{part}, {name}. JARVIS online and ready."
    _speak(msg)
    return msg

if __name__ == "__main__":
    print(greetMe())
