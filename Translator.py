"""
Translator.py — language translation helper for JARVIS
Uses deep-translator (free, no API key) with gtts for audio.
"""
from __future__ import annotations

def translate_text(text: str, dest_lang: str = "es") -> dict:
    """
    Translate text to dest_lang.
    Returns {"original": ..., "translated": ..., "lang": ...}
    """
    try:
        from deep_translator import GoogleTranslator
        translated = GoogleTranslator(source="auto", target=dest_lang).translate(text)
        return {"original": text, "translated": translated, "lang": dest_lang, "ok": True}
    except Exception as e:
        return {"original": text, "translated": "", "lang": dest_lang, "ok": False, "error": str(e)}

LANGUAGE_CODES = {
    "spanish": "es", "french": "fr", "german": "de", "italian": "it",
    "portuguese": "pt", "hindi": "hi", "tamil": "ta", "telugu": "te",
    "kannada": "kn", "arabic": "ar", "chinese": "zh-CN", "japanese": "ja",
    "korean": "ko", "russian": "ru", "dutch": "nl", "turkish": "tr",
}

def parse_lang(query: str) -> str:
    """Extract a language code from a natural language query."""
    q = query.lower()
    for name, code in LANGUAGE_CODES.items():
        if name in q:
            return code
    return "es"  # default Spanish

if __name__ == "__main__":
    r = translate_text("Hello, how are you?", "hi")
    print(r)
