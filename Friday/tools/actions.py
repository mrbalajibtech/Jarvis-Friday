import subprocess,webbrowser
from datetime import datetime
from urllib.parse import quote
import psutil,pyautogui
SITES={'gmail':'https://mail.google.com/','whatsapp':'https://web.whatsapp.com/','youtube':'https://youtube.com/','github':'https://github.com/'}
APPS={'chrome':['chrome.exe'],'notepad':['notepad.exe'],'calculator':['calc.exe'],'paint':['mspaint.exe'],'explorer':['explorer.exe'],'powershell':['powershell.exe'],'taskmgr':['taskmgr.exe'],'vscode':['code.exe']}
def open_app(target):
    try: subprocess.Popen(APPS.get(target,[]),stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); return True
    except Exception:return False
def open_site(target): return webbrowser.open(SITES.get(target,target if str(target).startswith('http') else 'https://'+str(target)))
def google(query): return webbrowser.open('https://www.google.com/search?q='+quote(query))
def youtube(query): return webbrowser.open('https://www.youtube.com/results?search_query='+quote(query))
def type_text(value): pyautogui.write(str(value),interval=.015)
def system():
    memory=psutil.virtual_memory(); disk=psutil.disk_usage('C:/'); return f'CPU {psutil.cpu_percent(interval=.2)} percent. RAM {memory.percent} percent. Disk {disk.percent} percent used.'
def now(): return datetime.now().strftime('It is %I:%M %p.')
