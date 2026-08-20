from __future__ import annotations
import threading
import cv2
from PySide6.QtCore import Qt,QTimer,Signal,QObject
from PySide6.QtGui import QImage,QPixmap
from PySide6.QtWidgets import QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QTextEdit,QLineEdit,QPushButton
from brain.brain import Brain
from core.state import AssistantState
from memory.store import remember,facts,conversation,add_reminder,due_reminders
from tools import actions
from vision.camera import Camera
from vision.screen import capture as screen_capture
from vision.analyzer import analyze
from voice.speaker import Speaker
from voice.listener import Listener
from ui.styles import STYLE

class Signals(QObject): response=Signal(str); state=Signal(str); user=Signal(str)

class FridayWindow(QMainWindow):
    def __init__(self):
        super().__init__(); self.setWindowTitle('F.R.I.D.A.Y. — Command Center'); self.resize(1120,760); self.setStyleSheet(STYLE)
        self.brain,self.camera,self.speaker,self.listener=Brain(),Camera(),Speaker(),Listener(); self.signals=Signals(); self.signals.response.connect(self.respond); self.signals.state.connect(self.set_state); self.signals.user.connect(self.add_user)
        self._build(); self.timer=QTimer(self); self.timer.timeout.connect(self.tick); self.timer.start(80); self.reminders=QTimer(self); self.reminders.timeout.connect(self.check_reminders); self.reminders.start(15000)
        self.set_state(AssistantState.IDLE.value)
    def _build(self):
        root=QWidget(); self.setCentralWidget(root); layout=QVBoxLayout(root); layout.setContentsMargins(20,16,20,20); layout.setSpacing(12)
        header=QWidget(); header.setObjectName('header'); h=QVBoxLayout(header); h.setContentsMargins(18,10,18,10); title=QLabel('F.R.I.D.A.Y.'); title.setObjectName('title'); title.setAlignment(Qt.AlignCenter); sub=QLabel('FUTURISTIC RESPONSE & INTELLIGENCE DIGITAL ASSISTANT'); sub.setObjectName('subtitle'); sub.setAlignment(Qt.AlignCenter); h.addWidget(title); h.addWidget(sub); layout.addWidget(header)
        body=QHBoxLayout(); left=QVBoxLayout(); self.camera_label=QLabel('CAMERA OFFLINE\n\nActivate camera to begin visual analysis'); self.camera_label.setObjectName('camera'); self.camera_label.setAlignment(Qt.AlignCenter); self.camera_label.setMinimumSize(600,360); left.addWidget(self.camera_label); controls=QHBoxLayout(); self.camera_button=QPushButton('START CAMERA'); self.camera_button.clicked.connect(self.toggle_camera); self.capture_button=QPushButton('ANALYZE CAMERA'); self.capture_button.clicked.connect(lambda:self.submit_action('camera_vision')); controls.addWidget(self.camera_button); controls.addWidget(self.capture_button); left.addLayout(controls); body.addLayout(left,3)
        side=QVBoxLayout(); self.status=QLabel(); self.status.setObjectName('status'); side.addWidget(self.status); side.addWidget(QLabel('SYSTEM TELEMETRY')); self.telemetry=QLabel('CPU --\nRAM --\nCAMERA STANDBY'); self.telemetry.setObjectName('status'); side.addWidget(self.telemetry); side.addStretch(); body.addLayout(side,1); layout.addLayout(body)
        layout.addWidget(QLabel('CONVERSATION')); self.chat=QTextEdit(); self.chat.setReadOnly(True); self.chat.setMinimumHeight(170); layout.addWidget(self.chat)
        entry=QHBoxLayout(); self.listen_button=QPushButton('VOICE INPUT'); self.listen_button.clicked.connect(self.listen); self.input=QLineEdit(); self.input.setPlaceholderText('Type a command for Friday…'); self.input.returnPressed.connect(self.submit); send=QPushButton('SEND'); send.clicked.connect(self.submit); entry.addWidget(self.listen_button); entry.addWidget(self.input,1); entry.addWidget(send); layout.addLayout(entry)
    def set_state(self,state): self.status.setText(f'● {state.replace("_"," ")}')
    def add_user(self,text): self.chat.append(f'<p style="color:#FF6B55"><b>YOU:</b> {text}</p>')
    def respond(self,text): self.chat.append(f'<p style="color:#FFD700"><b>FRIDAY:</b> {text}</p>'); self.set_state(AssistantState.SPEAKING.value); threading.Thread(target=lambda:(self.speaker.speak(text,wait=True),self.signals.state.emit(AssistantState.IDLE.value)),daemon=True).start()
    def submit(self):
        text=self.input.text().strip(); self.input.clear()
        if text: self.process(text)
    def submit_action(self,name): self.process('look through the camera' if name=='camera_vision' else name)
    def process(self,text): self.signals.user.emit(text); self.set_state(AssistantState.PROCESSING.value); threading.Thread(target=self._process,args=(text,),daemon=True).start()
    def _process(self,text):
        task=self.brain.plan(text); self.signals.state.emit(AssistantState.EXECUTING.value); replies=[]
        for item in task.get('actions',[]):
            try: replies.append(self.execute(item))
            except Exception as exc: replies.append(f'I could not complete that: {type(exc).__name__}.')
        reply=' '.join(x for x in replies if x) or task.get('reply') or 'Done.'; conversation(text,reply,task.get('actions',[])); self.signals.response.emit(reply)
    def execute(self,item):
        name=item.get('action'); target=item.get('target'); query=item.get('query') or ''; text=item.get('text') or ''
        if name=='none': return ''
        if name=='shutdown_friday': self.close(); return 'Going offline.'
        if name in ('shutdown_windows','restart_windows'): return 'Windows power actions require a separate confirmation and are disabled for safety.'
        if name=='time': return actions.now()
        if name=='system_info': return actions.system()
        if name=='open_app': return f'Opening {target}.' if actions.open_app(target) else f'I could not open {target}.'
        if name=='open_site': actions.open_site(target); return f'Opening {target}.'
        if name=='google_search': actions.google(query); return f'Searching Google for {query}.'
        if name=='youtube_search': actions.youtube(query); return f'Searching YouTube for {query}.'
        if name=='type': actions.type_text(text); return 'Typed.'
        if name=='screenshot': return f'Screenshot saved: {screen_capture().name}.'
        if name=='screen_vision': self.signals.state.emit(AssistantState.VISION.value); return analyze(screen_capture(),query)
        if name=='camera_vision':
            self.signals.state.emit(AssistantState.VISION.value); path=self.camera.capture(); return analyze(path,query) if path else 'The camera is unavailable. Start it and check permissions.'
        if name=='remember': return 'I will remember that.' if remember(text) else 'I do not store secrets or passwords.'
        if name=='recall':
            saved=facts(); return 'I do not have saved preferences yet.' if not saved else 'I remember: '+'; '.join(saved)
        if name=='remind': return f"Reminder set for {add_reminder(text,item.get('minutes',1))['due']}."
        return 'I understand, but that action is not available yet.'
    def toggle_camera(self):
        if self.camera.cap: self.camera.stop(); self.camera_button.setText('START CAMERA'); self.camera_label.setText('CAMERA OFFLINE'); return
        if self.camera.start(): self.camera_button.setText('STOP CAMERA'); self.set_state(AssistantState.VISION.value)
        else: self.camera_label.setText('CAMERA UNAVAILABLE\nCheck camera permissions or CAMERA_INDEX.'); self.respond('I could not access the camera.')
    def tick(self):
        import psutil
        self.telemetry.setText(f'CPU {psutil.cpu_percent():.0f}%\nRAM {psutil.virtual_memory().percent:.0f}%\nCAMERA {"LIVE" if self.camera.cap else "STANDBY"}')
        frame=self.camera.frame() if self.camera.cap else None
        if frame is not None:
            rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB); h,w,c=rgb.shape; pix=QPixmap.fromImage(QImage(rgb.data,w,h,c*w,QImage.Format_RGB888)); self.camera_label.setPixmap(pix.scaled(self.camera_label.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation))
    def listen(self):
        self.set_state(AssistantState.LISTENING.value)
        def work():
            heard=self.listener.listen()
            if heard:self.process(heard)
            else:self.signals.response.emit('I did not catch that. Please try again.')
        threading.Thread(target=work,daemon=True).start()
    def check_reminders(self):
        for item in due_reminders(): self.respond('Reminder: '+item['text'])
    def closeEvent(self,event): self.camera.stop(); self.speaker.shutdown(); event.accept()
