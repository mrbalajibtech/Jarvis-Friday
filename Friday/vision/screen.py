from datetime import datetime
import pyautogui
from config.settings import SCREENSHOT_DIR
def capture():
    path=SCREENSHOT_DIR/f'screenshot_{datetime.now():%Y-%m-%d_%H%M%S}.png'; pyautogui.screenshot().save(path); return path
