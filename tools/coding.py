import requests

from config.settings import (
    OPENROUTER_API_KEY,
    OPENROUTER_MODEL,
    OPENROUTER_SITE_URL,
    OPENROUTER_SITE_NAME,
    OPENROUTER_URL,
)


def coding_help(question):
    if not OPENROUTER_API_KEY or not OPENROUTER_MODEL:
        return (
            "Coding assistance requires OPENROUTER_API_KEY and "
            "OPENROUTER_MODEL in .env."
        )

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [{
            "role": "user",
            "content": (
                "You are the JARVIS coding assistant. "
                "Give practical, concise answers. "
                "When code is requested, provide complete copy-pasteable code.\n\n"
                + question
            ),
        }],
        "temperature": 0.2,
        "max_tokens": 1200,
    }

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": OPENROUTER_SITE_URL,
        "X-Title": OPENROUTER_SITE_NAME,
    }

    try:
        response = requests.post(OPENROUTER_URL, headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        choices = response.json().get("choices") or []
        content = ((choices[0].get("message") or {}).get("content") if choices else "") or ""
        return str(content).strip() or "The coding model returned an empty answer."
    except requests.RequestException:
        return "Coding assistance is temporarily unavailable."
