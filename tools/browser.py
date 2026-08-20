import subprocess
import webbrowser
from urllib.parse import quote
import pyautogui


def open_chrome():
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
    ]

    for exe in candidates:
        try:
            subprocess.Popen([exe])
            return True
        except FileNotFoundError:
            pass

    try:
        subprocess.Popen(["chrome"])
        return True
    except Exception:
        return False


def open_url(url):
    return bool(webbrowser.open(url))


def google_search(query):
    open_url("https://www.google.com/search?q=" + quote(query))


def youtube_search(query):
    open_url("https://www.youtube.com/results?search_query=" + quote(query))


def open_website(target):
    sites = {
        "gmail": "https://mail.google.com/",
        "whatsapp": "https://web.whatsapp.com/",
        "youtube": "https://www.youtube.com/",
        "google": "https://www.google.com/",
        "github": "https://github.com/",
        "stackoverflow": "https://stackoverflow.com/",
        "chatgpt": "https://chatgpt.com/",
    }

    value = sites.get(str(target).lower(), str(target))

    if not value.startswith(("http://", "https://")):
        value = "https://" + value

    open_url(value)


def type_text(text):
    pyautogui.write(str(text), interval=0.015)
    return True


def hotkey(keys):
    if keys:
        pyautogui.hotkey(*[str(k).lower() for k in keys])
        return True
    return False

def press_key(key):
    pyautogui.press(str(key).lower())
    return True

def mouse_move(x, y):
    width, height = pyautogui.size()
    if not (0 <= int(x) < width and 0 <= int(y) < height):
        raise ValueError("Coordinates are outside the current screen.")
    pyautogui.moveTo(int(x), int(y), duration=0.1)
    return True


def mouse_click(x=None, y=None, button="left"):
    if x is not None and y is not None:
        pyautogui.click(int(x), int(y), button=button)
    else:
        pyautogui.click(button=button)
    return True


def scroll(amount):
    pyautogui.scroll(int(amount))
    return True
