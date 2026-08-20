"""Serial, fault-tolerant Windows TTS with a single persistent queue."""
from __future__ import annotations
import os
import subprocess
from queue import Queue
from threading import Event, Thread
from typing import Optional
from config.settings import TTS_BACKEND, VOICE_NAME, VOICE_RATE, VOICE_VOLUME
from core.logger import logger

class Speaker:
    def __init__(self) -> None:
        self._queue: Queue[tuple[Optional[str], Event | None]] = Queue()
        self._closed = Event()
        self._worker = Thread(target=self._run, name="jarvis-tts", daemon=True)
        self._worker.start()

    def _native_speak(self, text: str) -> None:
        # User content stays in an environment variable, never in a PowerShell
        # command string. System.Speech is the Windows SAPI engine verified on
        # this machine and is used from one serial worker to avoid overlap.
        script = (
            "Add-Type -AssemblyName System.Speech;"
            "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;"
            "try{$s.Volume=[int]$env:JARVIS_TTS_VOLUME;$s.Rate=[int]$env:JARVIS_TTS_RATE;"
            "if($env:JARVIS_TTS_VOICE){$s.SelectVoice($env:JARVIS_TTS_VOICE)};"
            "$s.Speak($env:JARVIS_TTS_TEXT)}finally{$s.Dispose()}"
        )
        env = os.environ.copy()
        env.update({"JARVIS_TTS_TEXT": text, "JARVIS_TTS_VOLUME": str(round(max(0, min(1, VOICE_VOLUME)) * 100)), "JARVIS_TTS_RATE": str(max(-10, min(10, round((VOICE_RATE - 175) / 10)))), "JARVIS_TTS_VOICE": VOICE_NAME})
        subprocess.run(["powershell.exe", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", script], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False, timeout=90)

    def _make_pyttsx_engine(self):
        import logging, pyttsx3
        logging.getLogger("comtypes").setLevel(logging.WARNING)
        engine = pyttsx3.init(driverName="sapi5")
        engine.setProperty("rate", VOICE_RATE); engine.setProperty("volume", max(0.0, min(1.0, VOICE_VOLUME)))
        return engine

    def _run(self) -> None:
        engine = None
        while True:
            text, done = self._queue.get()
            if text is None:
                if done: done.set()
                return
            try:
                if TTS_BACKEND == "pyttsx3":
                    if engine is None: engine = self._make_pyttsx_engine()
                    engine.say(text); engine.runAndWait()
                else:
                    self._native_speak(text)
            except Exception:
                logger.warning("TTS playback failed; JARVIS will keep running.", exc_info=False)
                engine = None
            finally:
                if done: done.set()

    def speak(self, text: object) -> None:
        value = str(text or "").strip()
        if value and not self._closed.is_set(): self._queue.put((value, None))

    def speak_and_wait(self, text: object, timeout: float | None = None) -> bool:
        value = str(text or "").strip()
        if not value or self._closed.is_set(): return False
        done = Event(); self._queue.put((value, done)); return done.wait(timeout)

    def stop(self) -> None: pass
    def shutdown(self) -> None:
        if not self._closed.is_set():
            self._closed.set(); done = Event(); self._queue.put((None, done)); done.wait(3)

speaker = Speaker()
