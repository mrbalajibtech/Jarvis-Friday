"""Reliable serial Windows SAPI speech queue for FRIDAY."""
from __future__ import annotations
import os
import subprocess
from queue import Queue
from threading import Event, Thread
from config.settings import VOICE_RATE, VOICE_VOLUME, VOICE_NAME

class Speaker:
    def __init__(self):
        self._queue: Queue[tuple[str | None, Event | None]] = Queue()
        self._closed = False
        self._worker = Thread(target=self._run, name='friday-speech', daemon=True)
        self._worker.start()

    def _say_native(self, text: str):
        # Text is passed only through the process environment, never interpolated
        # into PowerShell. System.Speech is Windows' native, repeatable SAPI API.
        command=(
            'Add-Type -AssemblyName System.Speech;'
            '$s=New-Object System.Speech.Synthesis.SpeechSynthesizer;'
            'try{$s.Volume=[int]$env:FRIDAY_TTS_VOLUME;$s.Rate=[int]$env:FRIDAY_TTS_RATE;'
            'if($env:FRIDAY_TTS_VOICE){$s.SelectVoice($env:FRIDAY_TTS_VOICE)};'
            '$s.Speak($env:FRIDAY_TTS_TEXT)}finally{$s.Dispose()}'
        )
        env=os.environ.copy()
        env.update({'FRIDAY_TTS_TEXT':text,'FRIDAY_TTS_VOLUME':str(round(max(0,min(1,VOICE_VOLUME))*100)), 'FRIDAY_TTS_RATE':str(max(-10,min(10,round((VOICE_RATE-175)/10)))), 'FRIDAY_TTS_VOICE':VOICE_NAME})
        subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-ExecutionPolicy','Bypass','-Command',command],env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90,check=False)

    def _run(self):
        while True:
            text, complete=self._queue.get()
            if text is None:
                if complete: complete.set()
                return
            try: self._say_native(text)
            except Exception: pass  # A TTS failure must not stop FRIDAY.
            finally:
                if complete: complete.set()

    def speak(self, text, wait=False):
        value=str(text or '').strip()
        if not value or self._closed: return False
        complete=Event() if wait else None
        self._queue.put((value,complete))
        return complete.wait(90) if complete else True

    def shutdown(self):
        if not self._closed:
            self._closed=True
            complete=Event(); self._queue.put((None,complete)); complete.wait(3)
