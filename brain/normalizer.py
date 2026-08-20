"""Speech-friendly command normalization without changing user payload text."""
from __future__ import annotations
import re
from config.settings import WAKE_WORDS

_REPLACEMENTS = {"pls": "please", "plz": "please", "open up": "open", "shut off": "shutdown", "screen shot": "screenshot", "vs code": "vscode", "google la": "google", "youtube la": "youtube", "open pannunga": "open", "open pannu": "open", "open pannidu": "open", "type pannu": "type", "type pannunga": "type", "search pannu": "search", "search pannunga": "search", "close pannu": "close", "shutdown pannidu": "shutdown jarvis", "screen shot edu": "take screenshot", "time sollu": "what time is it", "system info sollu": "system information"}

def remove_wake_word(text: str) -> str:
    value = str(text or "").strip()
    for word in sorted(WAKE_WORDS, key=len, reverse=True):
        value = re.sub(rf"^\s*{re.escape(word)}[,:!\s-]*", "", value, flags=re.I)
    return value.strip()

def normalize_text(text: str) -> str:
    value = remove_wake_word(text).lower()
    value = re.sub(r"[?!,]+", " ", value)
    for source, target in _REPLACEMENTS.items(): value = re.sub(rf"\b{re.escape(source)}\b", target, value)
    value = re.sub(r"\b(konjam|please|for me|pannunga|pannu|pannidu|sollunga|sollu)\b", " ", value)
    return re.sub(r"\s+", " ", value).strip()

normalize = normalize_text
