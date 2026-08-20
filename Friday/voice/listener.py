import speech_recognition as sr
class Listener:
    def __init__(self): self.r=sr.Recognizer(); self.r.dynamic_energy_threshold=True
    def listen(self):
        try:
            with sr.Microphone() as source:
                audio=self.r.listen(source,timeout=6,phrase_time_limit=10); return self.r.recognize_google(audio,language='en-IN')
        except (sr.WaitTimeoutError,sr.UnknownValueError,sr.RequestError,OSError): return None
