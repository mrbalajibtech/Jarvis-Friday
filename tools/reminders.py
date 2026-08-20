from datetime import datetime, timedelta
from memory.store import add_reminder, due_reminders, _load, REMINDERS


def create_relative_reminder(text, minutes):
    due = datetime.now() + timedelta(minutes=float(minutes))
    return add_reminder(text, due.isoformat(timespec="seconds"))


def list_reminders():
    data = _load(REMINDERS, [])
    return [x for x in data if not x.get("done")]


def check_due():
    return due_reminders(datetime.now().isoformat(timespec="seconds"))
