"""Offline FRIDAY diagnostics; does not launch apps, use camera, or automate input."""
from brain.fallback import parse
from brain.brain import json_plan
from memory.store import remember,facts,add_reminder
from tools.actions import system

assert parse('Friday open Chrome')[0]['action']=='open_app'
assert len(parse('Friday open Chrome and search for React tutorials'))==2
assert parse('Friday, what time is it')[0]['action']=='time'
assert parse('Friday, konjam Chrome open pannunga')[0]['target']=='chrome'
assert json_plan(None) is None
assert json_plan('```json\n{"actions":[]}\n```')=={'actions':[]}
assert remember('I prefer VS Code') is True
assert remember('my password is hidden') is False
assert facts()
assert add_reminder('test reminder',1)['text']=='test reminder'
assert 'CPU' in system()
print('FRIDAY offline diagnostics passed.')
