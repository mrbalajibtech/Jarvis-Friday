from __future__ import annotations
import re
from brain.normalizer import normalize
def action(name, **kwargs): return {'action':name, **kwargs}
def parse(text: str):
    original=str(text or ''); value=normalize(original)
    if not value: return None
    if re.fullmatch(r'(shutdown|exit|quit)( friday)?',value): return [action('shutdown_friday')]
    if re.search(r'\b(shut ?down|restart) (computer|windows|pc)\b',value): return [action('restart_windows' if 'restart' in value else 'shutdown_windows')]
    if 'what time' in value or value=='time': return [action('time')]
    if 'system' in value or 'cpu usage' in value or 'ram usage' in value: return [action('system_info')]
    if 'screenshot' in value or 'capture screen' in value: return [action('screenshot')]
    if any(x in value for x in ('what is on my screen','read this screen','screen error')): return [action('screen_vision', query=original)]
    if any(x in value for x in ('look at this','look through the camera','look at the camera','in front of','what is in front','what do you see','read this')): return [action('camera_vision', query=original)]
    m=re.search(r'remind me in (\d+)\s*(minute|minutes|hour|hours)\s*(?:to )?(.+)',value)
    if m: return [action('remind', minutes=int(m.group(1))*(60 if m.group(2).startswith('hour') else 1), text=m.group(3))]
    if 'what do you remember' in value: return [action('recall')]
    m=re.match(r'remember(?: that)? (.+)',value)
    if m: return [action('remember', text=m.group(1))]
    m=re.match(r'type (.+)',original,re.I)
    if m: return [action('type', text=m.group(1))]
    m=re.search(r'open (?:chrome )?(?:and )?search(?: google)? for (.+)',value)
    if m: return [action('open_app',target='chrome'),action('google_search',query=m.group(1))]
    m=re.search(r'(?:search youtube for|youtube search for|play) (.+)',value)
    if m: return [action('youtube_search',query=m.group(1))]
    m=re.search(r'(?:search google for|google|search for) (.+)',value)
    if m: return [action('google_search',query=m.group(1))]
    apps={'chrome':'chrome','notepad':'notepad','calculator':'calculator','paint':'paint','file explorer':'explorer','explorer':'explorer','vs code':'vscode','vscode':'vscode','powershell':'powershell','task manager':'taskmgr'}
    for name,target in apps.items():
        if re.search(rf'\bopen (?:the )?{re.escape(name)}\b',value): return [action('open_app',target=target)]
        if re.search(rf'\b{re.escape(name)} open\b',value): return [action('open_app',target=target)]
    sites={'gmail':'gmail','whatsapp':'whatsapp','youtube':'youtube','github':'github'}
    for name,target in sites.items():
        if re.search(rf'\bopen (?:the )?{name}\b',value): return [action('open_site',target=target)]
    return None
