"""Fast offline parser for deterministic desktop commands."""
from __future__ import annotations
import re
from brain.normalizer import normalize_text
from brain.schemas import action, plan

APPS = {"google chrome":"chrome", "chrome":"chrome", "notepad":"notepad", "calculator":"calculator", "calc":"calculator", "paint":"paint", "file explorer":"explorer", "explorer":"explorer", "settings":"settings", "task manager":"taskmgr", "powershell":"powershell", "command prompt":"cmd", "cmd":"cmd", "visual studio code":"vscode", "vscode":"vscode"}
SITES = {"whatsapp web":"whatsapp", "whatsapp":"whatsapp", "gmail":"gmail", "youtube":"youtube", "google":"google", "github":"github", "linkedin":"linkedin", "chatgpt":"chatgpt", "openrouter":"openrouter", "stack overflow":"stackoverflow"}
KEYS = {"escape":"esc", "enter":"enter", "tab":"tab", "space":"space", "delete":"delete", "backspace":"backspace"}

def parse(user_text: str) -> dict | None:
    original, text = str(user_text or "").strip(), normalize_text(user_text)
    if not text: return plan([action("none")], "I couldn't understand that.", 0)
    if re.fullmatch(r"(?:shutdown|exit|quit|stop)(?: jarvis)?|go offline", text): return plan([action("shutdown_jarvis")], "Shutting down Jarvis.")
    if re.search(r"\b(shut ?down|restart) (?:my )?(computer|windows|pc)\b", text): return plan([action("restart_windows" if "restart" in text else "shutdown_windows")], "I need your confirmation before changing Windows power.")
    if re.search(r"\b(what(?:'s| is)? )?(the )?(current )?time\b|\btime now\b", text): return plan([action("get_time")])
    if re.search(r"\b(what(?:'s| is)? )?(the )?(current )?date\b|\bdate today\b", text): return plan([action("get_date")])
    if any(x in text for x in ("screenshot", "capture my screen", "capture screen")): return plan([action("screenshot")])
    if any(x in text for x in ("what is on my screen", "describe my screen", "read the text on my screen", "see an error")): return plan([action("vision", query=original)])
    if any(x in text for x in ("system information", "system info", "cpu usage", "ram usage", "battery percentage")): return plan([action("system_info", query=text)])
    if re.match(r"^(what )?do you remember", text): return plan([action("recall")])
    m = re.match(r"^remember(?: that)?\s+(.+)$", text)
    if m: return plan([action("remember", text=m.group(1))])
    m = re.match(r"^forget(?: that)?\s+(.+)$", text)
    if m: return plan([action("forget", text=m.group(1))])
    if "list" in text and "reminder" in text: return plan([action("list_reminders")])
    m = re.search(r"remind me in\s+(\d+(?:\.\d+)?)\s*(minute|minutes|hour|hours)\s+(?:to\s+)?(.+)", text)
    if m: return plan([action("set_reminder", minutes=float(m.group(1))*(60 if m.group(2).startswith("hour") else 1), text=m.group(3))])
    if re.match(r"^(?:type|write)\s+", text):
        payload = re.sub(r"^(?:type|write)\s+", "", original, flags=re.I).strip(); return plan([action("type_text", text=payload)]) if payload else None
    m = re.match(r"^press\s+(.+)$", text)
    if m:
        keys = [KEYS.get(k, k) for k in re.split(r"\s+", m.group(1).replace("+", " ")) if k not in {"and", "key"}]
        return plan([action("press_key" if len(keys)==1 else "hotkey", keys=keys)])
    for phrase, keys in {"select all":["ctrl","a"], "copy":["ctrl","c"], "paste":["ctrl","v"], "save":["ctrl","s"], "undo":["ctrl","z"]}.items():
        if text == phrase: return plan([action("hotkey", keys=keys)])
    m = re.search(r"move (?:the )?mouse to\s+(\d+)\s*[ ,]\s*(\d+)", text)
    if m: return plan([action("mouse_move", x=int(m.group(1)), y=int(m.group(2)))])
    m = re.search(r"(double click|right click|click)(?: at)?(?:\s+(\d+)\s*[ ,]\s*(\d+))?", text)
    if m:
        kind={"click":"mouse_click","double click":"mouse_double_click","right click":"mouse_right_click"}[m.group(1)]; return plan([action(kind, x=int(m.group(2)) if m.group(2) else None, y=int(m.group(3)) if m.group(3) else None)])
    if text.startswith("scroll "): return plan([action("scroll", amount=-5 if "down" in text else 5)])
    m = re.search(r"(?:search (?:google )?(?:for )?|google |look up |search for )(.+)", text)
    if m and "youtube" not in text and not re.search(r"^open (?:the )?chrome", text): return plan([action("google_search", query=m.group(1).strip())])
    m = re.search(r"(?:search (?:on )?youtube for |youtube (?:search )?(?:for )?|play )(.+?)(?: on youtube)?$", text)
    if m and not re.search(r"^open (?:the )?youtube", text): return plan([action("youtube_search", query=m.group(1).strip())])
    m = re.search(r"open (?:the )?notepad.*?(?:and |then )type\s+(.+)$", text)
    if m: return plan([action("open_app", target="notepad"), action("type_text", text=m.group(1))])
    m = re.search(r"open (?:the )?chrome.*?(?:and |then )(?:search(?: google)?(?: for)?|google)\s+(.+)$", text)
    if m: return plan([action("open_app", target="chrome"), action("google_search", query=m.group(1))])
    m = re.search(r"open (?:the )?youtube.*?(?:and |then )search(?: for)?\s+(.+)$", text)
    if m: return plan([action("open_website", target="youtube"), action("youtube_search", query=m.group(1))])
    for name, target in sorted(APPS.items(), key=lambda x:-len(x[0])):
        if re.search(rf"\b(?:open|launch|start|run) (?:the )?{re.escape(name)}\b", text): return plan([action("open_app", target=target)])
        if re.search(rf"\b{re.escape(name)} (?:open|launch|start)\b", text): return plan([action("open_app", target=target)])
    for name, target in sorted(SITES.items(), key=lambda x:-len(x[0])):
        if re.search(rf"\b(?:open|visit|go to) (?:the )?{re.escape(name)}\b", text): return plan([action("open_website", target=target)])
    m=re.match(r"(?:open|visit|go to)\s+([\w.-]+\.[a-z]{2,}(?:/\S*)?)$", text)
    if m: return plan([action("open_website", target=m.group(1))])
    return None
