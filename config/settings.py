import os
from pathlib import Path

from dotenv import load_dotenv


# ============================================================
# J.A.R.V.I.S V5 - GLOBAL SETTINGS
# ============================================================

# Project root:
# C:\Users\Admin\Downloads\JARVIS
ROOT = Path(__file__).resolve().parents[1]

# Load .env from the project root
ENV_FILE = ROOT / ".env"
load_dotenv(ENV_FILE)


# ============================================================
# OPENROUTER
# ============================================================

OPENROUTER_API_KEY = os.getenv(
    "OPENROUTER_API_KEY",
    ""
).strip()

# Main OpenRouter chat-completions endpoint
OPENROUTER_URL = os.getenv(
    "OPENROUTER_URL",
    "https://openrouter.ai/api/v1/chat/completions"
).strip()

# Default text/action-planning model
OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openai/gpt-oss-20b:free"
).strip()

# Optional vision model
OPENROUTER_VISION_MODEL = os.getenv(
    "OPENROUTER_VISION_MODEL",
    "nvidia/nemotron-nano-12b-v2-vl:free"
).strip()

# Optional OpenRouter metadata
OPENROUTER_SITE_URL = os.getenv(
    "OPENROUTER_SITE_URL",
    "http://localhost"
).strip()

OPENROUTER_SITE_NAME = os.getenv(
    "OPENROUTER_SITE_NAME",
    "JARVIS"
).strip()


# ============================================================
# VOICE / TEXT TO SPEECH
# ============================================================

# pyttsx3 / Windows SAPI5 speaking speed
VOICE_RATE = int(
    os.getenv("VOICE_RATE", "175")
)

# 0.0 -> silent
# 1.0 -> maximum
VOICE_VOLUME = float(
    os.getenv("VOICE_VOLUME", "1.0")
)

# Leave empty to use Windows default voice.
# Example:
# VOICE_NAME=David
# VOICE_NAME=Zira
VOICE_NAME = os.getenv(
    "VOICE_NAME",
    ""
).strip()

# ``windows_native`` uses the System.Speech SAPI engine which is the most
# reliable option for repeated speech on Windows. Set to ``pyttsx3`` only if
# you specifically want to use the Python engine.
TTS_BACKEND = os.getenv("TTS_BACKEND", "windows_native").strip().lower()


# ============================================================
# SPEECH RECOGNITION
# ============================================================

# Maximum time to wait for speech to begin
LISTEN_TIMEOUT = int(
    os.getenv("LISTEN_TIMEOUT", "6")
)

# Maximum amount of time allowed for one spoken phrase
PHRASE_TIME_LIMIT = int(
    os.getenv("PHRASE_TIME_LIMIT", "10")
)


# ============================================================
# WAKE WORDS
# ============================================================

_WAKE_WORDS_RAW = os.getenv(
    "WAKE_WORDS",
    "jarvis,hey jarvis"
)

WAKE_WORDS = [
    word.strip().lower()
    for word in _WAKE_WORDS_RAW.split(",")
    if word.strip()
]


# ============================================================
# AI REQUEST SETTINGS
# ============================================================

# Maximum number of tokens requested from OpenRouter.
# Keep this moderate because JARVIS mainly needs structured
# action plans rather than long answers.
OPENROUTER_MAX_TOKENS = int(
    os.getenv("OPENROUTER_MAX_TOKENS", "700")
)

# Temperature should stay low because JARVIS needs reliable
# JSON/action classification.
OPENROUTER_TEMPERATURE = float(
    os.getenv("OPENROUTER_TEMPERATURE", "0.1")
)

# HTTP timeout for OpenRouter requests
OPENROUTER_TIMEOUT = int(
    os.getenv("OPENROUTER_TIMEOUT", "20")
)

# Number of retries for temporary OpenRouter failures
OPENROUTER_RETRIES = int(
    os.getenv("OPENROUTER_RETRIES", "2")
)


# ============================================================
# MEMORY / DATA DIRECTORIES
# ============================================================

DATA_DIR = ROOT / "memory"
LOG_DIR = ROOT / "logs"
SCREENSHOT_DIR = ROOT / "screenshots"

# Create required directories automatically
for directory in (
    DATA_DIR,
    LOG_DIR,
    SCREENSHOT_DIR,
):
    directory.mkdir(
        parents=True,
        exist_ok=True
    )


# ============================================================
# AUTOMATION SETTINGS
# ============================================================

# Small delay used by some keyboard/mouse operations.
AUTOMATION_INTERVAL = float(
    os.getenv("AUTOMATION_INTERVAL", "0.03")
)

# Browser startup delay where required.
BROWSER_STARTUP_DELAY = float(
    os.getenv("BROWSER_STARTUP_DELAY", "0.15")
)


# ============================================================
# SAFETY
# ============================================================

# Dangerous operations should require confirmation.
REQUIRE_CONFIRMATION = os.getenv(
    "REQUIRE_CONFIRMATION",
    "true"
).strip().lower() in {
    "1",
    "true",
    "yes",
    "y",
    "on",
}


# ============================================================
# DEBUG
# ============================================================

DEBUG = os.getenv(
    "DEBUG",
    "false"
).strip().lower() in {
    "1",
    "true",
    "yes",
    "y",
    "on",
}


# ============================================================
# OPTIONAL APP PATHS
# ============================================================

# These are optional. The application tools can still use
# normal Windows commands if these are empty.

CHROME_PATH = os.getenv(
    "CHROME_PATH",
    ""
).strip()

VSCODE_PATH = os.getenv(
    "VSCODE_PATH",
    ""
).strip()


# ============================================================
# CONFIGURATION VALIDATION
# ============================================================

def validate_settings():
    """
    Validate the important JARVIS configuration.

    Returns:
        tuple[bool, str]
    """

    if not OPENROUTER_API_KEY:
        return (
            False,
            "OPENROUTER_API_KEY is missing from .env"
        )

    if not OPENROUTER_URL:
        return (
            False,
            "OPENROUTER_URL is empty"
        )

    if not OPENROUTER_MODEL:
        return (
            False,
            "OPENROUTER_MODEL is empty"
        )

    return True, "JARVIS settings OK"


# ============================================================
# STARTUP DIAGNOSTICS
# ============================================================

def print_config_status():
    """
    Print safe configuration information.

    The API key itself is NEVER printed.
    """

    print("=============================================")
    print("        J.A.R.V.I.S CONFIGURATION")
    print("=============================================")

    print(
        "OpenRouter API key :",
        "CONFIGURED" if OPENROUTER_API_KEY else "MISSING"
    )

    print(
        "OpenRouter URL     :",
        OPENROUTER_URL
    )

    print(
        "AI model           :",
        OPENROUTER_MODEL
    )

    print(
        "Vision model       :",
        OPENROUTER_VISION_MODEL
    )

    print(
        "Voice rate         :",
        VOICE_RATE
    )

    print(
        "Voice volume       :",
        VOICE_VOLUME
    )

    print(
        "Wake words         :",
        ", ".join(WAKE_WORDS)
    )

    print(
        "Confirmation       :",
        REQUIRE_CONFIRMATION
    )

    print("=============================================")


# ============================================================
# END
# ============================================================
