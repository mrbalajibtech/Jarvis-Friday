"""Safe mapping from validated actions to local capabilities."""
from __future__ import annotations
from datetime import datetime
from core.confirm import ask_confirmation
from tools.apps import open_app
from tools.browser import open_chrome, open_website, google_search, youtube_search, type_text, hotkey, press_key, mouse_click, mouse_move, scroll
from tools.files import list_files, read_file, create_file, write_file, delete_path, move_path, copy_path
from tools.system_tools import system_info
from tools.vision import capture_screen, analyze_screen
from tools.coding import coding_help
from tools.reminders import create_relative_reminder, list_reminders
from memory.store import remember_fact, get_facts, forget_fact

DANGEROUS = {"file_delete", "file_move", "file_copy", "file_write", "send_whatsapp", "send_gmail", "shutdown_windows", "restart_windows"}

def _confirm(name, action, confirmer):
    prompts={"shutdown_windows":"This will shut down your computer. Continue?", "restart_windows":"This will restart your computer. Continue?", "file_delete":f"Delete {action.get('target')}?", "file_move":f"Move {action.get('target')}?", "file_copy":f"Copy {action.get('target')}?", "file_write":f"Overwrite {action.get('target')}?"}
    return (confirmer or ask_confirmation)(prompts.get(name, "This action needs confirmation."))

def execute(action: dict, confirmer=None) -> tuple[bool, str]:
    name = action.get("action", "none"); target, query, text = action.get("target"), action.get("query"), action.get("text")
    if name in DANGEROUS and not _confirm(name, action, confirmer): return False, "Cancelled."
    if name == "none": return False, "I couldn't map that request to an available action."
    if name == "greeting": return False, "Hello. How may I assist you?"
    if name == "shutdown_jarvis": return True, "Shutting down Jarvis."
    if name == "get_time": return False, "The current time is " + datetime.now().strftime("%I:%M %p") + "."
    if name == "get_date": return False, "Today is " + datetime.now().strftime("%A, %d %B %Y") + "."
    if name == "open_app":
        ok = open_chrome() if target == "chrome" else open_app(target); return False, f"Opening {target}." if ok else f"I could not open {target}."
    if name == "close_app": return False, "Closing applications is not enabled without a specific safe target."
    if name == "open_website": open_website(target or query or text); return False, f"Opening {target or 'website'}."
    if name == "google_search": google_search(query or text or ""); return False, f"Searching Google for {query or text}."
    if name == "youtube_search": youtube_search(query or text or ""); return False, f"Searching YouTube for {query or text}."
    if name == "type_text": type_text(text or query or ""); return False, "Typed."
    if name == "press_key": press_key((action.get("keys") or [target or "enter"])[0]); return False, "Done."
    if name == "hotkey": hotkey(action.get("keys") or []); return False, "Done."
    if name == "mouse_move": mouse_move(action.get("x"), action.get("y")); return False, "Mouse moved."
    if name.startswith("mouse_"):
        button = "right" if name == "mouse_right_click" else "left"; mouse_click(action.get("x"), action.get("y"), button); 
        if name == "mouse_double_click": mouse_click(action.get("x"), action.get("y"), button)
        return False, "Clicked."
    if name == "scroll": scroll(action.get("amount") or 5); return False, "Scrolled."
    if name == "screenshot": path = capture_screen(); return False, f"Screenshot saved as {path.name}."
    if name == "vision": return False, analyze_screen(query or text or "Describe what is on my screen.")
    if name == "system_info":
        info=system_info(); return False, f"CPU {info['cpu_percent']} percent, RAM {info['ram_percent']} percent, and disk {info['disk_percent']} percent used."
    if name == "file_list":
        result=list_files(target or "."); return False, result.get("error") or (", ".join(x['name'] for x in result['items'][:15]) or "The folder is empty.")
    if name == "file_read": return False, read_file(target or text or "")
    if name == "file_create": create_file(target or text, ""); return False, "File created."
    if name in {"file_write", "file_append"}: write_file(target, text or "", append=name=="file_append"); return False, "File updated."
    if name == "file_delete": return False, "Deleted." if delete_path(target) else "Path was not found."
    if name == "file_move": move_path(target, action.get("destination")); return False, "Moved."
    if name == "file_copy": copy_path(target, action.get("destination")); return False, "Copied."
    if name == "open_gmail": open_website("gmail"); return False, "Opening Gmail."
    if name == "open_whatsapp": open_website("whatsapp"); return False, "Opening WhatsApp Web."
    if name in {"send_whatsapp", "send_gmail"}: return False, "Automatic sending is intentionally not enabled yet."
    if name == "coding_help": return False, coding_help(query or text or "")
    if name == "remember":
        saved=remember_fact("note", text or query or target or "")
        return False, "I will remember that." if saved else "I do not store passwords, tokens, or API keys."
    if name == "recall":
        facts=get_facts(); return False, "I do not have any saved facts yet." if not facts else "I remember: " + "; ".join(f"{k}: {v}" for k,v in facts.items())
    if name == "forget": forget_fact(text or query or target or ""); return False, "I forgot that item."
    if name == "set_reminder":
        item=create_relative_reminder(text or query or "Reminder", action.get("minutes")); return False, f"Reminder set for {item['due_at']}."
    if name == "list_reminders":
        items=list_reminders(); return False, "You have no pending reminders." if not items else "Pending reminders: " + "; ".join(x['text'] for x in items[:10])
    if name in {"shutdown_windows", "restart_windows"}: return False, "Windows power actions are disabled in this build for safety."
    return False, f"I do not have the capability for {name} yet."

def execute_plan(actions, confirmer=None):
    replies=[]
    for item in actions or []:
        exit_requested, reply=execute(item, confirmer)
        if reply: replies.append(reply)
        if exit_requested: return True, " ".join(replies)
    return False, " ".join(replies)
