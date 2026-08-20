import re

APP_ALIASES = {
    "google chrome": "chrome",
    "chrome": "chrome",
    "browser": "chrome",
    "notepad": "notepad",
    "calculator": "calculator",
    "calc": "calculator",
    "paint": "paint",
    "file explorer": "explorer",
    "explorer": "explorer",
    "settings": "settings",
    "task manager": "taskmgr",
    "command prompt": "cmd",
    "cmd": "cmd",
    "powershell": "powershell",
    "vscode": "vscode",
    "visual studio code": "vscode",
}


def fallback_actions(text):
    s = text.lower().strip()

    if re.search(r"\b(shutdown|shut down|quit|exit)\s*(jarvis|assistant)?\s*$", s):
        return [{"action": "shutdown_jarvis"}]

    if re.search(r"\b(hello|hi|hey)\b", s) and len(s.split()) <= 6:
        return [{"action": "greeting"}]

    if re.search(r"\bwhat\s+(is|it).*time\b|\btime\s+is\s+it\b", s):
        return [{"action": "get_time"}]

    if "screenshot" in s or "screen shot" in s:
        return [{"action": "screenshot"}]

    actions = []

    for alias, target in sorted(APP_ALIASES.items(), key=lambda x: -len(x[0])):
        if re.search(r"\b(open|launch|start)\b.*\b" + re.escape(alias) + r"\b", s):
            actions.append({"action": "open_app", "target": target})
            break

    m = re.search(r"\b(?:search|google)\s+(?:for\s+)?(.+)$", s)
    if m:
        actions.append({"action": "google_search", "query": m.group(1).strip()})

    m = re.search(r"\b(?:youtube|you tube)\b.*\b(?:search|find|play)\b(?:\s+for)?\s+(.+)$", s)
    if m:
        actions.append({"action": "youtube_search", "query": m.group(1).strip()})

    m = re.search(r"\btype\s+(.+)$", s)
    if m:
        actions.append({"action": "type_text", "text": m.group(1).strip()})

    if re.search(r"\b(open)\s+(gmail|mail)\b", s):
        actions.append({"action": "open_website", "target": "gmail"})

    if re.search(r"\b(open)\s+whatsapp\b", s):
        actions.append({"action": "open_website", "target": "whatsapp"})

    return actions or [{"action": "none"}]
