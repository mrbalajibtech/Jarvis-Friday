import speech_recognition as sr
from config.settings import LISTEN_TIMEOUT, PHRASE_TIME_LIMIT
from core.logger import logger


class Listener:
    def __init__(self):
        self.recognizer = sr.Recognizer()
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        self.recognizer.non_speaking_duration = 0.4

    def calibrate(self):
        try:
            with sr.Microphone() as source:
                print("🎚️ Calibrating microphone...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.8)
        except Exception:
            logger.exception("Microphone calibration failed")

    def listen(self):
        print("\n🎙️ JARVIS is listening...")
        try:
            with sr.Microphone() as source:
                print("🎧 Listening for your command...")
                audio = self.recognizer.listen(
                    source,
                    timeout=LISTEN_TIMEOUT,
                    phrase_time_limit=PHRASE_TIME_LIMIT,
                )

            print("🧠 Processing your voice...")

            try:
                text = self.recognizer.recognize_google(audio, language="en-IN")
            except sr.UnknownValueError:
                return None
            except sr.RequestError as exc:
                logger.error("Speech recognition request failed: %s", exc)
                return None

            return text.strip() if text else None

        except sr.WaitTimeoutError:
            return None
        except Exception:
            logger.exception("Listener error")
            return None


listener = Listener()
