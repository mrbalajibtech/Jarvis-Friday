from __future__ import annotations
import cv2
from config.settings import CAMERA_INDEX,SCREENSHOT_DIR
class Camera:
    def __init__(self): self.cap=None
    def start(self):
        if self.cap is None: self.cap=cv2.VideoCapture(CAMERA_INDEX)
        return bool(self.cap and self.cap.isOpened())
    def frame(self):
        if not self.start(): return None
        ok,frame=self.cap.read(); return frame if ok else None
    def capture(self):
        frame=self.frame()
        if frame is None:return None
        path=SCREENSHOT_DIR/'camera_latest.jpg'; cv2.imwrite(str(path),frame); return path
    def stop(self):
        if self.cap:self.cap.release(); self.cap=None
