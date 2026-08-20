from __future__ import annotations
import os
from pathlib import Path
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[1]; load_dotenv(ROOT/'.env')
DATA_DIR=ROOT/'data'; LOG_DIR=ROOT/'logs'; SCREENSHOT_DIR=ROOT/'screenshots'
for folder in (DATA_DIR, LOG_DIR, SCREENSHOT_DIR): folder.mkdir(parents=True, exist_ok=True)
OPENROUTER_API_KEY=os.getenv('OPENROUTER_API_KEY','').strip()
OPENROUTER_MODEL=os.getenv('OPENROUTER_MODEL','google/gemma-3-27b-it:free').strip()
OPENROUTER_VISION_MODEL=os.getenv('OPENROUTER_VISION_MODEL','nvidia/nemotron-nano-12b-v2-vl:free').strip()
OPENROUTER_URL=os.getenv('OPENROUTER_URL','https://openrouter.ai/api/v1/chat/completions').strip()
VOICE_RATE=int(os.getenv('VOICE_RATE','175')); VOICE_VOLUME=float(os.getenv('VOICE_VOLUME','1.0')); VOICE_NAME=os.getenv('VOICE_NAME','').strip()
CAMERA_INDEX=int(os.getenv('CAMERA_INDEX','0')); WAKE_WORDS=[x.strip().lower() for x in os.getenv('WAKE_WORDS','friday,hey friday').split(',') if x.strip()]
