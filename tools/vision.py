import base64
import requests
import pyautogui

from datetime import datetime
from config.settings import (
    OPENROUTER_API_KEY,
    OPENROUTER_URL,
    OPENROUTER_MODEL,
    OPENROUTER_VISION_MODEL,
    OPENROUTER_SITE_URL,
    OPENROUTER_SITE_NAME,
    SCREENSHOT_DIR,
)
from core.logger import logger


def capture_screen():
    path = SCREENSHOT_DIR / f"screenshot_{datetime.now():%Y-%m-%d_%H%M%S}.png"
    image = pyautogui.screenshot()
    image.save(path)
    return path


def analyze_screen(question="Describe what is on my screen."):
    model = OPENROUTER_VISION_MODEL or OPENROUTER_MODEL

    if not OPENROUTER_API_KEY or not model:
        return (
            "Vision is not configured. Add your OpenRouter key and "
            "a vision-capable model to .env."
        )

    path = capture_screen()
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")

    payload = {
        "model": model,
        "messages": [{
            "role": "user",
            "content": [
                {"type": "text", "text": question},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": "data:image/png;base64," + encoded,
                    },
                },
            ],
        }],
        "temperature": 0.2,
        "max_tokens": 500,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": OPENROUTER_SITE_URL,
        "X-Title": OPENROUTER_SITE_NAME,
    }

    try:
        response = requests.post(
        OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=60,
        )
        response.raise_for_status()
        data = response.json(); choices = data.get("choices") or []
        content = ((choices[0].get("message") or {}).get("content") if choices else "") or ""
        return str(content).strip() or "Vision returned no description."

    except Exception as exc:
        logger.exception("Vision error: %s", exc)
        return f"I couldn't analyze the screen because {type(exc).__name__}."
