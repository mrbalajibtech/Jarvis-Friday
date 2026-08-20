"""Safe planner smoke test: no API calls and no desktop actions."""
from brain.intents import parse

tests = ["hey Jarvis can you open Chrome for me", "just open the Notepad", "open Chrome and search for Guidewire interview questions", "open YouTube and search for Python tutorials", "take a screenshot", "what time is it", "Jarvis open Gmail", "Jarvis open WhatsApp", "shutdown"]
for text in tests:
    result = parse(text)
    assert result is not None, text
    print(f"{text} -> {[item['action'] for item in result['actions']]}")
print("Safe brain smoke test passed.")
